"""Parity / invariance tests of release/doorbell_v1.   Run:  pytest -v release/doorbell_v1/tests   (GPU env: see README, `source scripts/gpu_env.sh`)
(a) scores of DoorbellDetector on benchmark test-stream chunks == the harness' saved student scores (results/scores_v2/t6_s4_mn10_it2b_8k_W4/test_stream.npy)
    and identical detections for every preset;   (b) chunk-size invariance (0.1 s / 1 s / 7 s / odd sizes) at 16 kHz and 44.1 kHz;   (c) CPU vs CUDA provider agreement.
Tests that need the benchmark data (data/bench_v2, results/scores_v2) are skipped when it is not present (e.g. on the robot)."""
import os
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from doorbell_detector import DoorbellDetector, detect_offline, smooth_trailing  # noqa: E402

REPO = Path(os.environ.get("DOORBELL_REPO", HERE.parents[1]))
MODEL = HERE / "student_frame_mn10_W4.onnx"
SAVED = REPO / "results/scores_v2/t6_s4_mn10_it2b_8k_W4/test_stream.npy"
CHUNKS = [2, 60, 100, 143]            # chunks with detections at the balanced threshold (and events)
needs_data = pytest.mark.skipif(not (SAVED.exists() and (REPO / "data/bench_v2/test/stream").exists()), reason="benchmark data not available")
MAX_ABS_SCORE_DIFF = 2e-3             # fp32 onnxruntime vs the harness (torch fp16 autocast, eager)


def _providers():
    import onnxruntime as ort
    return ort.get_available_providers()


def _has_cuda():
    if "CUDAExecutionProvider" not in _providers():
        return False
    try:
        return "CUDAExecutionProvider" in DoorbellDetector(str(MODEL), providers=["CUDAExecutionProvider", "CPUExecutionProvider"], warmup=True).providers
    except Exception:
        return False


@pytest.fixture(scope="module")
def det():
    return DoorbellDetector(str(MODEL), preset="balanced")


def _chunk(c):
    import soundfile as sf
    x, sr = sf.read(REPO / f"data/bench_v2/test/stream/chunk_{c:03d}.flac", dtype="float32")
    assert sr == 16000
    return x


@needs_data
@pytest.mark.parametrize("c", CHUNKS)
def test_a_scores_match_harness(det, c, tmp_path):
    import soundfile as sf
    saved = np.load(SAVED)[c * 600:(c + 1) * 600]
    x = _chunk(c)
    p = tmp_path / "c.wav"; sf.write(p, x, 16000, subtype="FLOAT")
    r = det.score_file(p, pad="reflect")                    # harness padding of the first 3 s (offline) -> every hop comparable
    d = np.abs(r["raw_scores"] - saved)
    print(f"chunk {c}: max|dp| all hops {d.max():.2e}, mean {d.mean():.2e}")
    assert len(r["raw_scores"]) == 600 and d.max() < MAX_ABS_SCORE_DIFF
    # detections for every preset equal the harness post-processing applied to the saved scores
    for name, p_ in det.presets.items():
        ref = detect_offline(smooth_trailing(saved, p_["k"]), p_["thr"])
        det.set_preset(name)
        got = detect_offline(smooth_trailing(r["raw_scores"], p_["k"]), p_["thr"])
        assert np.array_equal(ref, got), (name, ref, got)
    det.set_preset("balanced")


@needs_data
def test_a_causal_push_matches_harness_after_startup(det):
    """pure causal push() (zero left padding): hops >= 3 (full window) match the harness exactly; only the first 3 hops may differ."""
    c = 60
    saved = np.load(SAVED)[c * 600:(c + 1) * 600]
    det.reset()
    det.push(_chunk(c)[: 16000 * 600], 16000)
    got = np.array([h.raw_score for h in det.last_hops])
    d = np.abs(got - saved)
    print(f"causal push: hops>=3 max|dp| {d[3:].max():.2e}; first 3 hops max|dp| {d[:3].max():.2e}")
    assert d[3:].max() < MAX_ABS_SCORE_DIFF
    det.reset()


@needs_data
def test_a_streaming_detections_equal_offline(det):
    """incremental detections of push() == detect_offline() on the same raw scores (smoothing + threshold + cooldown), incl. k > 1"""
    x = _chunk(100)
    for preset in ("balanced", {"k": 3, "thr": 0.08, "cooldown_s": 3.0}):
        det.set_preset(preset); det.reset()
        dets = det.push(x, 16000)
        raw = np.array([h.raw_score for h in det.last_hops])
        ref = detect_offline(smooth_trailing(raw, det.k), det.thr, det.cooldown_s)
        assert len(dets) > 0 and np.allclose([d.time for d in dets], ref)
    det.set_preset("balanced"); det.reset()


