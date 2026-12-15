#!/usr/bin/env python
"""Train heads on cached PANNs CNN14 features of the training mixture (data/cache/trainmix/v1); model selection on val *clips* only
(AUPRC vs hard negatives, then recall@1%FPR vs hard negatives). Never touches test. Heads -> data/heads/NAME.npz, table -> results/trials/t1_val_heads.md.
usage: train_heads.py [--data data/cache/trainmix/v1] [--only lr_emb lr_emb_logit mlp mlp_hn] [--threads 4]"""
import argparse, glob, io, json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell.heads import load_feats, build_x, save_head, sigmoid

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data/cache/trainmix/v1"); ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--only", nargs="*", default=None); ap.add_argument("--max-epochs", type=int, default=25)
ap.add_argument("--patience", type=int, default=5); ap.add_argument("--seed", type=int, default=0)
a = ap.parse_args()
import torch, torch.nn as nn
torch.set_num_threads(a.threads)
OUT = ROOT / "data/heads"; OUT.mkdir(parents=True, exist_ok=True)

# ---------------- data
sh = sorted(glob.glob(str(ROOT / a.data / "shard_*.npz")))
Es, Ls, Ms = [], [], []
for f in sh:
    d = np.load(f); Es.append(d["emb"]); Ls.append(d["logit"]); Ms.append(pd.read_json(io.StringIO(str(d["meta"]))))
Etr, Ltr, Mtr = np.concatenate(Es), np.concatenate(Ls), pd.concat(Ms, ignore_index=True)
ytr = Mtr.label.values.astype(np.float32)
print(f"train windows {len(Mtr)} (shards {len(sh)}), pos frac {ytr.mean():.3f}", flush=True)
mv = pd.read_csv(E.BENCH / "val/manifest.csv")
Ev, Lv = load_feats("val_clips", mmap=False)
yv = mv.label.values
hard = mv.role.isin(["hard_negative", "knock"]).values
is_pos = yv == 1
real = is_pos & (mv.role.values != "doorbell_synth"); synth = is_pos & (mv.role.values == "doorbell_synth")


def val_metrics(sc):  # sc [N,20] probabilities
    c = sc.max(1)
    ph, nh = c[is_pos], c[hard]
    r = dict(auprc_hard=E.auprc(ph, nh), rec1_hard=E.recall_at_fpr(ph, nh, 0.01), auprc_all=E.auprc(ph, c[yv == 0]),
             rec1_all=E.recall_at_fpr(ph, c[yv == 0], 0.01))
    thr = E.thr_at_fpr(c[yv == 0], 0.01)
    r["rec_real@fpr1all"] = float(np.mean(c[real] >= thr)); r["rec_synth@fpr1all"] = float(np.mean(c[synth] >= thr))
    return r


def mk_net(din, hidden, drop, in_drop):
    L, d = [], din
    if in_drop: L.append(nn.Dropout(in_drop))
    for h in hidden:
        L += [nn.Linear(d, h), nn.ReLU(), nn.Dropout(drop)]; d = h
    L.append(nn.Linear(d, 1))
    return nn.Sequential(*L)


