"""Trial 6 teacher: the logit-mean ensemble (BEATs w2 + MLP head(s), fPaSST FT checkpoint(s), CNN14 zero-shot) as ONE callable on GPU.

Score convention (identical to the evaluated score files results/scores_v2/*, hop 1 s): score i = model output for the window ENDING at (i+1) s.
  beats head : 2 s window (reflect left pad), BEATs-AS2M mean-token embedding -> MLP head -> sigmoid
  fpasst     : causal 10 s window (reflect left pad), frame logit = logsumexp(Doorbell, Ding-dong), score = sigmoid(max over the 25 frames of the last second)
  cnn14      : 2 s window, max(sigmoid(Doorbell), sigmoid(Ding-dong))
  ensemble   : weighted mean of clip(logit(p), 1e-6) , returned as logit (z) -- sigmoid(z) is the ensemble score used by the leaderboard.
Two entry points:
  stream(x)      exact causal stream scores (what eval.py sees), one value per second of x.
  windows10(X)   X [B,160000] -> [B,10] per-second scores of a 10 s window.  BEATs/CNN14 are identical to the stream value (2 s context, reflect pad for
                 second 0); fPaSST uses one pass over the whole window (bins see the whole 10 s: cheaper labelling of training windows, mild non-causality).
Spec: list of (kind, weight, arg): ("head", w, npz) | ("fpasst", w, ckpt) | ("cnn14", w, None).
"""
import sys
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[2]
SPECS = {
    "t4": [("head", 0.6, "data/heads/t4_head_D_r3.npz"), ("fpasst", 0.2, "data/sed_ft/ft_fpasst_n4_mine_r1/last.pt"), ("cnn14", 0.2, None)],
    "t5": [("head", 0.6, "data/heads/t4_head_E_r1.npz"), ("fpasst", 0.3, "data/sed_ft/ft_fpasst_n4_cur/last.pt"), ("cnn14", 0.1, None)],
}
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
_clip_logit = lambda z: torch.logit(torch.sigmoid(z).clamp(1e-6, 1 - 1e-6))