@needs_data
@pytest.mark.parametrize("sr", [16000, 44100])
def test_b_chunk_size_invariance(det, sr):
    x16 = _chunk(100)[: 16000 * 150]                       # 150 s with several doorbell events
    x = x16 if sr == 16000 else __import__("scipy.signal", fromlist=["resample_poly"]).resample_poly(x16, 441, 160).astype(np.float32)
    det.set_preset({"k": 2, "thr": 0.03, "cooldown_s": 3.0})  # very low threshold -> many detections to compare
    runs = []
    for n in (int(0.1 * sr), sr, 7 * sr, 12345, 3 * sr + 17):
        det.reset(); dets, scores = [], []
        for i in range(0, len(x), n):
            dets += det.push(x[i:i + n], sr); scores += [h.raw_score for h in det.last_hops]
        runs.append((dets, np.array(scores)))
    ref_d, ref_s = runs[0]
    assert len(ref_d) >= 3
    for dets, scores in runs[1:]:
        assert [d.time for d in dets] == [d.time for d in ref_d]
        assert np.array_equal(scores, ref_s)                 # bit-identical hop scores, not just detections
    det.set_preset("balanced"); det.reset()


@needs_data
def test_b_resampled_44k_close_to_16k(det):
    """44.1 kHz input (polyphase resampled inside) gives scores close to the native 16 kHz run (informational bound)"""
    from scipy.signal import resample_poly
    x16 = _chunk(60)[: 16000 * 200]
    x44 = resample_poly(x16, 441, 160).astype(np.float32)
    det.reset(); det.push(x16, 16000); a = np.array([h.raw_score for h in det.last_hops])
    det.reset(); det.push(x44, 44100); b = np.array([h.raw_score for h in det.last_hops])
    det.reset()
    print(f"16k vs 44.1k->16k: max|dp| {np.abs(a[3:] - b[3:]).max():.3f}")
    assert np.abs(a[3:] - b[3:]).max() < 0.05


def test_b_synthetic_invariance_and_formats(det):
    rng = np.random.default_rng(0)
    x = (rng.standard_normal(16000 * 20) * 0.05).astype(np.float32)
    det.set_preset({"k": 1, "thr": 0.0, "cooldown_s": 3.0})  # thr 0 -> detection every 3 hops: tests the cooldown path
    det.reset(); a = det.push(x, 16000)
    det.reset(); b = [d for i in range(0, len(x), 1600) for d in det.push(x[i:i + 1600], 16000)]
    assert [d.time for d in a] == [d.time for d in b] == [float(t) for t in range(1, 21, 3)]
    det.reset(); c = det.push((x * 32767).astype(np.int16), 16000)        # int16 input
    det.reset(); e = det.push(np.stack([x, x], 1), 16000)                  # stereo (n, 2) -> mono mean
    assert [d.time for d in c] == [d.time for d in e] == [d.time for d in a]
    with pytest.raises(ValueError):
        det.push(x[:100], 8000)
    det.set_preset("balanced"); det.reset()


@needs_data
@pytest.mark.skipif(not _has_cuda(), reason="CUDAExecutionProvider not available")
def test_c_cpu_vs_cuda(det):
    x = _chunk(100)[: 16000 * 200]
    cpu = DoorbellDetector(str(MODEL), providers=["CPUExecutionProvider"])
    gpu = DoorbellDetector(str(MODEL), providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
    assert gpu.providers[0] == "CUDAExecutionProvider" and cpu.providers == ["CPUExecutionProvider"]
    cpu.push(x, 16000); gpu.push(x, 16000)
    a = np.array([h.raw_score for h in cpu.last_hops]); b = np.array([h.raw_score for h in gpu.last_hops])
    print(f"CPU vs CUDA: max|dp| {np.abs(a - b).max():.2e}")
    assert np.abs(a - b).max() < 1e-3
    cpu.set_preset("very_sensitive"); gpu.set_preset("very_sensitive"); cpu.reset(); gpu.reset()
    assert [d.time for d in cpu.push(x, 16000)] == [d.time for d in gpu.push(x, 16000)]
