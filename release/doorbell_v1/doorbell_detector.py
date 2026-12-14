"""Streaming doorbell detector (SKUBA doorbell_v1): distilled frame_mn10 student, ONNX Runtime + numpy only.

Model: waveform [1, 4*16000] float32 in [-1, 1] -> logit of the LAST second of the window; score = sigmoid(logit).
Streaming = every 1 s hop score the last 4 s of audio, trailing-mean smoothing over k hops, threshold, cooldown (3 s).
This is exactly the post-processing of the benchmark harness (src/doorbell/eval.py: smooth / detect), but incremental.

Dependencies: numpy, onnxruntime (or onnxruntime-gpu). scipy (resample_poly) is needed only when the input sample rate is not 16 kHz;
soundfile is needed only for DoorbellDetector.score_file().

    det = DoorbellDetector("student_frame_mn10_W4.onnx", preset="balanced")
    for chunk in mic_chunks():                 # any length, any sample rate, mono (n,) or (n, ch)
        for d in det.push(chunk, sr):
            print(d.time, d.score)
"""
from __future__ import annotations

import json
from collections import deque
from math import gcd
from pathlib import Path
from typing import List, NamedTuple, Optional, Sequence

import numpy as np

MODEL_SR = 16000
WINDOW_S = 4
HOP_S = 1
COOLDOWN_S = 3.0
_HERE = Path(__file__).resolve().parent


class Detection(NamedTuple):
    time: float     # seconds since reset(): end of the hop window that fired (the doorbell sounded in the last ~1 s before this)
    score: float    # smoothed score (trailing mean of k raw hop scores) that crossed the threshold
    raw_score: float  # raw hop score (sigmoid of the model logit)


class Hop(NamedTuple):
    time: float
    raw_score: float
    smoothed: float


def smooth_trailing(s: np.ndarray, k: int) -> np.ndarray:
    """trailing mean over the last k scores (shorter at the start) -- identical to doorbell.eval.smooth"""
    s = np.asarray(s, np.float64)
    if k <= 1:
        return s
    c = np.concatenate([[0.0], np.cumsum(s)])
    i = np.arange(len(s))
    lo = np.maximum(i + 1 - k, 0)
    return (c[i + 1] - c[lo]) / (i + 1 - lo)


def detect_offline(smoothed: np.ndarray, thr: float, cooldown_s: float = COOLDOWN_S, hop_s: float = HOP_S) -> np.ndarray:
    """detection times (s) from an array of smoothed hop scores -- identical to doorbell.eval.detect (used by calibrate.py)"""
    cool = int(round(cooldown_s / hop_s))
    out, last = [], None
    for i in np.flatnonzero(np.asarray(smoothed) >= thr):
        if last is None or i >= last + cool:
            out.append(i); last = i
    return (np.array(out, dtype=np.float64) + 1) * hop_s


def load_presets(path: Optional[str] = None) -> dict:
    p = Path(path) if path else _HERE / "presets.json"
    d = json.loads(p.read_text())
    return d["presets"] if "presets" in d else d


def _to_mono_float(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x)
    if x.dtype.kind in "iu":
        x = x.astype(np.float32) / float(np.iinfo(x.dtype).max + 1)   # int16 -> [-1, 1)
    else:
        x = x.astype(np.float32, copy=False)
    if x.ndim == 2:
        x = x.mean(axis=1)   # (n, ch) -> mono
    elif x.ndim != 1:
        raise ValueError("audio_chunk must be 1-D (n,) or 2-D (n, channels)")
    return np.ascontiguousarray(x, dtype=np.float32)


