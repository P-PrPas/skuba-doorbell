"""Head training + model selection utilities on cached backbone features of the training mixture (Trial 2).

* load_train(dir): concatenates shard_*.npz (emb, logit, meta) -> (E f16 [N,D], L f16 [N,527], meta DataFrame)
* groups / fold assignment: windows are assigned to K folds by a stable hash of their *source group* (main source clip's uploader/YouTube-id group;
  synthetic positives by family:seed; background-only windows by their background file) -> grouped K-fold.
* fit(): MLP/LR head with optional label smoothing, mixup (embedding space), hard-negative weighting and a residual on the zero-shot
  doorbell logit (max of Doorbell/Ding-dong logits) -> returns torch net + normalisation + extras; export via heads.save_head.
* selection_score(): protocol = mean( grouped-CV AUPRC(real pos vs hard neg), val-clip AUPRC(real + unseen-family synth vs hard) ).
"""
import glob, io, zlib
import numpy as np
import pandas as pd
from pathlib import Path
from . import eval as E
from .heads import doorbell_idx, sigmoid

ROOT = Path(__file__).resolve().parents[2]


def load_train(d, with_wav=False):
    sh = sorted(glob.glob(str(ROOT / d / "shard_*.npz")))
    Es, Ls, Ms = [], [], []
    for f in sh:
        z = np.load(f); Es.append(z["emb"]); Ls.append(z["logit"]); Ms.append(pd.read_json(io.StringIO(str(z["meta"]))))
    return np.concatenate(Es), np.concatenate(Ls), pd.concat(Ms, ignore_index=True)


def window_groups(meta):
    """one group string per window (see module doc)."""
    a = pd.read_csv(ROOT / "data/splits/split_assignment.csv", low_memory=False, usecols=["path", "source_group"])
    g = dict(zip(a.path, a.source_group))
    out = []
    for r in meta.itertuples():
        if r.role == "bg":
            out.append("bg:" + str(r.bg_src))
        elif str(r.src).startswith("synth"):
            out.append(str(r.src))
        else:
            out.append(f"{r.src_corpus}:{g.get(r.src, r.src)}")
    return np.array(out)


def fold_ids(groups, K=5, salt="cv1"):
    return np.array([zlib.crc32((salt + gg).encode()) % K for gg in groups])


def real_pos_mask(meta):
    return ((meta.label == 1) & (meta.partial.fillna("") == "") & (meta.src_corpus != "synth")).values


def hard_neg_mask(meta):
    return meta.role.isin(["hard", "knock"]).values


def window_metrics(score, meta, idx):
    """metrics on a held-out window subset idx: real full positives vs hard/knock negatives (+ all full positives vs hard)."""
    m = meta.iloc[idx]
    s = np.asarray(score)
    rp, hn = real_pos_mask(m), hard_neg_mask(m)
    ap = ((m.label == 1) & (m.partial.fillna("") == "")).values
    return dict(auprc_real=E.auprc(s[rp], s[hn]), rec1_real=E.recall_at_fpr(s[rp], s[hn], 0.01),
                auprc_allpos=E.auprc(s[ap], s[hn]), n_real_pos=int(rp.sum()), n_hard=int(hn.sum()))


class Net:
    """numpy-exportable head (torch module + normalisation)."""


