"""Trial 6 student: PretrainedSED frame_mn10 / frame_mn06 (MobileNetV3 frame model, AS-strong pretrained, no sequence model) as a causal streaming doorbell detector.
Binary frame logit = logsumexp(Doorbell, Ding-dong strong logits) (25 frames / s); second-bin logit = max over its 25 frames. Streaming: every 1 s hop run the last W seconds
(W = 4..10), take the last bin (no look-ahead).  Mel front end runs in fp32, the conv net in fp16 autocast / half.
"""
import numpy as np
import torch
import torch.nn.functional as F
from .models_sed import load


class MelFast(torch.nn.Module):
    """ONNX/CUDA-graph friendly eval-mode replacement of PretrainedSED AugmentMelSTFT (frame_mn: sr 16k, n_fft 512, win 400, hop 160, 128 mels, preamp, center reflect pad, fast_norm):
    pre-emphasis conv -> STFT as one conv1d with the (windowed) DFT basis -> power -> kaldi mel bank (precomputed) -> log(clip 1e-7) -> (x+4.5)/5.  Output [B,1,128,T]."""
    def __init__(self, ref):
        super().__init__()
        import torchaudio
        n_fft, wl, hop = ref.n_fft[0], ref.win_length[0], ref.hopsize
        win = torch.zeros(n_fft); o = (n_fft - wl) // 2; win[o:o + wl] = torch.hann_window(wl, periodic=False)   # torch.stft centres a shorter window in n_fft
        k = torch.arange(n_fft // 2 + 1)[:, None] * torch.arange(n_fft)[None] * (2 * np.pi / n_fft)
        self.register_buffer("basis", torch.cat([torch.cos(k) * win, -torch.sin(k) * win])[:, None, :].float())   # [2*257,1,512]
        mb, _ = torchaudio.compliance.kaldi.get_mel_banks(ref.n_mels, n_fft, ref.sr, ref.fmin, ref.fmax, vtln_low=100.0, vtln_high=-500.0, vtln_warp_factor=1.0)
        self.register_buffer("mel", torch.nn.functional.pad(mb, (0, 1)).float()); self.register_buffer("pre", torch.as_tensor([[[-0.97, 1.0]]]).float())
        self.n_fft, self.hop, self.nb = n_fft, hop, n_fft // 2 + 1

    def forward(self, x):
        x = torch.nn.functional.conv1d(x.unsqueeze(1), self.pre)
        x = torch.nn.functional.pad(x, (self.n_fft // 2, self.n_fft // 2), mode="reflect")
        c = torch.nn.functional.conv1d(x, self.basis, stride=self.hop)                 # [B,514,T]
        p = c[:, :self.nb] ** 2 + c[:, self.nb:] ** 2
        m = torch.log(torch.clamp(torch.matmul(self.mel, p), min=1e-7))
        return ((m + 4.5) / 5.0).unsqueeze(1)


class Student(torch.nn.Module):
    def __init__(self, key="frame_mn10", ckpt=None, device="cpu"):
        super().__init__()
        self.key = key; self.m, labels = load(key, 1)
        self.tidx = [labels.index("Doorbell"), labels.index("Ding-dong")]
        if ckpt:
            sd = torch.load(ckpt, map_location="cpu", weights_only=True); self.cfg = sd.get("cfg", {})
            self.m.load_state_dict(sd["state"])
        self.mel = MelFast(self.m.model.mel); self.to(device)

    def frame_logits(self, x, amp=True):
        """x [B,L] float32 -> all 447 strong frame logits [B,25*L/16000,447]"""
        m = self.m
        with torch.autocast("cuda", enabled=False): mel = self.mel(x.float())     # fp32 front end
        with torch.autocast("cuda", dtype=torch.float16, enabled=amp and x.is_cuda):
            h = m.model(mel); return m.strong_head(h)

    def frame_z(self, x, amp=True):
        """binary logit per 40 ms frame [B,F] (float32)"""
        return torch.logsumexp(self.frame_logits(x, amp)[..., self.tidx].float(), -1)

    @staticmethod
    def bins(z):  # [B,F] -> [B,F/25] max over the 25 frames of each second
        return z.reshape(z.shape[0], -1, 25).max(2).values

    @torch.inference_mode()
    def stream(self, x, W=10, bs=256, hop_pad="reflect"):
        """x np/torch [N] float32 16 kHz -> binary logit per second [N//16000], window of W s ending at (i+1) s (reflect left pad), last bin only"""
        dev = next(self.parameters()).device
        x = torch.as_tensor(np.asarray(x, np.float32), device=dev); n = len(x) // 16000; x = x[: n * 16000]; pad = (W - 1) * 16000
        xp = torch.cat([x[1:pad + 1].flip(0), x]) if n * 16000 > pad else torch.cat([torch.zeros(pad, device=dev), x])
        W_ = xp.unfold(0, W * 16000, 16000)
        return torch.cat([self.bins(self.frame_z(W_[i:i + bs]))[:, -1] for i in range(0, n, bs)]).float().cpu().numpy()

    @torch.inference_mode()
    def clip10(self, X, bs=64):
        """whole 10 s clips X [N,160000] -> per-second binary logits [N,10] (one non-causal pass, like the fPaSST clip10 extraction)"""
        dev = next(self.parameters()).device
        return torch.cat([self.bins(self.frame_z(torch.as_tensor(X[i:i + bs], dtype=torch.float32, device=dev))) for i in range(0, len(X), bs)]).float().cpu().numpy()