def _resample_to_16k(x: np.ndarray, sr: int) -> np.ndarray:
    if sr == MODEL_SR:
        return x
    try:
        from scipy.signal import resample_poly
    except ImportError as e:   # pragma: no cover
        raise ImportError("scipy is required to resample input that is not 16 kHz (pip install scipy)") from e
    g = gcd(MODEL_SR, sr)
    return resample_poly(x, MODEL_SR // g, sr // g).astype(np.float32)


class DoorbellDetector:
    """Causal streaming doorbell detector.

    model_path : path of student_frame_mn10_W4.onnx
    preset     : name in presets.json ("strict" | "balanced" | "sensitive" | "very_sensitive"), or a dict {"k": int, "thr": float, "cooldown_s": float}
    providers  : onnxruntime providers; default = CUDAExecutionProvider if available, else CPU
    presets_path : alternative presets json (e.g. written by calibrate.py)
    cpu_threads  : intra-op threads for the CPU provider (None = onnxruntime default). On the robot, 2-4 is enough for the CPU fallback.

    Resampling (sr != 16 kHz): each hop the last 4 s of NATIVE audio are resampled with scipy.signal.resample_poly (polyphase, Kaiser) and scored,
    so the result depends only on the samples received, never on the chunk sizes. The last ~1 ms of a window has a small filter edge effect (zero padding).
    """

    def __init__(self, model_path: str = None, preset="balanced", providers: Optional[Sequence] = None, presets_path: Optional[str] = None,
                 cpu_threads: Optional[int] = None, warmup: bool = True):
        import onnxruntime as ort
        model_path = str(model_path or (_HERE / "student_frame_mn10_W4.onnx"))
        so = ort.SessionOptions()
        so.log_severity_level = 3
        if cpu_threads:
            so.intra_op_num_threads = int(cpu_threads)
        avail = ort.get_available_providers()
        if providers is None:
            providers = [p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in avail]
        self.session = ort.InferenceSession(model_path, so, providers=list(providers))
        self.providers = self.session.get_providers()
        self._in = self.session.get_inputs()[0].name
        self.window_s, self.hop_s = WINDOW_S, HOP_S
        self._presets = load_presets(presets_path) if presets_path or (_HERE / "presets.json").exists() else {}
        self.preset = None
        self.k, self.cooldown_hops, self.thr = 1, int(COOLDOWN_S / HOP_S), 0.5
        self._raw = deque(maxlen=1)
        self.set_preset(preset)
        self.reset()
        if warmup:
            self._infer(np.zeros(WINDOW_S * MODEL_SR, np.float32))

    # ---------------------------------------------------------------- configuration
    @property
    def presets(self) -> dict:
        return self._presets

    @property
    def cooldown_s(self) -> float:
        return self.cooldown_hops * self.hop_s

    def set_preset(self, preset) -> None:
        if isinstance(preset, str):
            if preset not in self._presets:
                raise KeyError(f"unknown preset {preset!r}; available: {sorted(self._presets)}")
            p = self._presets[preset]; self.preset = preset
        else:
            p = dict(preset); self.preset = "custom"
        self.set_threshold(p["thr"], k=p.get("k", 1), cooldown_s=p.get("cooldown_s", COOLDOWN_S))

    def set_threshold(self, thr: float, k: Optional[int] = None, cooldown_s: Optional[float] = None) -> None:
        """change the operating point on the fly (applies from the next hop)"""
        self.thr = float(thr)
        if k is not None:
            self.k = max(1, int(k))
        if cooldown_s is not None:
            self.cooldown_hops = int(round(float(cooldown_s) / self.hop_s))
        self._raw = deque(self._raw, maxlen=self.k)    # keeps the most recent raw scores when k changes

    # ---------------------------------------------------------------- state
    def reset(self) -> None:
        """forget all audio / smoothing / cooldown state; time restarts at 0"""
        self._sr = None
        self._buf = np.zeros(0, np.float32)    # native-rate audio, covers samples [self._off, self._off + len(buf))
        self._off = 0
        self._n = 0                            # native samples received (excluding any reflect prefix)
        self._hop_idx = 0                      # next hop to score
        self._last_det = None
        self._raw = deque(maxlen=self.k)
        self.last_hops: List[Hop] = []         # hops scored by the latest push()

    # ---------------------------------------------------------------- inference
    def _infer(self, window16: np.ndarray) -> float:
        z = self.session.run(None, {self._in: window16.reshape(1, -1).astype(np.float32, copy=False)})[0]
        return float(1.0 / (1.0 + np.exp(-float(np.ravel(z)[0]))))

    def _window(self, hop_idx: int) -> np.ndarray:
        sr = self._sr
        end = (hop_idx + 1) * sr * self.hop_s - self._off
        start = end - self.window_s * sr
        w = self._buf[max(start, 0):end]
        if start < 0:                         # start-up: not enough history yet -> left zero padding (causal)
            w = np.concatenate([np.zeros(-start, np.float32), w])
        return _resample_to_16k(w, sr)[: self.window_s * MODEL_SR]

    # ---------------------------------------------------------------- streaming API
    def push(self, audio_chunk: np.ndarray, sr: int) -> List[Detection]:
        """Feed audio of any length (mono (n,) or (n, ch); float in [-1, 1] or int16) at sample rate `sr` (must stay constant until reset()).
        Scores every complete 1 s hop and returns the detections fired by this chunk (usually empty). Per-hop scores of this call: self.last_hops."""
        sr = int(sr)
        if self._sr is None:
            self._sr = sr
        elif sr != self._sr:
            raise ValueError(f"sample rate changed from {self._sr} to {sr}; call reset() first")
        x = _to_mono_float(audio_chunk)
        self._buf = np.concatenate([self._buf, x]) if len(self._buf) else x.copy()
        self._n += len(x)
        dets, self.last_hops = [], []
        hop_n = sr * self.hop_s
        while (self._hop_idx + 1) * hop_n <= self._n:
            i = self._hop_idx
            raw = self._infer(self._window(i))
            self._raw.append(raw)
            sm = float(np.mean(self._raw))      # trailing mean over the last k hops (shorter at the start)
            t = (i + 1) * self.hop_s
            self.last_hops.append(Hop(t, raw, sm))
            if sm >= self.thr and (self._last_det is None or i >= self._last_det + self.cooldown_hops):
                self._last_det = i
                dets.append(Detection(t, sm, raw))
            self._hop_idx += 1
        cut = (self._hop_idx + 1) * hop_n - self.window_s * sr - self._off    # drop audio that no later window needs
        if cut > 0:
            self._buf = self._buf[cut:]; self._off += cut
        return dets

    # ---------------------------------------------------------------- offline API
    def score_file(self, path: str, pad: str = "zeros") -> dict:
        """Score a whole audio file with the same streaming logic (state is reset first and afterwards left empty).
        pad="zeros": causal start-up (default, what push() does). pad="reflect": the benchmark harness padding of the first 3 s (reads 3 s ahead; offline only).
        -> dict(times, raw_scores, smoothed, detections (list[Detection]), sr)"""
        import soundfile as sf
        x, sr = sf.read(str(path), dtype="float32", always_2d=False)
        x = _to_mono_float(x)
        self.reset(); self._sr = int(sr)
        if pad == "reflect":
            padn = (self.window_s - self.hop_s) * sr
            if len(x) > padn:
                self._buf = x[1:padn + 1][::-1].copy(); self._off = -padn
        elif pad != "zeros":
            raise ValueError("pad must be 'zeros' or 'reflect'")
        dets = self.push(x, sr)
        hops = self.last_hops
        res = dict(times=np.array([h.time for h in hops]), raw_scores=np.array([h.raw_score for h in hops]), smoothed=np.array([h.smoothed for h in hops]), detections=dets, sr=sr)
        self.reset()
        return res