class Teacher:
    def __init__(self, spec="t5", device="cuda:0", fp16_fpasst=False):
        self.dev = torch.device(device); self.spec = SPECS[spec] if isinstance(spec, str) else spec; self.half = fp16_fpasst
        self.heads, self.fp, self.cnn = [], [], None
        need_beats = False
        for kind, w, arg in self.spec:
            if kind == "head":
                z = np.load(ROOT / arg); t = lambda a: torch.from_numpy(np.asarray(a, np.float32)).to(self.dev)
                self.heads.append((w, t(z["mu"]), t(z["sd"]), t(z["W0"]), t(z["b0"]), t(z["W1"]), t(z["b1"]))); need_beats = True
            elif kind == "fpasst":
                from .models_sed import SED
                self.fp.append((w, SED("fpasst", 1, device=str(self.dev), ckpt=str(ROOT / arg) if arg else None)))
            elif kind == "cnn14":
                self.cnn_w = w; self._load_cnn()
        if need_beats: self._load_beats()

    # ------------------------------------------------------------ members
    def _load_beats(self):
        from .models_strong import BEATsTagger
        t = BEATsTagger(win_s=2.0, hop_s=1.0, threads=1); t._ensure(); self.beats = t.m.to(self.dev).eval()

    def _load_cnn(self):
        from .panns_embed import PANNsEmbedder
        t = PANNsEmbedder(threads=1); t._ensure_loaded(); self.cnn = t.m.to(self.dev).eval(); self.cnn_idx = [t.labels.index("Doorbell"), t.labels.index("Ding-dong")]

    @torch.inference_mode()
    def _beats_emb(self, b):  # b [N,32000] float32 on device
        m = self.beats
        f = m.patch_embedding(m.preprocess(b).unsqueeze(1)); f = f.reshape(f.shape[0], f.shape[1], -1).transpose(1, 2)
        f = m.layer_norm(f)
        if m.post_extract_proj is not None: f = m.post_extract_proj(f)
        h, _ = m.encoder(f, padding_mask=None)
        return h.mean(1)

    @torch.inference_mode()
    def _cnn_p(self, b):
        m = self.cnn
        x = m.logmel_extractor(m.spectrogram_extractor(b)); x = m.bn0(x.transpose(1, 3)).transpose(1, 3)
        for blk in (m.conv_block1, m.conv_block2, m.conv_block3, m.conv_block4, m.conv_block5): x = blk(x)
        x = m.conv_block6(x, pool=(1, 1)).mean(3); x = x.max(2)[0] + x.mean(2)
        return torch.sigmoid(m.fc_audioset(F.relu(m.fc1(x))))[:, self.cnn_idx].max(1).values

    @torch.inference_mode()
    def _fp_bins(self, sed, x, last_only):
        """x [B,L] device float32 (L = 10 s) -> binary logit per second bin [B,10] (max over the 25 frames of lse(Doorbell, Ding-dong)); last_only -> [B]"""
        m = sed.m
        with torch.autocast("cuda", dtype=torch.float16, enabled=self.half):
            mel = m.mel_forward(x); h = m.model(mel); m.seq_len = int(round(x.shape[1] / 16000 * 25))
            if h.size(-2) > m.seq_len: h = F.adaptive_avg_pool1d(h.transpose(1, 2), m.seq_len).transpose(1, 2)
            elif h.size(-2) < m.seq_len: h = F.interpolate(h.transpose(1, 2), size=m.seq_len, mode="linear").transpose(1, 2)
            l = m.strong_head(m.seq_model(h))
        z = torch.logsumexp(l[..., sed.tidx].float(), -1)                       # [B,F]
        z = z.reshape(z.shape[0], -1, 25).max(2).values                          # [B,nbins]
        return z[:, -1] if last_only else z

    # ------------------------------------------------------------ 10 s windows -> 10 per-second logits
    @torch.inference_mode()
    def windows10(self, X, members=False):
        """X: np/torch [B,160000] float32. -> ensemble logit [B,10] (np float32); members=True -> also dict of per-member logits."""
        x = torch.as_tensor(X, dtype=torch.float32, device=self.dev); B = x.shape[0]
        xp = torch.cat([x[:, 1:16001].flip(1), x], 1)                            # reflect 1 s left pad (stream convention) -> [B,176000]
        wins = xp.unfold(1, 32000, 16000).reshape(B * 10, 32000)                 # bin j = [j-1, j+1) s
        out, parts = 0.0, {}
        wsum = sum(w for _, w, _ in self.spec)
        if self.heads:
            e = torch.cat([self._beats_emb(wins[i:i + 160]) for i in range(0, len(wins), 160)])
            for k, (w, mu, sd, W0, b0, W1, b1) in enumerate(self.heads):
                z = (torch.relu(((e - mu) / sd) @ W0 + b0) @ W1 + b1)[:, 0].reshape(B, 10); z = _clip_logit(z)
                out = out + w * z; parts[f"head{k}"] = z
        for k, (w, sed) in enumerate(self.fp):
            z = torch.cat([self._fp_bins(sed, x[i:i + 32], False) for i in range(0, B, 32)]); z = _clip_logit(z)
            out = out + w * z; parts[f"fpasst{k}"] = z
        if self.cnn is not None:
            p = torch.cat([self._cnn_p(wins[i:i + 160]) for i in range(0, len(wins), 160)]).reshape(B, 10)
            z = torch.logit(p.clamp(1e-6, 1 - 1e-6)); out = out + self.cnn_w * z; parts["cnn14"] = z
        out = (out / wsum).cpu().numpy()
        return (out, {k: v.cpu().numpy() for k, v in parts.items()}) if members else out

    # ------------------------------------------------------------ exact causal stream scores
    @torch.inference_mode()
    def stream(self, x, bs_fp=32, members=False):
        """x float32 [N] (16 kHz) -> ensemble logit per second [N//16000] (window ending at (i+1) s, reflect left pad; process 600 s chunks like the eval extraction)."""
        x = np.asarray(x, np.float32); n = len(x) // 16000; x = x[: n * 16000]
        xt = torch.from_numpy(x).to(self.dev)
        def padded(win):  # [n, win] windows ending at 1 s hops, reflect left pad
            pad = win - 16000
            xp = torch.cat([xt[1:pad + 1].flip(0), xt]) if n * 16000 > pad else torch.cat([torch.zeros(pad, device=self.dev), xt])
            return xp.unfold(0, win, 16000)
        out, parts, wsum = 0.0, {}, sum(w for _, w, _ in self.spec)
        if self.heads:
            W = padded(32000); e = torch.cat([self._beats_emb(W[i:i + 128]) for i in range(0, n, 128)])
            for k, (w, mu, sd, W0, b0, W1, b1) in enumerate(self.heads):
                z = _clip_logit((torch.relu(((e - mu) / sd) @ W0 + b0) @ W1 + b1)[:, 0]); out = out + w * z; parts[f"head{k}"] = z
        for k, (w, sed) in enumerate(self.fp):
            W = padded(160000); z = torch.cat([self._fp_bins(sed, W[i:i + bs_fp], True) for i in range(0, n, bs_fp)]); z = _clip_logit(z)
            out = out + w * z; parts[f"fpasst{k}"] = z
        if self.cnn is not None:
            W = padded(32000); p = torch.cat([self._cnn_p(W[i:i + 128]) for i in range(0, n, 128)])
            z = torch.logit(p.clamp(1e-6, 1 - 1e-6)); out = out + self.cnn_w * z; parts["cnn14"] = z
        out = (out / wsum).cpu().numpy()
        return (out, {k: v.cpu().numpy() for k, v in parts.items()}) if members else out
