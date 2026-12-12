"""Zero-shot pretrained AudioSet taggers as benchmark models (Phase 3).

Model API (see models_ref.py): sr=16000, hop_s, scores(wave)->float[len(wave)//hop]; frame i covers a window ENDING at (i+1)*hop_s.
Primary score = max(P[Doorbell], P[Ding-dong]) (AudioSet sigmoid outputs). `raw(wave)` returns [n_frames, 2] = (doorbell, dingdong)
so that doorbell-only / max variants can be derived from one pass (scripts/run_pretrained.py).

Third-party assets live in data/pretrained/ (see scripts/setup_pretrained.sh): yamnet/ (tf-models code + yamnet.h5),
Cnn14_16k_mAP=0.438.pth, EfficientAT/ (github clone; weights auto-downloaded into the torch hub cache).
Class indices are always looked up by name in each model's own label file.
"""
import csv
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PRE = ROOT / "data/pretrained"
TARGETS = ("Doorbell", "Ding-dong")


def _labels(csv_path, col="display_name"):
    with open(csv_path) as f:
        return [r[col] for r in csv.DictReader(f)]


def _target_idx(labels):
    return [labels.index(t) for t in TARGETS]


# ---------------------------------------------------------------------------------------------- base
class Tagger:
    """Subclasses implement _load() and predict(batch[B,L]) -> probs[B,C]; labels in self.labels."""
    sr = 16000
    hop_s = 0.5
    win_s = 1.0
    batch = 32

    def __init__(self, threads=None):
        self.threads = threads
        self._ready = False

    def _ensure(self):
        if not self._ready:
            self._load()
            self.tidx = _target_idx(self.labels) if "Doorbell" in self.labels else [0, 1]
            self._ready = True

    # all-class probabilities per hop frame (sliding window ending at (i+1)*hop), shape [n, C]
    def probs(self, wave, classes=None):
        self._ensure()
        hop, win = int(round(self.hop_s * self.sr)), int(round(self.win_s * self.sr))
        n = len(wave) // hop
        if n == 0:
            return np.zeros((0, len(classes) if classes is not None else len(self.labels)), np.float32)
        w = np.asarray(wave, np.float32)[: n * hop]
        # left context for the first frames: reflect (causal; avoids the abrupt onset a zero pad creates for the taggers)
        x = np.pad(w, (win - hop, 0), mode="reflect") if len(w) > win - hop else np.concatenate([np.zeros(win - hop, np.float32), w])
        out = []
        for s in range(0, n, self.batch):
            idx = np.arange(s, min(n, s + self.batch))
            b = np.stack([x[i * hop: i * hop + win] for i in idx])
            p = self.predict(b)
            out.append(p if classes is None else p[:, classes])
        return np.concatenate(out).astype(np.float32)

    def raw(self, wave):
        self._ensure()
        return self.probs(wave, self.tidx)

    def scores(self, wave):
        return self.raw(wave).max(1)


