"""PANNs CNN14 (16 kHz) backbone feature extractor: 2048-d pre-classifier embedding (post fc1+ReLU) + 527 AudioSet logits.

Framing is identical to the zero-shot baseline (models_pretrained.PANNsCnn14, win 2 s / hop 0.5 s, frame i = window ending at
(i+1)*hop, reflect-padded left context), so heads trained on these features can be evaluated on the benchmark by matrix multiply.
`embed_windows(b[B,32000])` -> (emb[B,2048], logit[B,527]) float32; `embed_wave(wave)` -> same per hop frame.
"""
import sys
import numpy as np
from .models_pretrained import PANNsCnn14

N_EMB, N_CLS = 2048, 527


class PANNsEmbedder(PANNsCnn14):
    def _load(self):
        super()._load()

    def _ensure_loaded(self):
        if not self._ready:
            self._load()
            self._ready = True

    def predict(self, b):  # -> [B, 2048+527] (emb | logits)
        import torch, torch.nn.functional as F
        m = self.m
        with torch.inference_mode():
            x = torch.from_numpy(np.ascontiguousarray(b, dtype=np.float32))
            x = m.logmel_extractor(m.spectrogram_extractor(x))
            x = m.bn0(x.transpose(1, 3)).transpose(1, 3)
            for blk in (m.conv_block1, m.conv_block2, m.conv_block3, m.conv_block4, m.conv_block5):
                x = blk(x)
            x = m.conv_block6(x, pool=(1, 1))
            x = x.mean(3)
            x = x.max(2)[0] + x.mean(2)
            e = F.relu(m.fc1(x))
            lg = m.fc_audioset(e)
            return torch.cat([e, lg], 1).numpy()

    def embed_windows(self, b):
        self._ensure_loaded()
        out = []
        for s in range(0, len(b), self.batch):
            out.append(self.predict(b[s:s + self.batch]))
        o = np.concatenate(out)
        return o[:, :N_EMB], o[:, N_EMB:]

    def embed_wave(self, wave):
        self._ensure_loaded()
        f = self.probs(wave)  # [n, 2575] via Tagger.probs framing
        return f[:, :N_EMB], f[:, N_EMB:]


def panns_embedder(): return PANNsEmbedder()
