#!/usr/bin/env python
"""GPU causal stream embedding extraction (Trial 4). Same framing as extract_strong_embeddings.py / extract_panns_embeddings.py
(frame i = window ending at (i+1)*hop, reflect-padded left context per 600 s chunk), but windows are batched on a GPU.
  beats : win 2 s / hop 1 s -> emb [T,768] f16, logit [T,527] f16      (data/cache/v2/beats_w2 convention)
  cnn14 : win 2 s / hop 0.5 s -> emb [T,2048] f16, logit [T,527] f16   (data/cache/v2/panns convention)
usage: (source scripts/gpu_env.sh) gpu_extract.py --model beats --dir data/bench_v2/val_long2/stream --out data/cache/v2/beats_w2 --name val_long2_stream --device cuda:1
       [--check REF_EMB.npy --nchunks 1]   compares the first chunks against an existing cache (fp16)."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
import torch


def build(model, dev):
    if model == "beats":
        from doorbell.models_strong import BEATsTagger
        t = BEATsTagger(win_s=2.0, hop_s=1.0, threads=1); t._ensure(); m = t.m.to(dev).eval(); perm = t.perm

        @torch.inference_mode()
        def feats(b):
            x = torch.from_numpy(b).to(dev)
            fb = m.preprocess(x).unsqueeze(1)
            f = m.patch_embedding(fb); f = f.reshape(f.shape[0], f.shape[1], -1).transpose(1, 2)
            f = m.layer_norm(f)
            if m.post_extract_proj is not None: f = m.post_extract_proj(f)
            h, _ = m.encoder(f, padding_mask=None)
            e = h.mean(1); lg = m.predictor(e)
            return e.float().cpu().numpy(), lg.float().cpu().numpy()[:, perm]
        return feats, 2.0, 1.0, 96
    from doorbell.panns_embed import PANNsEmbedder
    import torch.nn.functional as F
    t = PANNsEmbedder(threads=1); t._ensure_loaded(); m = t.m.to(dev).eval()

    @torch.inference_mode()
    def feats(b):
        x = torch.from_numpy(b).to(dev)
        x = m.logmel_extractor(m.spectrogram_extractor(x))
        x = m.bn0(x.transpose(1, 3)).transpose(1, 3)
        for blk in (m.conv_block1, m.conv_block2, m.conv_block3, m.conv_block4, m.conv_block5):
            x = blk(x)
        x = m.conv_block6(x, pool=(1, 1)); x = x.mean(3); x = x.max(2)[0] + x.mean(2)
        e = F.relu(m.fc1(x)); lg = m.fc_audioset(e)
        return e.float().cpu().numpy(), lg.float().cpu().numpy()
    return feats, 2.0, 0.5, 256


def embed_wave(feats, x, win_s, hop_s, bs):
    sr = 16000; hop, win = int(round(hop_s * sr)), int(round(win_s * sr)); n = len(x) // hop
    w = np.asarray(x, np.float32)[: n * hop]
    xp = np.pad(w, (win - hop, 0), mode="reflect") if len(w) > win - hop else np.concatenate([np.zeros(win - hop, np.float32), w])
    E, L = [], []
    for s in range(0, n, bs):
        b = np.stack([xp[i * hop: i * hop + win] for i in range(s, min(n, s + bs))])
        e, l = feats(b); E.append(e); L.append(l)
    return np.concatenate(E), np.concatenate(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=["beats", "cnn14"]); ap.add_argument("--dir", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--name", required=True); ap.add_argument("--device", default="cuda:1"); ap.add_argument("--nchunks", type=int, default=0); ap.add_argument("--check", default=None)
    a = ap.parse_args()
    from concurrent.futures import ThreadPoolExecutor
    dev = torch.device(a.device); feats, win_s, hop_s, bs = build(a.model, dev)
    files = sorted(Path(a.dir).glob("chunk_*.flac"))
    if a.nchunks: files = files[: a.nchunks]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time(); E, L = [], []
    rd = lambda f: sf.read(str(f), dtype="float32")[0]
    def prefetch(fs, n=3):  # bounded read-ahead (ex.map would load the whole stream into RAM)
        futs = [ex.submit(rd, f) for f in fs[:n]]
        for j in range(len(fs)):
            x = futs[j].result(); futs[j] = None
            if j + n < len(fs): futs.append(ex.submit(rd, fs[j + n]))
            yield x
    with ThreadPoolExecutor(2) as ex:
        for i, x in enumerate(prefetch(files)):
            e, l = embed_wave(feats, x, win_s, hop_s, bs); E.append(e.astype(np.float16)); L.append(l.astype(np.float16))
            if i % 10 == 0: print(i, len(files), f"{time.time()-t0:.0f}s", flush=True)
    E, L = np.concatenate(E), np.concatenate(L)
    if a.check:
        ref = np.load(a.check, mmap_mode="r")[: len(E)].astype(np.float32)
        d = np.abs(ref - E.astype(np.float32)); print("CHECK max abs diff", d.max(), "mean", d.mean(), "ref mean abs", np.abs(ref).mean())
        sys.exit(0)
    np.save(out / f"{a.name}_emb.npy", E); np.save(out / f"{a.name}_logit.npy", L); np.save(out / f"{a.name}_idx.npy", np.arange(len(files)))
    json.dump(dict(win=win_s, hop=hop_s), open(out / f"{a.name}_meta.json", "w"))
    print("done", E.shape, f"{time.time()-t0:.0f}s")
