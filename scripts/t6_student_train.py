#!/usr/bin/env python
"""Trial 6: distil the teacher ensemble into a small causal student (PretrainedSED frame_mn10 / frame_mn06).
Data: data/distill/{audio.npy, labels.npz} (t6_consolidate.py): curated SedMix windows with GT frame targets + 48 h mining-stream windows (GT = all negative), teacher logit per 1 s bin.
Loss = lam_gt * frame-BCE(binary frame logit, GT 40 ms frames; label-quality weight) + alpha * [ soft-BCE(sigmoid(z_bin/tau) vs sigmoid(tz/tau)) + beta * Huber(z_bin, tz) ] * bin weights
       (bin weights: ramp over the window, last second x2; tail weight 1 + gamma * sigmoid(tz) on bins without GT doorbell frames) + lam_aud * KD of the other 445 AudioSet-strong outputs to the ORIGINAL student (frozen copy).
Random context crops (keep the last W in {4,6,8,10} s of the window) with prob p_crop so the student works for short streaming windows.
usage: t6_student_train.py --name s1 --key frame_mn10 --device cuda:0 --steps 12000"""
import argparse, json, sys, time, copy, os
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
import torch, torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader, WeightedRandomSampler
from doorbell.student import Student
ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True); ap.add_argument("--key", default="frame_mn10"); ap.add_argument("--device", default="cuda:0"); ap.add_argument("--steps", type=int, default=12000)
ap.add_argument("--bs", type=int, default=64); ap.add_argument("--lr", type=float, default=1e-3); ap.add_argument("--lr-head", type=float, default=0.0, help="0: same as --lr"); ap.add_argument("--wd", type=float, default=0.01); ap.add_argument("--warmup", type=int, default=300)
ap.add_argument("--lam-gt", type=float, default=0.5); ap.add_argument("--alpha", type=float, default=1.0); ap.add_argument("--tau", type=float, default=1.0); ap.add_argument("--beta", type=float, default=0.05)
ap.add_argument("--gamma", type=float, default=4.0); ap.add_argument("--lam-aud", type=float, default=0.02); ap.add_argument("--p-crop", type=float, default=0.5)
ap.add_argument("--w-top", type=float, default=3.0); ap.add_argument("--w-mid", type=float, default=1.5); ap.add_argument("--w-s", type=float, default=2.0); ap.add_argument("--workers", type=int, default=3); ap.add_argument("--save-every", type=int, default=2000); ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--init", default="", help="continue from a student checkpoint"); ap.add_argument("--gain-db", type=float, default=4.0)
a = ap.parse_args()
OUT = ROOT / "data/students" / a.name; OUT.mkdir(parents=True, exist_ok=True); json.dump(vars(a), open(OUT / "args.json", "w"))
torch.manual_seed(a.seed); np.random.seed(a.seed); dev = torch.device(a.device)
D = ROOT / os.environ.get("DISTILL_DIR", "data/distill"); L = np.load(D / "labels.npz"); gt, wq, tz, kind = L["gt"], L["w"], L["tz"], L["kind"]; N = len(tz)
sw = np.ones(N); sw[kind == "mine_top"] = a.w_top; sw[kind == "mine_mid"] = a.w_mid; sw[(kind == "mine_s_top") | (kind == "mine_s_gap")] = a.w_s
print(f"windows {N}; sampling weights: mix {np.sum(sw[~np.char.startswith(kind.astype(str), 'mine')]):.0f} mine {np.sum(sw[np.char.startswith(kind.astype(str), 'mine')]):.0f}", flush=True)

class DS(Dataset):
    def __init__(self): self.A = None
    def __len__(self): return N
    def __getitem__(self, i):
        if self.A is None: self.A = np.load(D / "audio.npy", mmap_mode="r")
        return torch.from_numpy(np.asarray(self.A[i], np.float32) / 32768.0), torch.from_numpy(gt[i].astype(np.float32)), torch.tensor(wq[i]), torch.from_numpy(tz[i].astype(np.float32))