# ---------------------------------------------------------------------------------------------- YAMNet
class YAMNet(Tagger):
    """Native YAMNet: 0.96 s patches, 0.48 s hop. Patch p covers samples [p*0.48, p*0.48+0.96+0.015) s, so its score is
    assigned to harness frame p+1 (frame j ends at (j+1)*0.48); frame 0 (no complete patch ends there) gets 0.
    hop_s=0.24 variant: two interleaved passes (second pass offset by 0.24 s)."""
    sr = 16000

    def __init__(self, hop_s=0.48, threads=None):
        super().__init__(threads)
        assert hop_s in (0.48, 0.24)
        self.hop_s = hop_s

    def _load(self):
        os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")
        os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
        d = str(PRE / "yamnet")
        if d not in sys.path:
            sys.path.insert(0, d)
        import tensorflow as tf
        if self.threads:
            tf.config.threading.set_intra_op_parallelism_threads(self.threads)
            tf.config.threading.set_inter_op_parallelism_threads(1)
        import params as yp, yamnet as ym
        self.m = ym.yamnet_frames_model(yp.Params())
        self.m.load_weights(d + "/yamnet.h5")
        self.labels = _labels(d + "/yamnet_class_map.csv")

    def _patches(self, wave):
        return self.m(np.asarray(wave, np.float32))[0].numpy()  # [P, 521]

    def probs(self, wave, classes=None):
        self._ensure()
        hop = int(round(self.hop_s * self.sr))
        n = len(wave) // hop
        C = len(self.labels) if classes is None else len(classes)
        out = np.zeros((n, C), np.float32)
        if n == 0:
            return out
        step = int(0.48 * self.sr)
        if self.hop_s == 0.48:
            p = self._patches(wave)
            p = p if classes is None else p[:, classes]
            m = min(len(p), n - 1)
            out[1:1 + m] = p[:m]
        else:  # 0.24: even frames j=2k+1 end at (k+1)*0.48 -> patch k ; odd-offset pass uses wave[0.24 s:] -> patch k ends at 0.24+(k+2)*0.48-... 
            p0 = self._patches(wave)
            p1 = self._patches(wave[step // 2:])
            if classes is not None:
                p0, p1 = p0[:, classes], p1[:, classes]
            # pass0 patch k ends at 0.48(k+1)+0.015 -> frame j=2(k+1)-1 = 2k+1 ; pass1 patch k ends at 0.24+0.48(k+1) -> frame 2k+2... (j+1)*0.24 = 0.24+0.48(k+1) -> j=2k+2
            for k in range(len(p0)):
                j = 2 * k + 1
                if j < n: out[j] = p0[k]
            for k in range(len(p1)):
                j = 2 * k + 2
                if j < n: out[j] = p1[k]
        return out


# ---------------------------------------------------------------------------------------------- PANNs CNN14 (16 kHz)
def _build_cnn14():
    import torch, torch.nn as nn, torch.nn.functional as F
    from torchlibrosa.stft import Spectrogram, LogmelFilterBank

    class ConvBlock(nn.Module):
        def __init__(self, i, o):
            super().__init__()
            self.conv1 = nn.Conv2d(i, o, 3, 1, 1, bias=False); self.conv2 = nn.Conv2d(o, o, 3, 1, 1, bias=False)
            self.bn1 = nn.BatchNorm2d(o); self.bn2 = nn.BatchNorm2d(o)

        def forward(self, x, pool=(2, 2)):
            x = F.relu_(self.bn1(self.conv1(x))); x = F.relu_(self.bn2(self.conv2(x)))
            return F.avg_pool2d(x, pool)

    class Cnn14(nn.Module):
        def __init__(self, sr=16000, win=512, hop=160, mels=64, fmin=50, fmax=8000, classes=527):
            super().__init__()
            self.spectrogram_extractor = Spectrogram(n_fft=win, hop_length=hop, win_length=win, window="hann", center=True,
                                                     pad_mode="reflect", freeze_parameters=True)
            self.logmel_extractor = LogmelFilterBank(sr=sr, n_fft=win, n_mels=mels, fmin=fmin, fmax=fmax, ref=1.0, amin=1e-10,
                                                     top_db=None, freeze_parameters=True)
            self.bn0 = nn.BatchNorm2d(mels)
            self.conv_block1 = ConvBlock(1, 64); self.conv_block2 = ConvBlock(64, 128); self.conv_block3 = ConvBlock(128, 256)
            self.conv_block4 = ConvBlock(256, 512); self.conv_block5 = ConvBlock(512, 1024); self.conv_block6 = ConvBlock(1024, 2048)
            self.fc1 = nn.Linear(2048, 2048); self.fc_audioset = nn.Linear(2048, classes)

        def forward(self, wav):
            x = self.logmel_extractor(self.spectrogram_extractor(wav))  # B,1,T,F
            x = self.bn0(x.transpose(1, 3)).transpose(1, 3)
            for blk in (self.conv_block1, self.conv_block2, self.conv_block3, self.conv_block4, self.conv_block5):
                x = blk(x)
            x = self.conv_block6(x, pool=(1, 1))
            x = x.mean(3)
            x = x.max(2)[0] + x.mean(2)
            x = F.relu_(self.fc1(x))
            return torch.sigmoid(self.fc_audioset(x))
    return Cnn14()


class PANNsCnn14(Tagger):
    sr = 16000

    def __init__(self, win_s=2.0, hop_s=0.5, threads=None, batch=16):
        super().__init__(threads)
        self.win_s, self.hop_s, self.batch = win_s, hop_s, batch

    def _load(self):
        import torch
        if self.threads:
            torch.set_num_threads(self.threads)
        self.m = _build_cnn14()
        sd = torch.load(PRE / "Cnn14_16k_mAP=0.438.pth", map_location="cpu", weights_only=False)["model"]
        print("PANNs load:", self.m.load_state_dict(sd, strict=False), file=sys.stderr)
        self.m.eval()
        self.labels = _labels(PRE / "panns_class_labels_indices.csv")

    def predict(self, b):
        import torch
        with torch.inference_mode():
            return self.m(torch.from_numpy(b)).numpy()


# ---------------------------------------------------------------------------------------------- EfficientAT
class EfficientAT(Tagger):
    """MobileNetV3 AudioSet taggers (mn10_as, dymn10_as, ...). Native 32 kHz, 128 mel, win 800, hop 320 -> resample 16k->32k."""
    sr = 16000

    def __init__(self, name="mn10_as", win_s=4.0, hop_s=0.5, threads=None, batch=32):
        super().__init__(threads)
        self.name, self.win_s, self.hop_s, self.batch = name, win_s, hop_s, batch

    def _load(self):
        import contextlib, io, torch
        if self.threads:
            torch.set_num_threads(self.threads)
        d = str(PRE / "EfficientAT")
        if d not in sys.path:
            sys.path.insert(0, d)
        cwd = os.getcwd()
        os.chdir(d)  # helpers.utils reads metadata/*.csv relative to cwd at import time
        try:
            from models.mn.model import get_model as get_mn
            from models.dymn.model import get_model as get_dymn
            from models.preprocess import AugmentMelSTFT
            from helpers.utils import NAME_TO_WIDTH
        finally:
            os.chdir(cwd)
        with contextlib.redirect_stdout(io.StringIO()):
            g = get_dymn if self.name.startswith("dymn") else get_mn
            self.m = g(width_mult=NAME_TO_WIDTH(self.name), pretrained_name=self.name)
            self.mel = AugmentMelSTFT(n_mels=128, sr=32000, win_length=800, hopsize=320)
        self.m.eval(); self.mel.eval()
        self.labels = _labels(d + "/metadata/class_labels_indices.csv")

    def predict(self, b):
        import torch, torchaudio.functional as AF
        with torch.inference_mode():
            x = AF.resample(torch.from_numpy(b), 16000, 32000)
            spec = self.mel(x).unsqueeze(1)
            logits = self.m(spec)[0]
            return torch.sigmoid(logits.float()).numpy()


# ---------------------------------------------------------------------------------------------- CLAP zero-shot
POS_PROMPTS = ["a doorbell ringing", "a ding-dong door chime", "a door bell chime", "an electronic doorbell melody"]
NEG_PROMPTS = ["a phone ringing", "a smartphone ringtone", "an alarm clock beeping", "a fire alarm", "a smoke detector beeping",
               "a microwave beeping", "a church bell", "wind chimes", "a bicycle bell", "a cowbell", "music playing", "a person singing",
               "a person speaking", "people talking in a crowd", "knocking on a door", "a door slamming", "footsteps", "a car horn",
               "a siren", "a dog barking", "a machine humming", "a fan running", "background noise", "silence", "typing on a keyboard",
               "a glass clinking", "a xylophone", "a toy beeping", "a timer beeping"]


class CLAP(Tagger):
    """LAION-CLAP (HF `laion/clap-htsat-unfused`, HTSAT-tiny). Zero-shot: score = sum of softmax mass on POS_PROMPTS over
    POS_PROMPTS+NEG_PROMPTS (logit scale from the model). The audio branch always sees 10 s at 48 kHz (shorter windows are repeat-padded
    by the feature extractor), so cost is independent of win_s. raw() returns [n,2] = (P_pos_mass, P_pos_mass) to fit the API."""
    sr = 16000

    def __init__(self, win_s=10.0, hop_s=1.0, threads=None, batch=8):
        super().__init__(threads)
        self.win_s, self.hop_s, self.batch = win_s, hop_s, batch

    def _load(self):
        import torch
        if self.threads:
            torch.set_num_threads(self.threads)
        from transformers import ClapModel, ClapProcessor
        self.m = ClapModel.from_pretrained("laion/clap-htsat-unfused").eval()
        self.proc = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
        self.labels = ["pos", "pos2"]
        prompts = POS_PROMPTS + NEG_PROMPTS
        with torch.inference_mode():
            t = self.proc.tokenizer(prompts, padding=True, return_tensors="pt")
            te = self.m.get_text_features(**t)
            te = te.pooler_output if hasattr(te, "pooler_output") else te
            self.te = torch.nn.functional.normalize(te, dim=-1)
        self.scale = float(self.m.logit_scale_a.exp())
        self.npos = len(POS_PROMPTS)

    def _target_idx_(self): return [0, 1]

    def probs(self, wave, classes=None):
        self._ensure()
        return super().probs(wave, classes)

    def predict(self, b):
        import torch, torchaudio.functional as AF
        with torch.inference_mode():
            w48 = AF.resample(torch.from_numpy(b), 16000, 48000).numpy()
            f = self.proc.feature_extractor(list(w48), sampling_rate=48000, return_tensors="pt")
            ae = self.m.get_audio_features(**f)
            ae = ae.pooler_output if hasattr(ae, "pooler_output") else ae
            ae = torch.nn.functional.normalize(ae, dim=-1)
            p = torch.softmax(self.scale * ae @ self.te.T, dim=-1)[:, : self.npos].sum(1, keepdim=True)
            return p.repeat(1, 2).numpy()


# ---------------------------------------------------------------------------------------------- factories
def yamnet(): return YAMNet()
def yamnet_h24(): return YAMNet(hop_s=0.24)
def panns_cnn14(): return PANNsCnn14()
def effat_mn10(): return EfficientAT("mn10_as")
def effat_dymn10(): return EfficientAT("dymn10_as")
def clap(): return CLAP()
