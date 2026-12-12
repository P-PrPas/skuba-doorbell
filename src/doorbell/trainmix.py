"""Training-mixture generator: 2 s, 16 kHz augmented windows from TRAIN-split pools only (split_assignment.csv).

Window roles (probabilities in ROLE_P): pos (0.30) | hard (0.30) | knock (0.05) | general (0.25) | bg (0.10).
Positives: real train doorbells (FSD50K: energy active region; AudioSet: teacher-localized span (scripts/localize_audioset_pos.py) + energy)
  or synthetic (families dingdong/westminster/buzzer/intercom only; `electronic` is held out), ~35% synth. Label 1 iff >= MIN_ACTIVE_S of
  active doorbell sound lies inside the window; 25% of positive windows are partial (onset in the last 0.5-1 s, or decay tail).
Conditions (all roles): reverb with a train RIR (50%) on the source, background at SNR U(-10, 25) dB (benchmark SNR definition: active-region
  power / background power over the same region; 8% 'clean' = room tone at 30-45 dB), cheap-mic on the mix (25%), loudness U(-40,-10) dBFS.
  A second negative event is mixed into ~20% of pos/neg windows. Everything is deterministic in (seed, window index).
"""
import numpy as np
import pandas as pd
from pathlib import Path
from . import mixing as M
from . import synth as S
from .audio_io import load_16k_mono
from .bgpool import BGPool, BG_KINDS, BG_P, load_assignment

ROOT = Path(__file__).resolve().parents[2]
SR = 16000
WIN = 2 * SR
HOP10 = 160  # 10 ms frames (mixing.frame_db)
MIN_ACTIVE_S = 0.3
ROLES = ["pos", "hard", "knock", "general", "bg"]
ROLE_P = [0.30, 0.30, 0.05, 0.25, 0.10]
P_SYNTH = 0.35          # of positives
P_FSD = 0.40            # of real positives
P_PARTIAL = 0.25        # of positives
P_REVERB, P_CHEAP, P_SECOND, P_CLEAN = 0.5, 0.25, 0.20, 0.08
SNR_RANGE, LOUD_RANGE = (-10.0, 25.0), (-40.0, -10.0)


def active_mask(x, rel_db=-25.0, abs_db=-80.0):
    fd, idx = M.frame_db(x)
    return (fd >= max(fd.max() + rel_db, abs_db)) & (fd > abs_db)


