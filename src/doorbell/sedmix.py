"""Trial 3b training mixture: 10 s windows (native input of the PretrainedSED models) with frame-level targets (250 frames x 40 ms),
TRAIN-split pools only (split_assignment.csv / data/bench_v2/positives.csv train rows / Freesound harvest, all train).

Window roles (ROLE_P): pos .42 | hard .14 (train hard negatives) | fs_hard .10 (Freesound hard negatives, elevator_ambiguous excluded) | knock .05 |
  general .10 | synthneg .09 (synth_neg.py: long beeps, alarms, phone trills, marimba/glockenspiel melodies) | bg .10.
Positive events: AudioSet train strong crops (weak rows: loss weight 0.3), FSD50K train doorbells, Freesound 300 (weight high 1.0 / medium 0.7 / low 0.3),
  synthetic dingdong/westminster/buzzer/intercom (25% of positives; `electronic` is never used). 1 doorbell event (75%) or 2 (25%); a 2nd negative event in 20%.
Negative windows carry 1-3 negative events (50/35/15%).
Conditions: event SNR U(-10,25) dB vs background over the event's active region (benchmark definition); 20% 'speaker' (loudspeaker chain + real train RIR,
  SNR U(0,15) like the v2 benchmark speaker condition), otherwise a train RIR on the event in 62.5% (=50% overall; real/sim 50/50); cheap-mic on the mix 20%;
  loudness U(-40,-10) dBFS; 8% 'clean' (room tone at 30-45 dB).
Targets: per-event active mask (frames within 25 dB of the event's loudest frame AFTER speaker/RIR, 0.3 s closing) at 10 ms -> 40 ms frames (>= 50% active = 1).
Everything is deterministic in (seed, index).
"""
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.ndimage import binary_closing
from . import mixing as M
from . import synth as S
from . import synth_neg as SN
from .audio_io import load_16k_mono
from .bgpool import BGPool, BG_KINDS, BG_P, load_assignment

ROOT = Path(__file__).resolve().parents[2]
SR = 16000
WIN_S = 10.0
WIN = int(WIN_S * SR)
NF = 250
HOP10 = 160
ROLES = ["pos", "hard", "fs_hard", "knock", "general", "synthneg", "bg"]
ROLE_P = [0.42, 0.14, 0.10, 0.05, 0.10, 0.09, 0.10]
P_SYNTH, P_SPEAKER, P_REV_GIVEN_NOT_SPK, P_CHEAP, P_SECOND_NEG, P_CLEAN, P_TWO_DB = 0.25, 0.20, 0.625, 0.20, 0.20, 0.08, 0.25
REAL_SRC_P = {"audioset": 0.35, "fsd": 0.20, "freesound": 0.45}
SNR_RANGE, LOUD_RANGE = (-10.0, 25.0), (-40.0, -10.0)
FS_W = {"high": 1.0, "medium": 0.7, "low": 0.3}


def event_mask(x, rel_db=-25.0, abs_db=-80.0):
    """Boolean per 10 ms frame (M.frame_db hop) of active sound, 0.3 s closing."""
    fd, _ = M.frame_db(x)
    m = (fd >= max(fd.max() + rel_db, abs_db)) & (fd > abs_db)
    return binary_closing(m, np.ones(30, bool), border_value=0) if m.any() else m


