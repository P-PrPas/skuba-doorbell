"""Stronger AudioSet taggers (Trial 2): BEATs (iter3+ AS2M, finetuned AS2M cpt2) and AST (MIT 10-10-0.4593).

Same Tagger API / causal framing as models_pretrained (frame i = window ending at (i+1)*hop, reflect-padded left context),
window/hop configurable (default 4 s / 1 s). Class order = AudioSet ontology order shared with PANNs (verified for AST).
`predict(b[B,L])` -> sigmoid probs [B,527]; `features(b)` -> (emb[B,768] float32, logit[B,527]) (emb = pre-classifier pooled feature).
Linear heads on `emb` reproduce the original classifier exactly (BEATs: mean-token -> Linear; AST: LayerNorm(pooled) -> Linear).
"""
import sys
import numpy as np
from .models_pretrained import Tagger, PRE, _labels

N_EMB = 768


class _StrongBase(Tagger):
    def _setup_labels(self):
        self.labels = _labels(PRE / "panns_class_labels_indices.csv")

    def predict(self, b):
        return 1 / (1 + np.exp(-self.features(b)[1]))

    def embed_wave(self, wave):
        """-> (emb[n,768], logit[n,527]) per hop frame; frame i = window ending at (i+1)*hop (reflect-padded causal left context)."""
        self._ensure()
        hop, win = int(round(self.hop_s * self.sr)), int(round(self.win_s * self.sr))
        n = len(wave) // hop
        w = np.asarray(wave, np.float32)[: n * hop]
        x = np.pad(w, (win - hop, 0), mode="reflect") if len(w) > win - hop else np.concatenate([np.zeros(win - hop, np.float32), w])
        E, L = [], []
        for s in range(0, n, self.batch):
            b = np.stack([x[i * hop: i * hop + win] for i in range(s, min(n, s + self.batch))])
            e, l = self.features(b); E.append(e); L.append(l)
        return np.concatenate(E), np.concatenate(L)


class BEATsTagger(_StrongBase):
    def __init__(self, win_s=4.0, hop_s=1.0, threads=None, batch=16):
        super().__init__(threads)
        self.win_s, self.hop_s, self.batch = win_s, hop_s, batch

    def _load(self):
        import torch
        if self.threads: torch.set_num_threads(self.threads)
        d = str(PRE / "BEATs")
        if d not in sys.path: sys.path.insert(0, d)
        from BEATs import BEATs, BEATsConfig
        ck = torch.load(PRE / "BEATs/BEATs_iter3_plus_AS2M_finetuned_on_AS2M_cpt2.pt", map_location="cpu", weights_only=False)
        self.m = BEATs(BEATsConfig(ck["cfg"])); self.m.load_state_dict(ck["model"]); self.m.eval()
        self._setup_labels()
        # BEATs outputs are ordered by AudioSet mid string, not by the PANNs/AST (ontology) order -> permute to that order
        mids = _labels(PRE / "panns_class_labels_indices.csv", col="mid")
        inv = {v: k for k, v in ck["label_dict"].items()}
        self.perm = np.array([inv[m] for m in mids])

    def features(self, b):
        import torch
        self._ensure()
        with torch.inference_mode():
            x = torch.from_numpy(np.ascontiguousarray(b, dtype=np.float32))
            m = self.m
            fb = m.preprocess(x).unsqueeze(1)
            f = m.patch_embedding(fb); f = f.reshape(f.shape[0], f.shape[1], -1).transpose(1, 2)
            f = m.layer_norm(f)
            if m.post_extract_proj is not None: f = m.post_extract_proj(f)
            h, _ = m.encoder(f, padding_mask=None)
            e = h.mean(1)
            lg = m.predictor(e)
            return e.numpy(), lg.numpy()[:, self.perm]


class ASTTagger(_StrongBase):
    def __init__(self, win_s=4.0, hop_s=1.0, threads=None, batch=16):
        super().__init__(threads)
        self.win_s, self.hop_s, self.batch = win_s, hop_s, batch

    def _load(self):
        import torch
        from huggingface_hub import hf_hub_download
        from transformers import ASTForAudioClassification
        if self.threads: torch.set_num_threads(self.threads)
        self.T = int(round(self.win_s * 100)) - 2  # kaldi fbank frames for the window (25 ms / 10 ms)
        m = ASTForAudioClassification.from_pretrained("MIT/ast-finetuned-audioset-10-10-0.4593")
        emb = m.audio_spectrogram_transformer.embeddings
        pe = emb.position_embeddings.data  # [1, 2+12*101, 768]; grid is (freq 12, time 101)
        tdim = (self.T - 16) // 10 + 1
        grid = pe[:, 2:].reshape(1, 12, 101, -1)[:, :, :tdim].reshape(1, 12 * tdim, -1)
        emb.position_embeddings = torch.nn.Parameter(torch.cat([pe[:, :2], grid], 1))
        self.m = m.eval()
        self._setup_labels()

    def features(self, b):
        import torch, torchaudio.compliance.kaldi as K
        self._ensure()
        with torch.inference_mode():
            x = torch.from_numpy(np.ascontiguousarray(b, dtype=np.float32))
            fb = []
            for w in x:
                f = K.fbank(w.unsqueeze(0) - w.mean(), htk_compat=True, sample_frequency=16000, use_energy=False, window_type="hanning",
                            num_mel_bins=128, dither=0.0, frame_shift=10)
                f = f[: self.T]
                if f.shape[0] < self.T: f = torch.nn.functional.pad(f, (0, 0, 0, self.T - f.shape[0]))
                fb.append(f)
            fb = (torch.stack(fb) - (-4.2677393)) / (4.5689974 * 2)
            base = self.m.audio_spectrogram_transformer
            h = base(fb)[0]
            pooled = (h[:, 0] + h[:, 1]) / 2
            lg = self.m.classifier(pooled)
            return pooled.numpy(), lg.numpy()


def beats(): return BEATsTagger()
def ast(): return ASTTagger()