def main():
    S = Student(a.key, a.init or None, dev); S.train()
    ref = Student(a.key, None, dev).eval()
    for p in ref.parameters(): p.requires_grad_(False)
    other = torch.tensor([i for i in range(447) if i not in S.tidx], device=dev)
    hp = [p for n, p in S.m.named_parameters() if n.startswith("strong_head") or n.startswith("weak_head")]; bp = [p for n, p in S.m.named_parameters() if not (n.startswith("strong_head") or n.startswith("weak_head"))]
    opt = torch.optim.AdamW([dict(params=bp, lr=a.lr), dict(params=hp, lr=a.lr_head or a.lr)], weight_decay=a.wd); base = [g["lr"] for g in opt.param_groups]
    scaler = torch.amp.GradScaler()
    sampler = WeightedRandomSampler(torch.from_numpy(sw), a.steps * a.bs, replacement=True, generator=torch.Generator().manual_seed(a.seed))
    dl = DataLoader(DS(), batch_size=a.bs, sampler=sampler, num_workers=a.workers, drop_last=True, prefetch_factor=4, persistent_workers=True)
    ramp = torch.tensor([0.3, 1, 1, 1, 1, 1, 1, 1, 1, 2.0], device=dev); rng = np.random.default_rng(a.seed); t0 = time.time(); acc = {}
    for step, (x, y, w, z_t) in enumerate(dl, 1):
        f = min(1.0, step / a.warmup) * (0.02 + 0.98 * 0.5 * (1 + np.cos(np.pi * min(1.0, step / a.steps))))
        for g, b in zip(opt.param_groups, base): g["lr"] = b * f
        x, y, w, z_t = x.to(dev, non_blocking=True), y.to(dev), w.to(dev), z_t.to(dev)
        if a.gain_db > 0:  # random gain (per window), teacher target kept (loudness-augmented teachers)
            x = (x * 10 ** (torch.empty(len(x), 1, device=dev).uniform_(-a.gain_db, a.gain_db) / 20)).clamp(-1, 1)
        c0 = 0
        if rng.random() < a.p_crop: c0 = int(rng.choice([2, 4, 6]))      # keep the last 10-c0 seconds
        xs, ys, zs, rs = x[:, c0 * 16000:], y[:, c0 * 25:], z_t[:, c0:], ramp[c0:]
        lg = S.frame_logits(xs)                                          # [B,F,447] (fp16 autocast)
        z = torch.logsumexp(lg[..., S.tidx].float(), -1); zb = Student.bins(z)           # [B,F], [B,nb]
        pos_bin = Student.bins(ys).clamp(0, 1) if False else ys.reshape(len(ys), -1, 25).max(2).values
        wf = torch.where(ys > 0, w[:, None], torch.ones_like(ys))
        l_gt = (F.binary_cross_entropy_with_logits(z, ys, reduction="none") * wf).mean()
        pT = torch.sigmoid(zs / a.tau); l_soft = F.binary_cross_entropy_with_logits(zb / a.tau, pT, reduction="none") - F.binary_cross_entropy(pT.clamp(1e-6, 1 - 1e-6), pT, reduction="none")
        l_hub = F.huber_loss(zb.clamp(-12, 12), zs.clamp(-12, 12), reduction="none", delta=1.0)
        bw = rs[None, :] * (1 + a.gamma * torch.sigmoid(zs) * (pos_bin == 0).float()); bw = bw / bw.mean()
        l_kd = ((l_soft + a.beta * l_hub) * bw).mean()
        if a.lam_aud > 0:
            with torch.no_grad(): tl = ref.frame_logits(xs)[..., other].float()
            sa = lg[..., other].float(); neg = (pos_bin.max(1).values == 0)
            l_aud = (F.binary_cross_entropy_with_logits(sa[neg], torch.sigmoid(tl[neg]), reduction="none").sum(-1).mean()) if neg.any() else z.sum() * 0
            l_aud = l_aud - (F.binary_cross_entropy(torch.sigmoid(tl[neg]).clamp(1e-6, 1 - 1e-6), torch.sigmoid(tl[neg]), reduction="none").sum(-1).mean() if neg.any() else 0)
        else: l_aud = z.sum() * 0
        loss = a.lam_gt * l_gt + a.alpha * l_kd + a.lam_aud * l_aud
        opt.zero_grad(set_to_none=True); scaler.scale(loss).backward(); scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(S.parameters(), 2.0); scaler.step(opt); scaler.update()
        for k, v in (("loss", loss), ("gt", l_gt), ("kd", l_kd), ("soft", l_soft.mean()), ("hub", l_hub.mean()), ("aud", l_aud)): acc[k] = acc.get(k, 0) + float(v)
        if step % 100 == 0:
            print(f"step {step} " + " ".join(f"{k} {v/100:.4f}" for k, v in acc.items()) + f" lr {f:.3f} {(time.time()-t0)/step:.3f}s/step", flush=True); acc = {}
        if step % a.save_every == 0 or step == a.steps:
            torch.save(dict(state=S.m.state_dict(), cfg=vars(a), step=step), OUT / (f"step{step}.pt")); torch.save(dict(state=S.m.state_dict(), cfg=vars(a), step=step), OUT / "last.pt")
    print("done", time.time() - t0)

if __name__ == "__main__":
    main()
