"""Fine-tuning helpers for PretrainedSED models (Trial 3b): differentiable forward, binary doorbell logit, trainable-block selection, ckpt IO."""
import torch
import numpy as np
from .models_sed import load, SED

BLOCKS = {  # key -> (blocks module path, final norm module paths)
    "fpasst": ("model.fpasst.blocks", ["model.fpasst.norm"]),
    "beats": ("model.beats.encoder.layers", ["model.beats.encoder.layer_norm"]),
    "m2d": ("model.m2d.backbone.blocks", ["model.m2d.backbone.norm"]),
    "atstf": (None, []), "asit": (None, []),
}
_get = lambda m, path: __import__("functools").reduce(getattr, path.split("."), m)


def fwd(m, x, seq_per_s=25):
    """x [B,L] float32 on device -> frame logits [B,F,447] (differentiable where params are trainable)."""
    with torch.no_grad():
        mel = m.mel_forward(x)
    h = m.model(mel)
    m.seq_len = int(round(x.shape[1] / 16000 * seq_per_s))
    if h.size(-2) > m.seq_len: h = torch.nn.functional.adaptive_avg_pool1d(h.transpose(1, 2), m.seq_len).transpose(1, 2)
    elif h.size(-2) < m.seq_len: h = torch.nn.functional.interpolate(h.transpose(1, 2), size=m.seq_len, mode="linear").transpose(1, 2)
    return m.strong_head(m.seq_model(h))


def bin_logit(lg, tidx):
    """soft-OR of the Doorbell and Ding-dong logits -> [B,F]"""
    return torch.logsumexp(lg[..., tidx].float(), -1)


def set_trainable(m, key, n_blocks):
    for p in m.parameters(): p.requires_grad_(False)
    bpath, norms = BLOCKS[key]
    blocks = _get(m, bpath); L = len(blocks)
    groups = {"backbone": [], "head": []}
    for b in list(blocks)[L - n_blocks:] if n_blocks > 0 else []:
        groups["backbone"] += list(b.parameters())
    if n_blocks > 0:
        for nm in norms: groups["backbone"] += list(_get(m, nm).parameters())
    groups["head"] += list(m.strong_head.parameters())
    for g in groups.values():
        for p in g: p.requires_grad_(True)
    return groups


def trainable_state(m):
    names = {n for n, p in m.named_parameters() if p.requires_grad}
    return {k: v.detach().cpu() for k, v in m.state_dict().items() if k in names}


def load_ft(sed, ckpt):
    """sed: models_sed.SED instance; ckpt: path of a trainable_state file -> loads in place."""
    sd = torch.load(ckpt, map_location="cpu", weights_only=True)
    st = sd["state"] if "state" in sd else sd
    missing = sed.m.load_state_dict(st, strict=False)
    assert not missing.unexpected_keys, missing.unexpected_keys
    return sd.get("cfg", {})
