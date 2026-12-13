#!/usr/bin/env python
"""Trial 3b: fine-tune a PretrainedSED model (last N blocks + strong head) as a frame-level binary doorbell detector on the on-the-fly mixture
(src/doorbell/sedmix.py, TRAIN split only). Loss = frame BCE on logsumexp(Doorbell, Ding-dong) + 0.5 * clip-max BCE + lambda_kd * BCE(student, frozen teacher)
over the other 445 classes on windows without doorbell frames. Validation (val clips of benchmark v2, never test): AUPRC vs hard negatives on real + synthetic val positives.
usage: (source scripts/gpu_env.sh) DOORBELL_BENCH=v2 sed_finetune.py --model fpasst --name ft_fpasst_n4 --device cuda:0 --blocks 4 --steps 30000"""
import argparse, json, sys, time, copy
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
import torch, torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from doorbell import eval as E
from doorbell.benchver import BENCH
from doorbell.models_sed import load
from doorbell import sed_ft

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="fpasst"); ap.add_argument("--name", required=True); ap.add_argument("--device", default="cuda:0")
ap.add_argument("--blocks", type=int, default=4); ap.add_argument("--steps", type=int, default=30000); ap.add_argument("--bs", type=int, default=16)
ap.add_argument("--lr-bb", type=float, default=1e-5); ap.add_argument("--lr-head", type=float, default=3e-4); ap.add_argument("--wd", type=float, default=0.01)
ap.add_argument("--kd", type=float, default=0.02); ap.add_argument("--clip-w", type=float, default=0.5); ap.add_argument("--workers", type=int, default=6)
ap.add_argument("--eval-every", type=int, default=2500); ap.add_argument("--save-every", type=int, default=5000); ap.add_argument("--seed", type=int, default=1234)
ap.add_argument("--warmup", type=int, default=500); ap.add_argument("--val-limit", type=int, default=0)
# Trial 4 (hard-negative mining): continue from a checkpoint, mix mined 10 s negative windows (cut from the TRAIN mining streams around false-alarm frames) into the batches
ap.add_argument("--init", default="", help="start from this trainable-state ckpt (e.g. data/sed_ft/ft_fpasst_n4/last.pt); teacher/KD stays the original pretrained model")
ap.add_argument("--mined", default="", help="CSV(s), comma separated: columns file (flac chunk path), t_end (s inside the chunk, end of the FA frame)"); ap.add_argument("--mined-frac", type=float, default=0.3)
a = ap.parse_args()
OUT = ROOT / "data/sed_ft" / a.name; OUT.mkdir(parents=True, exist_ok=True)
dev = torch.device(a.device)
torch.manual_seed(a.seed); np.random.seed(a.seed)


MINED = pd.concat([pd.read_csv(f) for f in a.mined.split(",")], ignore_index=True) if a.mined else None


def mined_window(i):
    """10 s window of a mining stream chunk containing the FA frame at a random position (FA frame end 1.0-9.9 s into the window, causal deployment sees it at the end), random gain +-6 dB; all-negative targets."""
    rng = np.random.default_rng([a.seed, int(i), 99])
    r = MINED.iloc[int(rng.integers(len(MINED)))]
    info = sf.info(r.file); n = info.frames
    st = int(np.clip((r.t_end - rng.uniform(1.0, 9.9)) * 16000, 0, n - 160000))
    x, _ = sf.read(r.file, start=st, frames=160000, dtype="float32")
    x = np.clip(x * 10 ** (rng.uniform(-6, 6) / 20), -1, 1).astype(np.float32)
    return x, np.zeros(250, np.float32), np.float32(1.0)


class DS(Dataset):
    def __init__(self, n): self.n = n; self.mix = None
    def __len__(self): return self.n
    def __getitem__(self, i):
        if MINED is not None and np.random.default_rng([a.seed, int(i), 98]).random() < a.mined_frac:
            x, f, w = mined_window(i)
            return torch.from_numpy(x), torch.from_numpy(f), torch.tensor(w)
        if self.mix is None:
            from doorbell.sedmix import SedMix; self.mix = SedMix(a.seed)
        x, f, w, m = self.mix.make(i)
        return torch.from_numpy(x), torch.from_numpy(f), torch.tensor(w)


def load_val():
    mv = pd.read_csv(BENCH / "val/manifest.csv")
    if a.val_limit: mv = mv.iloc[:a.val_limit]
    from concurrent.futures import ThreadPoolExecutor
    def rd(i):
        x, sr = sf.read(str(BENCH / "val/clips" / f"{i}.flac"), dtype="int16"); assert sr == 16000
        o = np.zeros(160000, np.int16); o[:min(len(x), 160000)] = x[:160000]; return o
    with ThreadPoolExecutor(8) as ex: X = np.stack(list(ex.map(rd, mv.item_id)))
    return mv, X


@torch.no_grad()
def validate(m, tidx, mv, X, bs=32):
    m.eval(); sc = []
    for s in range(0, len(X), bs):
        x = torch.from_numpy(X[s:s + bs].astype(np.float32) / 32768).to(dev)
        with torch.autocast("cuda", dtype=torch.float16):
            lg = sed_ft.fwd(m, x)
        sc.append(torch.sigmoid(sed_ft.bin_logit(lg, tidx)).max(1).values.cpu().numpy())
    sc = np.concatenate(sc)
    pos = mv.label.values == 1; hard = (mv.role.values == "hard_negative")
    real = pos & (mv.role.values != "doorbell_synth")
    r = dict(auprc_hard=E.auprc(sc[pos], sc[hard]), auprc_hard_real=E.auprc(sc[real], sc[hard]),
             rec_fpr1_hard=E.recall_at_fpr(sc[pos], sc[hard], 0.01), rec_fpr1_hard_real=E.recall_at_fpr(sc[real], sc[hard], 0.01),
             auprc_all_neg=E.auprc(sc[pos], sc[~pos & (mv.role.values != "knock")]), knock_max=float(np.mean(sc[mv.role.values == "knock"] > E.thr_at_fpr(sc[~pos & (mv.role.values != "knock")], 0.01))))
    return r, sc