def fit(E_tr, L_tr, y, w_role=None, feats="emb", hidden=(), drop=0.0, in_drop=0.0, wd=1e-4, lr=1e-3, bs=512, epochs=10, seed=0,
        label_smooth=0.0, mixup=0.0, hn_w=1.0, residual=False, threads=4, balance=True, roles=None, eval_cb=None, mu_sd=None):
    """Train; returns dict(net, mu, sd, feats, residual info, trace). eval_cb(epoch, score_fn) is called after each epoch (score_fn(E,L)->prob)."""
    import torch, torch.nn as nn
    torch.set_num_threads(threads); torch.manual_seed(seed); rng = np.random.default_rng(seed)
    X = np.concatenate([E_tr, L_tr], 1) if feats == "emb+logit" else E_tr
    n_emb = E_tr.shape[1]
    di = doorbell_idx()
    if residual: assert feats == "emb+logit"
    sub = X[:20000].astype(np.float32)
    mu, sd = (sub.mean(0), sub.std(0) + 1e-3) if mu_sd is None else mu_sd
    Xt = torch.from_numpy(X); mu_t, sd_t = torch.from_numpy(mu), torch.from_numpy(sd)
    wts = np.ones(len(y), np.float32)
    if balance: wts[y == 1] = (y == 0).sum() / (y == 1).sum()
    if hn_w != 1.0 and roles is not None: wts[np.isin(roles, ["hard", "knock"])] *= hn_w
    w_t, y_t = torch.from_numpy(wts / wts.mean()), torch.from_numpy(y.astype(np.float32))
    layers, d = [], X.shape[1]
    if in_drop: layers.append(nn.Dropout(in_drop))
    for h in hidden: layers += [nn.Linear(d, h), nn.ReLU(), nn.Dropout(drop)]; d = h
    last = nn.Linear(d, 1); layers.append(last)
    net = nn.Sequential(*layers)
    scale = nn.Parameter(torch.ones(1)) if residual else None
    if residual: nn.init.zeros_(last.weight); nn.init.zeros_(last.bias)
    params = list(net.parameters()) + ([scale] if residual else [])
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=wd) if hidden else torch.optim.Adam(params, lr=lr, weight_decay=wd)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    cols = torch.tensor([n_emb + i for i in di])

    def fwd(xraw, train=False):
        z = net((xraw - mu_t) / sd_t)[:, 0]
        if residual: z = z + scale[0] * xraw[:, cols].max(1)[0]
        return z

    def score_fn(Ee, Le):
        net.eval(); out = []
        Xe = np.concatenate([Ee, Le], -1) if feats == "emb+logit" else Ee
        sh = Xe.shape[:-1]; Xe = torch.from_numpy(np.ascontiguousarray(Xe.reshape(-1, Xe.shape[-1]), dtype=np.float32))
        with torch.no_grad():
            for i in range(0, len(Xe), 32768): out.append(fwd(Xe[i:i + 32768]))
        net.train(); return sigmoid(torch.cat(out).numpy()).reshape(sh)

    trace = []
    for ep in range(epochs):
        perm = torch.from_numpy(rng.permutation(len(y))); tl = 0.0
        for i in range(0, len(perm), bs):
            ix = perm[i:i + bs]
            x = Xt[ix].float(); yy = y_t[ix]; ww = w_t[ix]
            if mixup:
                lam = torch.from_numpy(rng.beta(mixup, mixup, len(ix)).astype(np.float32)); j = torch.randperm(len(ix))
                # mixup in feature space: raw (un-normalised) features and the zero-shot logit column are mixed linearly as well
                x = lam[:, None] * x + (1 - lam[:, None]) * x[j]; yy = lam * yy + (1 - lam) * yy[j]; ww = lam * ww + (1 - lam) * ww[j]
            if label_smooth: yy = yy * (1 - label_smooth) + label_smooth / 2
            loss = (nn.functional.binary_cross_entropy_with_logits(fwd(x, True), yy, reduction="none") * ww).mean()
            opt.zero_grad(); loss.backward(); opt.step(); tl += float(loss.detach()) * len(ix)
        sched.step()
        rec = dict(epoch=ep, train_loss=tl / len(y))
        if eval_cb is not None: rec.update(eval_cb(ep, score_fn) or {})
        trace.append(rec)
    return dict(net=net, mu=mu, sd=sd, feats=feats, residual=residual, scale=float(scale.item()) if residual else None, score_fn=score_fn,
                trace=trace, n_emb=n_emb)


def export(path, fitted):
    """-> .npz readable by heads.Head (supports the residual-on-zero-shot-logit extension)."""
    import torch.nn as nn
    layers = [(l.weight.detach().numpy().T.copy(), l.bias.detach().numpy().copy()) for l in fitted["net"] if isinstance(l, nn.Linear)]
    d = dict(feats=fitted["feats"], mu=fitted["mu"], sd=fitted["sd"], n_layers=len(layers))
    for i, (W, b) in enumerate(layers): d[f"W{i}"], d[f"b{i}"] = W, b
    if fitted["residual"]:
        d["res_scale"] = np.float32(fitted["scale"]); d["res_cols"] = np.array([fitted["n_emb"] + i for i in doorbell_idx()])
    np.savez(path, **d)


def val_clip_metrics(score_fn, Ev, Lv, mv):
    """score_fn on val clip features [N,F,D] -> clip max -> AUPRC / recall@1%FPR vs hard negatives (+ real/synth recall)."""
    sc = score_fn(np.asarray(Ev), np.asarray(Lv)).max(1)
    y = mv.label.values; hard = mv.role.isin(["hard_negative", "knock"]).values
    ph, nh = sc[y == 1], sc[hard]
    # selection positives: real doorbells + synthetic family NOT used in training ('electronic'); the other val synth families are training
    # families (different seeds) and inflate val metrics of heads trained on the mixture
    sel = (mv.role.values == "doorbell") | ((mv.role.values == "doorbell_synth") & (mv.synth_family.values == "electronic"))
    return dict(val_auprc_hard=E.auprc(ph, nh), val_rec1_hard=E.recall_at_fpr(ph, nh, 0.01), val_auprc_sel=E.auprc(sc[sel], nh),
                val_rec1_sel=E.recall_at_fpr(sc[sel], nh, 0.01))