class TrainMix:
    def __init__(self, seed=1234, loc_csv=None):
        a = load_assignment()
        a = a[a.split == "train"]
        self.seed = seed
        self.pool = BGPool("train", a)
        self.fsd_pos = a[(a.role == "doorbell") & (a.corpus == "fsd50k")].reset_index(drop=True)
        loc = pd.read_csv(loc_csv or ROOT / "data/cache/trainmix/as_pos_loc.csv")
        self.as_loc = loc[loc.decision == "keep"].reset_index(drop=True)
        self.neg = {}
        for role in ("hard_negative", "knock", "general_negative"):
            d = a[a.role == role].reset_index(drop=True)
            d["cls"] = d.labels.astype(str).str.split(",").str[0]
            cls = d.cls.value_counts()
            w = np.sqrt(cls.values.astype(float)); w /= w.sum()  # sqrt-balanced class sampling
            self.neg[role] = (d, list(cls.index), w, {c: np.flatnonzero(d.cls.values == c) for c in cls.index})

    # ------------------------------------------------------------------ sources
    def _neg_row(self, role, rng):
        d, cls, w, idx = self.neg[role]
        c = cls[int(rng.choice(len(cls), p=w))]
        return d.iloc[int(rng.choice(idx[c]))]

    def _neg_crop(self, role, rng):
        """2 s crop of a negative clip, preferring active regions -> (segment(WIN+ctx), meta). Returns (x_ctx [CTX+WIN], row)."""
        r = self._neg_row(role, rng)
        x = load_16k_mono(ROOT / r.path).astype(np.float64)
        return x, r

    def _crop(self, x, mask, rng, mode="full"):
        """Pick the window start (samples; <0 or past the end = zero pad). mode: full (window contains active sound), onset (a bout starts
        in the last 0.5-1 s of the window) or tail (window starts 0.3-1 s before a bout ends). -> (start, active seconds inside window or None)."""
        n = len(x)
        act = np.flatnonzero(mask)
        for _ in range(12):
            if mode == "full" or len(act) == 0:
                c = int(rng.choice(act)) * HOP10 if (len(act) and rng.random() < 0.85) else int(rng.integers(0, max(n, 1)))
                st = c - int(rng.uniform(0.15, 1.85) * SR)
                st = int(np.clip(st, 0, n - WIN)) if n >= WIN else -int(rng.uniform(0, WIN - n))
            else:
                runs = np.flatnonzero(np.diff(np.r_[-10 ** 9, act]) > 30)  # bouts separated by > 0.3 s of inactivity
                ri = int(rng.integers(len(runs)))
                a0 = act[runs[ri]]; a1 = act[runs[ri + 1] - 1] if ri + 1 < len(runs) else act[-1]
                st = a0 * HOP10 - int(rng.uniform(1.0, 1.5) * SR) if mode == "onset" else a1 * HOP10 + 400 - int(rng.uniform(0.3, 1.0) * SR)
            f0, f1 = max(st, 0) // HOP10, max(min(st + WIN, n) - 400, 0) // HOP10 + 1
            a_s = float(mask[f0:f1].sum()) * 0.01
            if len(act) == 0 or a_s >= MIN_ACTIVE_S:
                return st, a_s
        return st, None

    def _segment(self, x, st, ctx):
        """x[st-ctx : st+WIN] with zero padding outside the clip."""
        lo, hi = st - ctx, st + WIN
        out = np.zeros(hi - lo)
        a, b = max(lo, 0), min(hi, len(x))
        if b > a:
            out[a - lo:b - lo] = x[a:b]
        return out

    # ------------------------------------------------------------------ one window
    def make(self, i):
        rng = np.random.default_rng([self.seed, int(i)])
        role = ROLES[int(rng.choice(len(ROLES), p=ROLE_P))]
        meta = dict(idx=int(i), role=role, label=int(role == "pos"), src="", src_corpus="", src_class="", partial="", active_s=np.nan,
                    reverb=0, rir="", cheap=0, bg_type="", bg_src="", snr_db=np.nan, clean=0, second="", second_rel_db=np.nan, loud_dbfs=np.nan)
        # ---- main event source layer (2 s window, dry) and optional reverb of the context
        use_rev = rng.random() < P_REVERB and role != "bg"
        ctx = int(1.5 * SR) if use_rev else 0
        seg = None
        if role == "pos":
            mode = "full"
            if rng.random() < P_PARTIAL:
                mode = str(rng.choice(["onset", "tail"]))
            for _try in range(6):
                if rng.random() < P_SYNTH:
                    fam = S.TRAIN_FAMILIES[int(rng.integers(len(S.TRAIN_FAMILIES)))]
                    sd = int(rng.integers(0, 1_000_000))
                    x, m = S.synth_doorbell(fam, sd); x = x.astype(np.float64)
                    mask = active_mask(x); corp, src, cls = "synth", f"synth:{fam}:{sd}", fam
                elif rng.random() < P_FSD:
                    r = self.fsd_pos.iloc[int(rng.integers(len(self.fsd_pos)))]
                    x = load_16k_mono(ROOT / r.path).astype(np.float64)
                    mask = active_mask(x); corp, src, cls = "fsd50k", r.path, "doorbell"
                else:
                    r = self.as_loc.iloc[int(rng.integers(len(self.as_loc)))]
                    x = load_16k_mono(ROOT / r.path).astype(np.float64)
                    mask = active_mask(x)
                    f0, f1 = int(r.span_start * 100), int(r.span_end * 100) + 1
                    m2 = np.zeros_like(mask); m2[f0:f1] = mask[f0:f1]
                    if m2.sum() < 30:  # energy mask empty inside span -> use the whole span
                        m2[f0:f1] = True
                    mask = m2; corp, src, cls = "audioset", r.path, "doorbell"
                if np.abs(x).max() < 1e-4 or mask.sum() < 30:
                    continue
                st, a_s = self._crop(x, mask, rng, mode)
                if a_s is None and mode != "full":
                    st, a_s = self._crop(x, mask, rng, "full"); mode = "full"
                if a_s is None:
                    continue
                seg = self._segment(x, st, ctx)
                meta.update(src=src, src_corpus=corp, src_class=cls, partial="" if mode == "full" else mode, active_s=a_s)
                break
            if seg is None:  # fall back to a synthetic window (always succeeds)
                fam = S.TRAIN_FAMILIES[int(rng.integers(len(S.TRAIN_FAMILIES)))]
                x, _ = S.synth_doorbell(fam, int(rng.integers(0, 1_000_000))); x = x.astype(np.float64)
                st, a_s = self._crop(x, active_mask(x), rng, "full")
                seg = self._segment(x, st, ctx); meta.update(src=f"synth:{fam}", src_corpus="synth", src_class=fam, active_s=a_s or 0.0)
        elif role != "bg":
            nrole = dict(hard="hard_negative", knock="knock", general="general_negative")[role]
            x, r = self._neg_crop(nrole, rng)
            mask = active_mask(x) if np.abs(x).max() > 1e-4 else np.zeros(max(len(x) // HOP10, 1), bool)
            st, a_s = self._crop(x, mask, rng, "full")
            seg = self._segment(x, st, ctx)
            meta.update(src=r.path, src_corpus=r.corpus, src_class=r.cls, active_s=a_s or 0.0)
        # ---- reverb
        if seg is not None and use_rev:
            kind = "real" if rng.random() < 0.5 else "sim"
            h, rp = self.pool.random_rir(rng, kind)
            seg = M.apply_rir(seg, h)[ctx:ctx + WIN]
            meta.update(reverb=1, rir=rp)
        elif seg is not None:
            seg = seg[ctx:]
        # ---- background + SNR
        clean = role != "bg" and rng.random() < P_CLEAN
        kind = "roomtone" if (clean or (role == "bg" and rng.random() < 0.05)) else str(rng.choice(BG_KINDS, p=BG_P))
        if role == "bg":
            bg, bsrc = self.pool.sample(kind, 2.0, rng)
            mix = bg
            meta.update(bg_type=kind, bg_src=bsrc)
        else:
            sig = np.asarray(seg, np.float64)
            if np.abs(sig).max() < 1e-6:
                sig = sig + rng.normal(0, 1e-4, len(sig))
            on, off = M.active_region(sig)
            snr = rng.uniform(35, 45) if clean else rng.uniform(*SNR_RANGE)
            for _ in range(6):
                bg, bsrc = self.pool.sample(kind, 2.0, rng)
                g = M.scale_bg_for_snr(sig, bg, on, off, snr)
                if abs(M.measured_snr(sig, bg * g, on, off) - snr) < 0.5:
                    break
            mix = sig + bg * g
            meta.update(bg_type=kind, bg_src=bsrc, snr_db=float(M.measured_snr(sig, bg * g, on, off)), clean=int(clean))
            # ---- second negative event
            if rng.random() < P_SECOND:
                nrole = str(rng.choice(["hard_negative", "general_negative", "knock"], p=[0.5, 0.35, 0.15]))
                x2, r2 = self._neg_crop(nrole, rng)
                mk2 = active_mask(x2) if np.abs(x2).max() > 1e-4 else np.zeros(max(len(x2) // HOP10, 1), bool)
                st2, _ = self._crop(x2, mk2, rng, "full")
                s2 = self._segment(x2, st2, 0)
                if np.abs(s2).max() > 1e-6:
                    on2, off2 = M.active_region(s2)
                    rel = rng.uniform(-10, 5) if role == "pos" else rng.uniform(-8, 6)
                    g2 = np.sqrt(M.region_power(sig, on, off) * 10 ** (rel / 10) / M.region_power(s2, on2, off2))
                    mix = mix + s2 * g2
                    meta.update(second=r2.path, second_rel_db=float(rel))
        if rng.random() < P_CHEAP:
            mix, _ = M.cheap_mic(mix, rng); meta["cheap"] = 1
        tgt = rng.uniform(*LOUD_RANGE)
        mix = M.set_loudness(mix, tgt)
        meta["loud_dbfs"] = float(tgt)
        w16 = np.round(np.clip(mix, -1, 1) * 32767).astype(np.int16)
        return w16, meta
