#!/usr/bin/env python
"""Check: original CNN14 classifier applied to cached (fp16) embeddings reproduces the baseline scores in results/scores/panns_cnn14."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell.heads import Head, CACHE
h = Head.load("orig")
for n in ("val_clips", "test_clips", "val_stream", "test_stream"):
    if not (CACHE / f"{n}_emb.npy").exists():
        print(n, "not cached yet"); continue
    new = h.score_set(n); old = np.load(ROOT / "results/scores/panns_cnn14" / f"{n}.npy")
    # also from the fp16 embedding through the original fc_audioset layer (embedding-only path)
    import torch
    from doorbell.models_pretrained import PRE
    sd = torch.load(PRE / "Cnn14_16k_mAP=0.438.pth", map_location="cpu", weights_only=False)["model"]
    W, b = sd["fc_audioset.weight"].numpy(), sd["fc_audioset.bias"].numpy()
    from doorbell.heads import load_feats, doorbell_idx, sigmoid
    e, _ = load_feats(n)
    z = np.asarray(e, np.float32) @ W[doorbell_idx()].T + b[doorbell_idx()]
    via_emb = sigmoid(z).max(-1)
    print(f"{n}: shape {new.shape} vs {old.shape}; logits-path max|diff| {np.abs(new-old).max():.2e} (mean {np.abs(new-old).mean():.2e}); "
          f"embedding-path (fc_audioset on fp16 emb) max|diff| {np.abs(via_emb-old).max():.2e}")
