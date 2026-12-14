#!/usr/bin/env python
"""Latency / GPU-memory benchmark of the release ONNX model, batch 1, one 4 s window per 1 s hop (what the detector does every second).
Every variant runs in its own subprocess (clean CUDA context -> its own VRAM number).  GPU memory = this process as reported by nvidia-smi
(incl. CUDA context + ORT arena + cuDNN/cuBLAS workspaces), sampled after warm-up and after the timed runs (peak of both).

variants:  cpu1 / cpu4           CPU provider, 1 / 4 intra-op threads
           cuda                  CUDAExecutionProvider defaults, numpy in / numpy out (includes host<->device copies)
           cuda_tuned            + arena_extend_strategy=kSameAsRequested, cudnn_conv_algo_search=HEURISTIC (smaller memory, no exhaustive search)
           cuda_iobind           tuned + IO binding: input OrtValue on the GPU (updated in place each hop), output kept on the GPU then copied
           cuda_graph            tuned + enable_cuda_graph=1 + IO binding with fixed buffers (CUDA graph replay; the robot-recommended setup if it works)
           e2e_cpu/e2e_cuda      full DoorbellDetector.push() of one 1 s chunk (16 kHz) incl. buffering, smoothing; e2e_cuda_48k adds the 48 kHz -> 16 kHz resample
usage:  python bench_latency.py [--model student_frame_mn10_W4.onnx] [--n 200] [--warmup 50] [--variants all] [--out bench_latency.json]
        CUDA variants need onnxruntime-gpu (+ CUDA 12 / cuDNN 9 libs on LD_LIBRARY_PATH); select the GPU with CUDA_VISIBLE_DEVICES."""
import argparse, json, os, subprocess, sys, time
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ALL = ["cpu1", "cpu4", "cuda", "cuda_tuned", "cuda_iobind", "cuda_graph", "e2e_cpu", "e2e_cuda", "e2e_cuda_48k"]
TUNED = {"arena_extend_strategy": "kSameAsRequested", "cudnn_conv_algo_search": "HEURISTIC"}