def main():
    m, labels = load(a.model); m.to(dev); m.eval()
    tidx = [labels.index("Doorbell"), labels.index("Ding-dong")]
    teacher = copy.deepcopy(m).eval()
    if a.init:
        sd = torch.load(a.init, map_location="cpu", weights_only=True); st = sd["state"] if "state" in sd else sd
        r = m.load_state_dict(st, strict=False); assert not r.unexpected_keys; print("init from", a.init, "step", sd.get("step"), flush=True)
    for p in teacher.parameters(): p.requires_grad_(False)
    groups = sed_ft.set_trainable(m, a.model, a.blocks)
    nb = sum(p.numel() for p in groups["backbone"]) / 1e6
    print(f"trainable: backbone {nb:.1f}M head {sum(p.numel() for p in groups['head'])/1e6:.2f}M", flush=True)
    opt = torch.optim.AdamW([dict(params=groups["backbone"], lr=a.lr_bb), dict(params=groups["head"], lr=a.lr_head)], weight_decay=a.wd) if a.blocks else \
          torch.optim.AdamW([dict(params=groups["head"], lr=a.lr_head)], weight_decay=a.wd)
    base = [g["lr"] for g in opt.param_groups]
    scaler = torch.amp.GradScaler()
    other = torch.tensor([i for i in range(447) if i not in tidx], device=dev)
    mv, X = load_val(); print("val clips", X.shape, flush=True)
    r0, _ = validate(m, tidx, mv, X); print("step 0 val", {k: round(v, 4) for k, v in r0.items()}, flush=True)
    hist = [dict(step=0, **r0)]; best = -1
    dl = DataLoader(DS(a.steps * a.bs), batch_size=a.bs, num_workers=a.workers, shuffle=False, drop_last=True, prefetch_factor=4, persistent_workers=True)
    json.dump(vars(a), open(OUT / "args.json", "w"))
    t0 = time.time(); acc = dict(loss=0, fr=0, cl=0, kd=0, n=0)
    for step, (x, y, w) in enumerate(dl, 1):
        lr_f = min(1.0, step / a.warmup) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1.0, step / a.steps))))
        for g, b in zip(opt.param_groups, base): g["lr"] = b * lr_f
        x, y, w = x.to(dev, non_blocking=True), y.to(dev), w.to(dev)
        with torch.autocast("cuda", dtype=torch.float16):
            lg = sed_ft.fwd(m, x)
            with torch.no_grad(): tl = sed_ft.fwd(teacher, x)
        z = sed_ft.bin_logit(lg, tidx)                                   # [B,F]
        wf = torch.where(y > 0, w[:, None], torch.ones_like(y))          # label-quality weight on positive frames
        l_fr = (F.binary_cross_entropy_with_logits(z, y, reduction="none") * wf).mean()
        zc, yc = z.max(1).values, (y.max(1).values > 0).float()
        l_cl = (F.binary_cross_entropy_with_logits(zc, yc, reduction="none") * torch.where(yc > 0, w, torch.ones_like(w))).mean()
        neg = (yc == 0)
        if neg.any() and a.kd > 0:
            s_o, t_o = lg[neg][..., other].float(), torch.sigmoid(tl[neg][..., other].float())
            l_kd = F.binary_cross_entropy_with_logits(s_o, t_o, reduction="none").sum(-1).mean()
            l_kd = l_kd - F.binary_cross_entropy(t_o.clamp(1e-6, 1 - 1e-6), t_o, reduction="none").sum(-1).mean()  # subtract teacher entropy -> 0 at match
        else:
            l_kd = z.sum() * 0
        loss = l_fr + a.clip_w * l_cl + a.kd * l_kd
        opt.zero_grad(set_to_none=True); scaler.scale(loss).backward(); scaler.unscale_(opt)
        torch.nn.utils.clip_grad_norm_([p for g in groups.values() for p in g], 1.0); scaler.step(opt); scaler.update()
        for k, v in (("loss", loss), ("fr", l_fr), ("cl", l_cl), ("kd", l_kd)): acc[k] += float(v)
        acc["n"] += 1
        if step % 100 == 0:
            n = acc.pop("n"); print(f"step {step} loss {acc['loss']/n:.4f} fr {acc['fr']/n:.4f} cl {acc['cl']/n:.4f} kd {acc['kd']/n:.3f} lr {lr_f:.3f} {(time.time()-t0)/step:.3f}s/step", flush=True)
            acc = dict(loss=0, fr=0, cl=0, kd=0, n=0)
        if step % a.eval_every == 0 or step == a.steps:
            r, _ = validate(m, tidx, mv, X); m.eval()
            hist.append(dict(step=step, **r)); print(f"step {step} VAL", {k: round(v, 4) for k, v in r.items()}, flush=True)
            json.dump(hist, open(OUT / "hist.json", "w"), indent=1)
            ck = dict(state=sed_ft.trainable_state(m), cfg=vars(a), step=step, val=r)
            torch.save(ck, OUT / "last.pt")
            if r["auprc_hard"] > best: best = r["auprc_hard"]; torch.save(ck, OUT / "best.pt"); print("  new best", round(best, 4), flush=True)
            if step % a.save_every == 0: torch.save(ck, OUT / f"step{step}.pt")
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