class SedMix:
    def __init__(self, seed=1234, curated=None):
        """curated (default: env DOORBELL_CURATED=1): Trial 5 metadata curation of the FSD50K/Freesound train positives (configs/doorbell_curation.yaml):
        not_doorbell items leave the positive pools (bell-like ones become train hard negatives, class `curated_bell`), mechanical_handbell positives get weight x0.5."""
        import os
        self.curated = (os.environ.get("DOORBELL_CURATED", "0") == "1") if curated is None else curated
        self.seed = seed
        a = load_assignment(); a = a[a.split == "train"]
        self.pool = BGPool("train", a)
        p = pd.read_csv(ROOT / "data/bench_v2/positives.csv"); p = p[p.split == "train"]
        as_ = p[p.corpus == "audioset"].copy(); as_["w"] = np.where(as_.label_quality == "strong", 1.0, 0.3)
        self.pos = dict(audioset=as_.reset_index(drop=True), fsd=p[p.corpus == "fsd50k"].reset_index(drop=True))
        fs = pd.read_csv(ROOT / "data/raw/freesound/freesound_doorbells.csv"); fs = fs[fs.split == "train"].copy()
        fs["w"] = fs.train_quality.map(FS_W).fillna(0.3)
        self.pos["freesound"] = fs.reset_index(drop=True)
        self.pos["fsd"] = self.pos["fsd"].assign(w=1.0)
        if self.curated:
            from .curation import train_map, curated_train_negatives, HANDBELL_W
            tm = train_map()
            for k in ("fsd", "freesound"):
                d = self.pos[k]; sub = d.path.map(lambda q: tm.get(q, ("", False))[0])
                d = d[sub != "not_doorbell"].copy(); d["w"] = d.w * np.where(sub[d.index] == "mechanical_handbell", HANDBELL_W, 1.0)
                self.pos[k] = d.reset_index(drop=True)
            self._curated_bell = curated_train_negatives()
        self.neg = {}
        for role, nrole in (("hard", "hard_negative"), ("knock", "knock"), ("general", "general_negative")):
            d = a[a.role == nrole].reset_index(drop=True); d["cls"] = d.labels.astype(str).str.split(",").str[0]
            cls = d.cls.value_counts(); w = np.sqrt(cls.values.astype(float)); w /= w.sum()
            self.neg[role] = (d, list(cls.index), w, {c: np.flatnonzero(d.cls.values == c) for c in cls.index})
        fh = pd.read_csv(ROOT / "data/raw/freesound/freesound_hardnegs.csv")
        fh = fh[(fh.split == "train") & (~fh.ambiguous.astype(bool)) & (fh["class"] != "elevator_ambiguous")].reset_index(drop=True)
        fh["cls"] = fh["class"]
        if self.curated:
            fh = pd.concat([fh, pd.DataFrame(dict(path=self._curated_bell.path.values, cls="curated_bell"))], ignore_index=True)
        cls = fh.cls.value_counts(); w = np.sqrt(cls.values.astype(float)); w /= w.sum()
        self.neg["fs_hard"] = (fh, list(cls.index), w, {c: np.flatnonzero(fh.cls.values == c) for c in cls.index})

    # ---------------------------------------------------------------- sources
    def _neg_row(self, role, rng):
        d, cls, w, idx = self.neg[role]
        c = cls[int(rng.choice(len(cls), p=w))]
        return d.iloc[int(rng.choice(idx[c]))]

    @staticmethod
    def _crop_around_active(x, max_s, rng):
        """<= max_s seconds of x containing active sound (random position around a random active frame)."""
        n = int(max_s * SR)
        if len(x) <= n:
            return x
        m = event_mask(x); act = np.flatnonzero(m)
        c = int(rng.choice(act)) * HOP10 if len(act) else int(rng.integers(0, len(x)))
        st = int(np.clip(c - rng.uniform(0.1, 0.9) * n, 0, len(x) - n))
        return x[st:st + n]

    def _neg_event(self, role, rng):
        """-> (dry waveform float64 <= 7 s, source id)"""
        if role == "synthneg":
            fam = SN.NEG_FAMILIES[int(rng.integers(len(SN.NEG_FAMILIES)))]
            sd = int(rng.integers(0, 1_000_000))
            return SN.synth_negative(fam, sd)[0].astype(np.float64), f"synthneg:{fam}:{sd}"
        r = self._neg_row(role, rng)
        x = load_16k_mono(ROOT / r.path).astype(np.float64)
        return self._crop_around_active(x, 7.0, rng), r.path

    def _pos_event(self, rng):
        """-> (dry waveform float64 <= 8 s, source id, loss weight)"""
        for _ in range(6):
            if rng.random() < P_SYNTH:
                fam = S.TRAIN_FAMILIES[int(rng.integers(len(S.TRAIN_FAMILIES)))]
                sd = int(rng.integers(0, 1_000_000))
                return S.synth_doorbell(fam, sd)[0].astype(np.float64), f"synth:{fam}:{sd}", 1.0
            k = str(rng.choice(list(REAL_SRC_P), p=list(REAL_SRC_P.values())))
            d = self.pos[k]; r = d.iloc[int(rng.integers(len(d)))]
            x = load_16k_mono(ROOT / r.path).astype(np.float64)
            if k == "audioset" and r.label_quality == "strong" and not pd.isna(r.crop_start_s):
                x = x[int(r.crop_start_s * SR):int(np.ceil(r.crop_end_s * SR))]
            w = float(r.w)
            if len(x) < 1600 or np.abs(x).max() < 1e-4:
                continue
            return self._crop_around_active(x, 8.0, rng), r.path, w
        x, _ = S.synth_doorbell("dingdong", int(rng.integers(0, 1_000_000)))
        return x.astype(np.float64), "synth:fallback", 1.0

    # ---------------------------------------------------------------- event processing
    def _process(self, x, rng, speaker, reverb):
        if speaker:
            x, _ = M.loudspeaker(x, rng)
            h, _ = self.pool.random_rir(rng, "real"); x = M.apply_rir(x, h, keep_len=len(x) + len(h))
        elif reverb:
            h, _ = self.pool.random_rir(rng, "real" if rng.random() < 0.5 else "sim"); x = M.apply_rir(x, h, keep_len=len(x) + len(h))
        return x

    @staticmethod
    def _place(x, t_on_act, m, max_len=WIN):
        """Place processed event x so that its first active frame lands at t_on_act (s, may be negative). -> (buf [WIN], mask100 [WIN/160])"""
        a0 = int(np.argmax(m)) if m.any() else 0
        st = int(round(t_on_act * SR)) - a0 * HOP10
        buf = np.zeros(WIN); mk = np.zeros(WIN // HOP10, bool)
        lo, hi = max(st, 0), min(st + len(x), WIN)
        if hi > lo:
            buf[lo:hi] = x[lo - st:hi - st]
        s100 = int(round(st / HOP10))
        for i in np.flatnonzero(m):
            j = i + s100
            if 0 <= j < len(mk): mk[j] = True
        return buf, mk

    def _t_on(self, act_dur, rng):
        u = rng.random()
        if u < 0.85:
            return rng.uniform(0.2, max(0.3, WIN_S - 0.2 - min(act_dur, 4.0)))
        if u < 0.925:
            return -rng.uniform(0.0, 0.5 * min(act_dur, 4.0))          # onset before the window start
        return WIN_S - rng.uniform(0.3, 0.8)                            # onset right before the window end

    # ---------------------------------------------------------------- one window
    def make(self, i):
        rng = np.random.default_rng([self.seed, int(i)])
        role = ROLES[int(rng.choice(len(ROLES), p=ROLE_P))]
        meta = dict(idx=int(i), role=role, snr=np.nan, speaker=0, reverb=0, cheap=0, n_pos=0, n_neg=0, w=1.0, src="")
        speaker = role != "bg" and rng.random() < P_SPEAKER
        reverb = (not speaker) and role != "bg" and rng.random() < P_REV_GIVEN_NOT_SPK
        clean = role != "bg" and (not speaker) and rng.random() < P_CLEAN
        kind = "roomtone" if (clean or (role == "bg" and rng.random() < 0.05)) else str(rng.choice(BG_KINDS, p=BG_P))
        bg, bsrc = self.pool.sample(kind, WIN_S, rng)       # unit RMS
        meta.update(bg_type=kind, speaker=int(speaker), reverb=int(reverb))
        mix = bg.copy(); target = np.zeros(WIN // HOP10, bool); weights = []
        pb_floor = 0.01

        def add_event(x, t_on, snr_db, is_pos, rel_to=None):
            nonlocal mix, target
            x = self._process(x, rng, speaker, reverb)
            m = event_mask(x)
            if not m.any() or np.abs(x).max() < 1e-7:
                return False
            act_dur = float(m.sum()) * 0.01
            buf, mk = self._place(x, t_on if t_on is not None else self._t_on(act_dur, rng), m)
            if not mk.any():
                return False
            i0, i1 = int(np.argmax(mk)), len(mk) - int(np.argmax(mk[::-1]))
            pe = float(np.mean(buf[i0 * HOP10:i1 * HOP10 + 240] ** 2)) + 1e-14
            pb = max(float(np.mean(bg[i0 * HOP10:i1 * HOP10 + 240] ** 2)), pb_floor)
            if rel_to is None:
                g = np.sqrt(pb * 10 ** (snr_db / 10) / pe)
            else:  # level relative to the main event's power
                g = np.sqrt(rel_to * 10 ** (snr_db / 10) / pe)
            mix = mix + buf * g
            if is_pos: target = target | mk
            return float(pe * g * g), pb

        main_pe = None
        if role == "pos":
            n_db = 2 if rng.random() < P_TWO_DB else 1
            snr = rng.uniform(*M.SPEAKER_SNR) if speaker else (rng.uniform(35, 45) if clean else rng.uniform(*SNR_RANGE))
            meta["snr"] = float(snr)
            for k in range(n_db):
                for _try in range(4):
                    x, src, w = self._pos_event(rng)
                    t_on = None
                    if k == 1:   # second doorbell: only where the first is not
                        t_on = rng.uniform(0.2, 9.0)
                    r = add_event(x, t_on, snr + (rng.uniform(-3, 3) if k else 0.0), True)
                    if r:
                        weights.append(w); meta["n_pos"] += 1; meta["src"] += src + "|"
                        if k == 0: main_pe = r[0]
                        break
            if rng.random() < P_SECOND_NEG and main_pe is not None:
                nrole = str(rng.choice(["hard", "general", "knock", "synthneg"], p=[0.4, 0.3, 0.1, 0.2]))
                x2, s2 = self._neg_event(nrole, rng)
                add_event(x2, None, rng.uniform(-10, 5), False, rel_to=main_pe); meta["n_neg"] += 1
        elif role != "bg":
            n_ev = int(rng.choice([1, 2, 3], p=[0.5, 0.35, 0.15]))
            for k in range(n_ev):
                nrole = role if k == 0 else str(rng.choice(["hard", "fs_hard", "general", "knock", "synthneg"], p=[0.3, 0.2, 0.25, 0.1, 0.15]))
                x, src = self._neg_event(nrole, rng)
                snr = rng.uniform(*M.SPEAKER_SNR) if speaker else (rng.uniform(35, 45) if clean else rng.uniform(*SNR_RANGE))
                if add_event(x, None, snr, False):
                    meta["n_neg"] += 1; meta["src"] += src + "|"
                    if k == 0: meta["snr"] = float(snr)
        if rng.random() < P_CHEAP:
            mix, _ = M.cheap_mic(mix, rng); meta["cheap"] = 1
        mix = M.set_loudness(mix, rng.uniform(*LOUD_RANGE))
        frames = target[: NF * 4].reshape(NF, 4).mean(1) >= 0.5
        w = float(np.mean(weights)) if weights else 1.0
        meta["w"] = w
        return np.clip(mix, -1, 1).astype(np.float32), frames.astype(np.float32), np.float32(w), meta
