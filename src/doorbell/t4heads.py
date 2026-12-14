"""Trial 4 (hard-negative mining) helpers for the cheap family: BEATs-2 s embedding heads.

* load_base()/load_extra(): training embeddings (trainmix v1 100k windows; Trial-4 extra windows from the 10 s mixture: Freesound / strong crops / synth_neg).
* train_head(): GPU MLP (768-512-1, same recipe as mlp_0: input dropout .2, dropout .5, AdamW wd 1e-2, 12 epochs, cosine) with per-sample weights (positive balance, label quality,
  mined-negative weight) and an optional top-k (OHEM) term on the hardest negatives of every batch -> tail-targeting loss.
* val-union selection: real-event recall at <= 1 FA/h on val_long + val_long2 (36 h), FA attribution by overlapping distractor class / scene kind.
* mine(): top-K false-alarm frames of a negative-only mining stream (NMS 3 s), class attribution from distractors.csv / scenes.csv.
"""
import glob, io, json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from . import eval as E
from .benchver import CACHE_ROOT, BENCH

ROOT = Path(__file__).resolve().parents[2]
BEATS = CACHE_ROOT / "beats_w2"


def load_base(curated=False):
    from .headtrain import load_train
    Em, _, M = load_train("data/cache/trainmix_beats_w2")
    y, w, role = M.label.values.astype(np.float32), np.ones(len(M), np.float32), M.role.values.astype(str)
    if curated:  # Trial 5: metadata curation of the FSD50K train positives (not_doorbell -> hard negative / dropped, mechanical handbell weight 0.5)
        from .curation import relabel_windows
        y, w, keep, st = relabel_windows(y, w, M.src.fillna("").values); print("curation base:", st, flush=True)
        Em, y, role, w = Em[keep], y[keep], role[keep], w[keep]
    return Em, y, role, w


def load_extra(d="data/cache/t4_trainwin_beats_w2", curated=False):
    Es, Ms = [], []
    for f in sorted(glob.glob(str(ROOT / d / "shard_*.npz"))):
        z = np.load(f); Es.append(z["emb"]); Ms.append(pd.read_json(io.StringIO(str(z["meta"]))))
    M = pd.concat(Ms, ignore_index=True); Ee = np.concatenate(Es)
    y, w = M.label.values.astype(np.float32), M.w.values.astype(np.float32)
    if curated:
        from .curation import relabel_windows
        y, w, keep, st = relabel_windows(y, w, M.src.fillna("").values); print("curation extra:", st, flush=True)
        Ee, y, w, M = Ee[keep], y[keep], w[keep], M[keep].reset_index(drop=True)
    return Ee, y, ("x_" + M.role).values.astype(str), w, M