def train(name, feats, hidden=(), drop=0.0, in_drop=0.0, wd=1e-4, lr=1e-3, bs=512, hn_w=1.0, balance=True):
    torch.manual_seed(a.seed); rng = np.random.default_rng(a.seed)
    Xtr = np.concatenate([Etr, Ltr], 1) if feats == "emb+logit" else Etr  # fp16
    mu = Xtr[:20000].astype(np.float32).mean(0); sd = Xtr[:20000].astype(np.float32).std(0) + 1e-3
    Xt = torch.from_numpy(Xtr); mu_t, sd_t = torch.from_numpy(mu), torch.from_numpy(sd)
    w = np.ones(len(ytr), np.float32)
    if balance:
        w[ytr == 1] = (ytr == 0).sum() / (ytr == 1).sum()
    if hn_w != 1.0:
        w[Mtr.role.isin(["hard", "knock"]).values] *= hn_w
    w_t, y_t = torch.from_numpy(w / w.mean()), torch.from_numpy(ytr)
    net = mk_net(Xtr.shape[1], hidden, drop, in_drop)
    opt = torch.optim.Adam(net.parameters(), lr=lr, weight_decay=wd) if not hidden else torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=wd)  # LR: coupled L2
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, a.max_epochs)
    Xv = build_x(Ev.reshape(-1, Ev.shape[-1]), Lv.reshape(-1, Lv.shape[-1]), feats)
    Xv = torch.from_numpy((Xv - mu) / sd)

    def val_scores():
        net.eval()
        with torch.no_grad():
            z = torch.cat([net(Xv[i:i + 32768]) for i in range(0, len(Xv), 32768)])[:, 0].numpy()
        net.train(); return sigmoid(z).reshape(Ev.shape[0], Ev.shape[1])
    best, best_state, bad, hist = None, None, 0, []
    t0 = time.time()
    for ep in range(a.max_epochs):
        perm = torch.from_numpy(rng.permutation(len(ytr)))
        tl = 0.0
        for i in range(0, len(perm), bs):
            ix = perm[i:i + bs]
            x = (Xt[ix].float() - mu_t) / sd_t
            loss = (nn.functional.binary_cross_entropy_with_logits(net(x)[:, 0], y_t[ix], reduction="none") * w_t[ix]).mean()
            opt.zero_grad(); loss.backward(); opt.step(); tl += float(loss.detach()) * len(ix)
        sched.step()
        m = val_metrics(val_scores()); m["epoch"] = ep; m["train_loss"] = tl / len(ytr); hist.append(m)
        key = (round(m["auprc_hard"], 4), m["rec1_hard"])
        if best is None or key > best[0]:
            best, bad = (key, m), 0
            best_state = {k: v.clone() for k, v in net.state_dict().items()}
        else:
            bad += 1
            if bad >= a.patience: break
    net.load_state_dict(best_state)
    layers = [(l.weight.detach().numpy().T.copy(), l.bias.detach().numpy().copy()) for l in net if isinstance(l, nn.Linear)]
    save_head(OUT / f"{name}.npz", feats, mu, sd, layers)
    r = dict(name=name, feats=feats, hidden=str(hidden), drop=drop, in_drop=in_drop, wd=wd, hn_w=hn_w, epochs=len(hist), best_epoch=best[1]["epoch"],
             secs=round(time.time() - t0), **{k: round(v, 4) for k, v in best[1].items() if k not in ("epoch", "train_loss")})
    print(json.dumps(r), flush=True)
    return r


CFG = {
    "lr_emb": [dict(feats="emb", wd=wd, lr=1e-3) for wd in (1e-6, 1e-5, 1e-4)],
    "lr_emb_logit": [dict(feats="emb+logit", wd=wd, lr=1e-3) for wd in (1e-6, 1e-5, 1e-4)],
    "mlp": [dict(feats=f, hidden=h, drop=d, in_drop=i, wd=1e-2) for f in ("emb", "emb+logit") for h, d, i in (((512,), 0.5, 0.2), ((512, 256), 0.5, 0.2), ((1024,), 0.5, 0.3))],
    "mlp_hn": [dict(feats="emb+logit", hidden=(512,), drop=0.5, in_drop=0.2, hn_w=3.0, wd=1e-2), dict(feats="emb+logit", hidden=(512, 256), drop=0.5, in_drop=0.2, hn_w=3.0, wd=1e-2)],
}
rows = []
for fam, cfgs in CFG.items():
    if a.only and fam not in a.only: continue
    for j, c in enumerate(cfgs):
        rows.append(dict(family=fam, **train(f"{fam}_{j}", **c)))
df = pd.DataFrame(rows)
df.to_csv(ROOT / "results/trials/t1_val_heads.csv", index=False)
print(df.to_string())
