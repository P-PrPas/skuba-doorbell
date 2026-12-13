"""Clip-benchmark item rendering + stratified sampling helpers."""
import numpy as np
from . import mixing as M
from .bgpool import BG_KINDS, BG_P

CLIP_S = 10.0


def render_clip(src, cond, pool, rng):
    """src: float waveform (<=10 s) of a doorbell/negative event, or None for background-only.
    Returns (mix float64, info dict). All random draws come from rng."""
    info = dict(condition=cond, snr_db=np.nan, bg_type="", bg_source="", rir_source="", onset_s=np.nan, offset_s=np.nan)
    if src is None:
        kind = "roomtone" if rng.random() < 0.1 else str(rng.choice(BG_KINDS, p=BG_P))
        bg, bsrc = pool.sample(kind, CLIP_S, rng)
        mix = bg
        info.update(bg_type=kind, bg_source=bsrc)
    else:
        snr_t = rng.uniform(*M.SPEAKER_SNR) if cond == "speaker" else M.COND_SNR[cond]  # (v2) speaker draws its SNR; v1 rng stream unchanged
        src = np.asarray(src, np.float64)
        if cond == "speaker":
            src, _ = M.loudspeaker(src, rng)
        sig, _ = M.place(src, CLIP_S, rng)
        if cond in ("reverb", "speaker"):
            h, rp = pool.random_rir(rng, "real")
            sig = M.apply_rir(sig, h)
            info["rir_source"] = rp
        on, off = M.active_region(sig)
        kind = "roomtone" if cond == "clean" else str(rng.choice(BG_KINDS, p=BG_P))
        for _ in range(8):  # redraw background if it is (near-)silent inside the event region (SNR would not be honoured)
            bg, bsrc = pool.sample(kind, CLIP_S, rng)
            g = M.scale_bg_for_snr(sig, bg, on, off, snr_t)
            if abs(M.measured_snr(sig, bg * g, on, off) - snr_t) < 0.5:
                break
        bg = bg * g
        mix = sig + bg
        info.update(bg_type=kind, bg_source=bsrc, onset_s=on, offset_s=off, snr_db=M.measured_snr(sig, bg, on, off))
    if cond == "cheapmic" or (src is None and rng.random() < 0.2):
        mix, _ = M.cheap_mic(mix, rng)
        if src is None:
            info["condition"] = "cheapmic"
    info["pre_norm_dbfs"] = M.rms_dbfs(mix)
    target = rng.uniform(-35, -15)
    mix = M.set_loudness(mix, target)
    info["target_dbfs"] = target
    return mix, info


def waterfill(counts, total, rng):
    """Allocate `total` over classes as evenly as possible without exceeding class sizes."""
    left = dict(counts)
    alloc = {}
    rem = total
    for k in sorted(left, key=lambda k: left[k]):
        n_rem = len(left) - len(alloc)
        a = min(left[k], rem // n_rem if n_rem else 0)
        alloc[k] = a
        rem -= a
    # distribute leftover
    for k in sorted(left, key=lambda k: -left[k]):
        if rem <= 0: break
        add = min(left[k] - alloc[k], rem)
        alloc[k] += add; rem -= add
    return alloc