def train_head(E_tr, y, w, device="cuda:1", seed=0, hidden=512, drop=0.5, in_drop=0.2, wd=1e-2, lr=1e-3, bs=512, epochs=12, topk_frac=0.0, topk_lam=0.0, mu_sd=None):
    """E_tr f16 [N,768], y {0,1}, w per-sample weight (already includes positive balance etc.) -> head dict (numpy)."""
    dev = torch.device(device); g = torch.Generator(device="cpu").manual_seed(seed); torch.manual_seed(seed)
    X = torch.from_numpy(E_tr).to(dev); Y = torch.from_numpy(y.astype(np.float32)).to(dev); W = torch.from_numpy((w / w.mean()).astype(np.float32)).to(dev)
    if mu_sd is None:
        sub = X[torch.randperm(len(X), generator=g)[:50000].to(dev)].float(); mu, sd = sub.mean(0), sub.std(0) + 1e-3
    else:
        mu, sd = [torch.from_numpy(v).to(dev) for v in mu_sd]
    net = nn.Sequential(nn.Dropout(in_drop), nn.Linear(X.shape[1], hidden), nn.ReLU(), nn.Dropout(drop), nn.Linear(hidden, 1)).to(dev)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=wd); steps = epochs * ((len(X) + bs - 1) // bs)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps); net.train()
    for ep in range(epochs):
        perm = torch.randperm(len(X), generator=g).to(dev)
        for i in range(0, len(perm), bs):
            ix = perm[i:i + bs]; x = (X[ix].float() - mu) / sd; yy, ww = Y[ix], W[ix]
            l = nn.functional.binary_cross_entropy_with_logits(net(x)[:, 0], yy, reduction="none")
            loss = (l * ww).mean()
            if topk_lam > 0:
                ln = l[yy == 0]
                if len(ln) > 0: loss = loss + topk_lam * torch.topk(ln, max(1, int(np.ceil(topk_frac * len(ln))))).values.mean()
            opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    net.eval(); lin = [m for m in net if isinstance(m, nn.Linear)]
    return dict(mu=mu.cpu().numpy(), sd=sd.cpu().numpy(), layers=[(m.weight.detach().cpu().numpy().T.copy(), m.bias.detach().cpu().numpy().copy()) for m in lin])


def export(path, h):
    d = dict(feats="emb", mu=h["mu"], sd=h["sd"], n_layers=len(h["layers"]))
    for i, (W, b) in enumerate(h["layers"]): d[f"W{i}"], d[f"b{i}"] = W, b
    np.savez(path, **d)


def score(h, Emb, device="cuda:1", bs=65536):
    """Emb [...,768] (any leading shape, np f16/f32) -> probability."""
    dev = torch.device(device); sh = Emb.shape[:-1]; Emb = Emb.reshape(-1, Emb.shape[-1]); out = []
    mu, sd = torch.from_numpy(h["mu"]).to(dev), torch.from_numpy(h["sd"]).to(dev)
    (W0, b0), (W1, b1) = [(torch.from_numpy(W).to(dev), torch.from_numpy(b).to(dev)) for W, b in h["layers"]]
    with torch.no_grad():
        for s in range(0, len(Emb), bs):
            x = (torch.from_numpy(np.ascontiguousarray(Emb[s:s + bs], dtype=np.float32)).to(dev) - mu) / sd
            out.append(torch.sigmoid((torch.relu(x @ W0 + b0) @ W1 + b1)[:, 0]).cpu().numpy())
    return np.concatenate(out).reshape(sh)


# ------------------------------------------------------------------ validation-union selection
class ValUnion:
    def __init__(self):
        self.ev = E.load_events("val_union"); self.dis = E.load_distractors("val_union"); self.ign = E.knock_ign("val_union")
        self.sc = pd.read_csv(BENCH / "val_long/stream/scenes.csv"); s2 = pd.read_csv(BENCH / "val_long2/stream/scenes.csv"); s2["start_s"] += E.UNION_SHIFT_S
        self.scenes = pd.concat([self.sc, s2], ignore_index=True)
        self.emb = np.concatenate([np.load(BEATS / "val_long_stream_emb.npy"), np.load(BEATS / "val_long2_stream_emb.npy")])
        self.rm = E.real_mask(self.ev)
        from .curation import curated_mask
        self.cm = curated_mask(self.ev); self.hours = len(self.emb) / 3600

    def select(self, scores, hop=1.0, curated=False):
        """-> dict(best op with recall_real at <=1 FA/h on the 36 h union, FA classes)"""
        b = E.grid_search(scores, self.ev, hop, len(scores) * hop / 3600, ign=self.ign, tune_mask=self.cm if curated else None)
        d = E.detect(E.smooth(scores, b["k"]), b["thr"], hop)
        hit, lat, fa, used = E.match(d, self.ev.on_g.values, self.ev.off_g.values, ign=self.ign, return_used=True)
        seg1 = self.ev.part.values == "val_long"
        b = {k: v for k, v in b.items() if k != "hit"}
        b["recall_cur"] = float(hit[self.cm].mean()); b["recall_real_val_long"] = float(hit[self.rm & seg1].mean()); b["recall_real_val_long2"] = float(hit[self.rm & ~seg1].mean())
        b["fa_classes"] = self.fa_classes(d[~used])
        return b

    def fa_classes(self, t):
        cls = []
        for x in t:
            m = self.dis[(self.dis.on_g <= x) & (self.dis.off_g + E.TOL_S >= x)]
            if len(m): cls.append(str(m.source_class.iloc[0]))
            else:
                k = np.searchsorted(self.scenes.start_s.values, x, side="right") - 1
                cls.append("bg:" + str(self.scenes.kind.iloc[int(np.clip(k, 0, len(self.scenes) - 1))]))
        return pd.Series(cls, dtype=object).value_counts().to_dict()


# ------------------------------------------------------------------ mining
def mine_frames(scores, K=4000, nms=3, hop=1.0):
    """top-K frames by score with a NMS of `nms` frames (>= nms*hop s apart). -> frame indices (sorted by score desc)"""
    order = np.argsort(-scores, kind="stable"); taken = np.zeros(len(scores), bool); out = []
    for i in order:
        if len(out) >= K: break
        lo, hi = max(i - nms + 1, 0), min(i + nms, len(scores))
        if taken[lo:hi].any(): continue
        taken[i] = True; out.append(int(i))
    return np.array(out)


def attribute_mined(frames, dis, scenes, chunk_frames=600, hop=1.0):
    """class of the distractor overlapping the end time of each frame (else background scene kind)"""
    t = (frames + 1) * hop; cls = []
    for x in t:
        m = dis[(dis.on_g <= x) & (dis.off_g + E.TOL_S >= x)]
        if len(m): cls.append(str(m.source_class.iloc[0]))
        else:
            k = np.searchsorted(scenes.start_s.values, x, side="right") - 1
            cls.append("bg:" + str(scenes.kind.iloc[int(np.clip(k, 0, len(scenes) - 1))]))
    return np.array(cls)
