"""PretrainedSED (fschmid56, MIT) AudioSet-Strong frame-level SED checkpoints as zero-shot detectors (Trial 3 screening).

Third-party code+checkpoints: data/pretrained/PretrainedSED (git clone, resources/*.pt; gitignored). 447 AudioSet-strong classes
(`audioset_classes.as_strong_train_classes`); Doorbell / Ding-dong looked up by name. Frame output: 250 frames per 10 s input (40 ms).
`frames(batch[B,L])` -> (emb[B,F,D] float32 = sequence feature feeding the linear strong head, logit[B,F,447]); F = 25*seconds.
Shorter than 10 s inputs only work for models without a fixed positional embedding (checked per model in scripts/sed_screen.py).
"""
import os, sys
import numpy as np
from .models_pretrained import PRE

PSED = PRE / "PretrainedSED"
NAMES = {"beats": "BEATs", "atstf": "ATST-F", "m2d": "M2D", "fpasst": "fpasst", "asit": "ASIT", "frame_mn10": "frame_mn10", "frame_mn06": "frame_mn06"}


def load(key, threads=1):
    import torch
    torch.set_num_threads(threads)
    if str(PSED) not in sys.path: sys.path.insert(0, str(PSED))
    cwd = os.getcwd(); os.chdir(PSED)  # config.RESOURCES_FOLDER is relative
    try:
        from data_util import audioset_classes
        from models.prediction_wrapper import PredictionsWrapper
        n = NAMES[key]
        if n == "BEATs":
            from models.beats.BEATs_wrapper import BEATsWrapper
            m = PredictionsWrapper(BEATsWrapper(), checkpoint="BEATs_strong_1")
        elif n == "ATST-F":
            from models.atstframe.ATSTF_wrapper import ATSTWrapper
            m = PredictionsWrapper(ATSTWrapper(), checkpoint="ATST-F_strong_1")
        elif n == "fpasst":
            from models.frame_passt.fpasst_wrapper import FPaSSTWrapper
            m = PredictionsWrapper(FPaSSTWrapper(), checkpoint="fpasst_strong_1")
        elif n == "M2D":
            from models.m2d.M2D_wrapper import M2DWrapper
            b = M2DWrapper(); m = PredictionsWrapper(b, checkpoint="M2D_strong_1", embed_dim=b.m2d.cfg.feature_d)
        elif n == "ASIT":
            from models.asit.ASIT_wrapper import ASiTWrapper
            m = PredictionsWrapper(ASiTWrapper(), checkpoint="ASIT_strong_1")
        else:
            from models.frame_mn.Frame_MN_wrapper import FrameMNWrapper
            from models.frame_mn.utils import NAME_TO_WIDTH
            b = FrameMNWrapper(NAME_TO_WIDTH(n)); ed = b.state_dict()['frame_mn.features.16.1.bias'].shape[0]
            m = PredictionsWrapper(b, checkpoint=f"{n}_strong_1", embed_dim=ed)
    finally:
        os.chdir(cwd)
    m.eval()
    return m, list(audioset_classes.as_strong_train_classes)


class SED:
    """Wraps a PredictionsWrapper; returns per-40ms-frame embeddings (input of strong_head) and logits."""
    def __init__(self, key, threads=1, seq_per_s=25, device="cpu", ckpt=None):
        self.key = key; self.m, self.labels = load(key, threads); self.device = device
        self.bin_lse = False  # fine-tuned (Trial 3b) checkpoints use the soft-OR (logsumexp) of the Doorbell/Ding-dong logits as their binary score
        if ckpt:
            from .sed_ft import load_ft
            load_ft(self, ckpt); self.bin_lse = True
        self.m.to(device)
        self.tidx = [self.labels.index("Doorbell"), self.labels.index("Ding-dong")]
        self.seq_per_s = seq_per_s

    def frames(self, b):
        import torch
        m = self.m
        with torch.inference_mode():
            x = torch.from_numpy(np.ascontiguousarray(b, dtype=np.float32)).to(self.device)
            mel = m.mel_forward(x)
            h = m.model(mel)
            m.seq_len = int(round(x.shape[1] / 16000 * self.seq_per_s))
            if h.size(-2) > m.seq_len: h = torch.nn.functional.adaptive_avg_pool1d(h.transpose(1, 2), m.seq_len).transpose(1, 2)
            elif h.size(-2) < m.seq_len: h = torch.nn.functional.interpolate(h.transpose(1, 2), size=m.seq_len, mode="linear").transpose(1, 2)
            h = m.seq_model(h)
            lg = m.strong_head(h)
            return h.float().cpu().numpy(), lg.float().cpu().numpy()
