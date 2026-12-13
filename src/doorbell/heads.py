"""Heads on cached PANNs CNN14 features: numpy inference + loading of cached benchmark / training features.

Feature spaces: 'emb' = 2048-d embedding; 'emb+logit' = [embedding | 527 AudioSet logits].
Head file (.npz): feats, mu, sd, n_layers, W0,b0,..., (ReLU between layers, sigmoid output). 'orig' = original CNN14 doorbell
classifier (max over Doorbell / Ding-dong sigmoid outputs) computed from the cached logits (no training).
"""
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/cache/panns"  # default backbone cache; other backbones: data/cache/<name> (beats, ast)
from .benchver import CACHE_ROOT
SETS = ["val_clips", "test_clips", "val_stream", "val_long_stream", "test_stream"]
FRAMES_PER_CLIP = 20


def load_feats(name, mmap=True, backbone="panns"):
    mode = "r" if mmap else None
    c = CACHE_ROOT / backbone
    return np.load(c / f"{name}_emb.npy", mmap_mode=mode), np.load(c / f"{name}_logit.npy", mmap_mode=mode)


def cache_hop(name, backbone="panns"):
    import json
    p = CACHE_ROOT / backbone / f"{name}_meta.json"
    return json.load(open(p))["hop"] if p.exists() else 0.5


def doorbell_idx():
    from .models_pretrained import _labels, PRE, TARGETS
    lab = _labels(PRE / "panns_class_labels_indices.csv")
    return [lab.index(t) for t in TARGETS]


def build_x(emb, logit, feats):
    e = np.asarray(emb, np.float32)
    return e if feats == "emb" else np.concatenate([e, np.asarray(logit, np.float32)], -1)


def sigmoid(z): return 1 / (1 + np.exp(-z))


class Head:
    def __init__(self, d):
        self.d = d
        self.kind = str(d["kind"]) if "kind" in d else "net"
        if self.kind == "orig":
            return
        self.feats = str(d["feats"]); self.mu = d["mu"].astype(np.float32); self.sd = d["sd"].astype(np.float32)
        self.layers = [(d[f"W{i}"].astype(np.float32), d[f"b{i}"].astype(np.float32)) for i in range(int(d["n_layers"]))]
        self.res = (float(d["res_scale"]), d["res_cols"]) if "res_scale" in d else None  # residual on zero-shot doorbell logit (raw feature cols)

    @classmethod
    def load(cls, path):
        if path == "orig":
            return cls(dict(kind="orig"))
        return cls(dict(np.load(path, allow_pickle=False)))

    def logits(self, X):
        h = (X - self.mu) / self.sd
        for i, (W, b) in enumerate(self.layers):
            h = h @ W + b
            if i < len(self.layers) - 1:
                h = np.maximum(h, 0)
        z = h[..., 0]
        if self.res is not None:
            z = z + self.res[0] * X[..., self.res[1]].max(-1)
        return z

    def score(self, emb, logit, bs=65536):
        """emb [...,2048], logit [...,527] -> probability [...]"""
        shape = emb.shape[:-1]
        e2, l2 = emb.reshape(-1, emb.shape[-1]), logit.reshape(-1, logit.shape[-1])
        out = np.empty(len(e2), np.float32)
        for s in range(0, len(e2), bs):
            if self.kind == "orig":
                z = np.asarray(l2[s:s + bs], np.float32)[:, doorbell_idx()]
                out[s:s + bs] = sigmoid(z).max(1)
            else:
                out[s:s + bs] = sigmoid(self.logits(build_x(e2[s:s + bs], l2[s:s + bs], self.feats)))
        return out.reshape(shape)

    def score_set(self, name, backbone="panns"):
        e, l = load_feats(name, backbone=backbone)
        return self.score(e, l)  # clips: [N,20]; streams: [T]


def save_head(path, feats, mu, sd, layers):
    d = dict(feats=feats, mu=mu, sd=sd, n_layers=len(layers))
    for i, (W, b) in enumerate(layers):
        d[f"W{i}"], d[f"b{i}"] = W, b
    np.savez(path, **d)