def _smi(*args):
    smi = os.environ.get("NVSMI") or "nvidia-smi"
    try:
        return subprocess.run([smi, *args, "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return ""


def gpu_used_mb(idx):
    """device-wide used memory (MiB) of GPU `idx` (PCI bus order); None if nvidia-smi is unavailable"""
    o = _smi("--query-gpu=index,memory.used")
    for l in o.splitlines():
        a_, b_ = [t.strip() for t in l.split(",")]
        if a_ == str(idx):
            return int(b_)
    return None


def gpu_mem_mb(base=None, idx=0):
    """GPU memory of this process (MiB): nvidia-smi per-process figure if listed, else (device used now) - (device used before the session was created); None if unavailable"""
    for l in _smi("--query-compute-apps=pid,used_memory").splitlines():
        a_, b_ = [t.strip() for t in l.split(",")]
        if a_ == str(os.getpid()):
            return int(b_)
    now = gpu_used_mb(idx)
    return now - base if (now is not None and base is not None) else None


def stats(ts):
    ts = np.asarray(ts)
    return dict(median_ms=float(np.median(ts)), p95_ms=float(np.percentile(ts, 95)), mean_ms=float(ts.mean()), max_ms=float(ts.max()))


def run_variant(v, model, n, warmup):
    import onnxruntime as ort
    so = ort.SessionOptions(); so.log_severity_level = 3
    rng = np.random.default_rng(0); x = (rng.standard_normal((1, 64000)) * 0.1).astype(np.float32)
    idx = int((os.environ.get("CUDA_VISIBLE_DEVICES") or "0").split(",")[0]); base = gpu_used_mb(idx)
    mem = []
    out = dict(variant=v, n=n, warmup=warmup, ort=ort.__version__)
    if v.startswith("e2e"):
        sys.path.insert(0, str(HERE))
        from doorbell_detector import DoorbellDetector
        prov = ["CPUExecutionProvider"] if v == "e2e_cpu" else ["CUDAExecutionProvider", "CPUExecutionProvider"]
        det = DoorbellDetector(str(model), "balanced", providers=prov); out["providers"] = det.providers
        sr = 48000 if v.endswith("48k") else 16000
        chunk = (rng.standard_normal(sr) * 0.1).astype(np.float32)
        for _ in range(warmup + 4):
            det.push(chunk, sr)
        mem.append(gpu_mem_mb(base, idx)); ts = []
        for _ in range(n):
            t = time.perf_counter(); det.push(chunk, sr); ts.append((time.perf_counter() - t) * 1000)
        out.update(stats(ts))
    else:
        if v.startswith("cpu"):
            so.intra_op_num_threads = int(v[3:]); prov = [("CPUExecutionProvider", {})]
        else:
            opts = {} if v == "cuda" else dict(TUNED)
            if v == "cuda_graph":
                opts["enable_cuda_graph"] = "1"
            prov = [("CUDAExecutionProvider", opts), "CPUExecutionProvider"] if v != "cuda_graph" else [("CUDAExecutionProvider", opts)]
        sess = ort.InferenceSession(str(model), so, providers=prov); out["providers"] = sess.get_providers()
        name = sess.get_inputs()[0].name; oname = sess.get_outputs()[0].name
        if v in ("cuda_iobind", "cuda_graph"):
            xin = ort.OrtValue.ortvalue_from_numpy(x, "cuda", 0); yout = ort.OrtValue.ortvalue_from_shape_and_type([1], np.float32, "cuda", 0)
            io = sess.io_binding(); io.bind_ortvalue_input(name, xin); io.bind_ortvalue_output(oname, yout)
            ro = ort.RunOptions()
            if v == "cuda_graph":
                ro.add_run_config_entry("gpu_graph_id", "1")
            def f():
                xin.update_inplace(x)                                  # H2D copy of the new 4 s window (256 KB) into the bound buffer
                sess.run_with_iobinding(io, ro); return yout.numpy()   # D2H of one float
        else:
            def f():
                return sess.run(None, {name: x})[0]
        for _ in range(warmup + 4):
            r = f()
        out["logit"] = float(np.ravel(r)[0]); mem.append(gpu_mem_mb(base, idx)); ts = []
        for _ in range(n):
            t = time.perf_counter(); f(); ts.append((time.perf_counter() - t) * 1000)
        out.update(stats(ts))
    mem.append(gpu_mem_mb(base, idx)); mem = [m for m in mem if m is not None] if not (v.startswith("cpu") or v == "e2e_cpu") else []
    out["gpu_mem_mb_process"] = max(mem) if mem else None
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default=str(HERE / "student_frame_mn10_W4.onnx")); ap.add_argument("--n", type=int, default=200); ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--variants", nargs="+", default=["all"]); ap.add_argument("--out", default=str(HERE / "bench_latency.json")); ap.add_argument("--_one", default=None); a = ap.parse_args()
    if a._one:
        print("RESULT " + json.dumps(run_variant(a._one, a.model, a.n, a.warmup))); sys.exit(0)
    res = []
    for v in (ALL if a.variants == ["all"] else a.variants):
        p = subprocess.run([sys.executable, __file__, "--model", a.model, "--n", str(a.n), "--warmup", str(a.warmup), "--_one", v], capture_output=True, text=True)
        line = [l for l in p.stdout.splitlines() if l.startswith("RESULT ")]
        if line:
            r = json.loads(line[0][7:])
        else:
            r = dict(variant=v, error=(p.stderr.strip().splitlines() or ["failed"])[-1][:300])
        res.append(r); print(r, flush=True)
    meta = dict(cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"), cpu_count=os.cpu_count(), note="batch 1, 4 s window per 1 s hop; GPU memory = process incl. CUDA context (nvidia-smi); gpu on this machine: V100")
    json.dump(dict(meta=meta, results=res), open(a.out, "w"), indent=1)
    print("\n| variant | median ms | p95 ms | GPU MiB (process) |\n|--|--|--|--|")
    for r in res:
        print(f"| {r['variant']} | " + (f"{r['median_ms']:.2f} | {r['p95_ms']:.2f} | {r.get('gpu_mem_mb_process')} |" if "median_ms" in r else f"ERROR {r['error']} | | |"))
