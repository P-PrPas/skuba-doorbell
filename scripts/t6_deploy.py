#!/usr/bin/env python
"""Deployability metrics (Trial 6).  usage: t6_deploy.py student --key frame_mn10 [--ckpt X] --W 10 | teacher --spec t4  -> JSON line on stdout and results/t6/deploy_<tag>.json
 params           : total / deployed (student: the strong head is sliced to the 2 rows Doorbell+Ding-dong)
 vram_mb          : torch.cuda.max_memory_allocated after loading the fp16 weights fresh + one streaming step (batch 1), i.e. weights + activations (CUDA context NOT included); ctx_mb: nvidia-smi process memory incl. context
 gpu_ms           : median of 200 batch-1 steps (50 warm-up), fp16, eager (python dispatch) and CUDA-graph replay (pure GPU time); RTX 3050 laptop estimate = V100 x 3.5 (assumption, range 3-4)
 cpu_ms_1t/4t     : fp32 median of 30 steps with 1 / 4 torch threads.
One streaming step = the last W seconds of audio -> mel -> network -> last-second score."""
import argparse, json, sys, time, os, subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
import torch
ap = argparse.ArgumentParser(); ap.add_argument("what", choices=["student", "teacher"]); ap.add_argument("--key", default="frame_mn10"); ap.add_argument("--ckpt", default=""); ap.add_argument("--W", type=int, default=10)
ap.add_argument("--spec", default="t4"); ap.add_argument("--tag", default=""); ap.add_argument("--device", default="cuda:0"); a = ap.parse_args()
dev = torch.device(a.device); res = dict(what=a.what)
med = lambda f, n, w, sync: (lambda ts: float(np.median(ts)))([(f(), )[0] for _ in range(0)] or _time(f, n, w, sync))

def _time(f, n, warm, sync):
    for _ in range(warm): f()
    ts = []
    for _ in range(n):
        if sync: torch.cuda.synchronize()
        t = time.perf_counter(); f()
        if sync: torch.cuda.synchronize()
        ts.append((time.perf_counter() - t) * 1000)
    return ts

def ctx_mb():
    try:
        o = subprocess.run([os.environ["NVSMI"], "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
        return [int(l.split(",")[1]) for l in o.strip().splitlines() if int(l.split(",")[0]) == os.getpid()][0]
    except Exception: return None

class Deployed(torch.nn.Module):   # waveform [1,W*16000] -> last-second binary logit [1]; head sliced to the 2 needed rows
    def __init__(self, S):
        super().__init__(); self.S = S; h = S.m.strong_head; self.W = torch.nn.Parameter(h.weight[S.tidx].detach().clone(), requires_grad=False); self.b = torch.nn.Parameter(h.bias[S.tidx].detach().clone(), requires_grad=False)
    def forward(self, x):
        mel = self.S.mel(x); h = self.S.m.model(mel)[:, -25:]        # last second (25 frames)
        return torch.logsumexp(h @ self.W.T + self.b, -1).max(1).values

if a.what == "student":
    from doorbell.student import Student
    S = Student(a.key, a.ckpt or None, "cpu").eval(); net = Deployed(S).eval()
    res.update(key=a.key, W=a.W, params_total=sum(p.numel() for p in S.parameters() if p is not S.mel.basis) , params_deployed=sum(p.numel() for p in net.parameters()) - 0)
    res["params_total"] = sum(p.numel() for p in S.m.parameters()); res["params_deployed"] = sum(p.numel() for n, p in S.m.model.named_parameters()) + net.W.numel() + net.b.numel()
    x = torch.randn(1, a.W * 16000) * 0.1
    for th in (1, 4):
        torch.set_num_threads(th)
        with torch.inference_mode(): res[f"cpu_ms_{th}t"] = float(np.median(_time(lambda: net(x), 30, 5, False)))
    torch.set_num_threads(1)
    if dev.type == "cuda":
        torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats(dev); base = torch.cuda.memory_allocated(dev)
        net = net.half().to(dev); xg = x.half().to(dev) if False else x.to(dev)
        # fp16 net, fp32 mel -> run mel in fp32 then cast: emulate deployment with autocast
        def step():
            with torch.inference_mode(), torch.autocast("cuda", dtype=torch.float16): return net.float()(xg) if False else net(xg)
        net = net.float()   # keep weights fp32 for the front end; conv net runs in fp16 autocast (deployed weights = fp16: counted below)
        step(); torch.cuda.synchronize(); res["vram_mb_autocast_fp32_weights"] = torch.cuda.max_memory_allocated(dev) / 2 ** 20
        # true fp16 weights: halve everything except the mel basis path
        net.half(); net.S.mel.float(); 
        class H(torch.nn.Module):
            def __init__(s, n): super().__init__(); s.n = n
            def forward(s, x):
                mel = s.n.S.mel(x); h = s.n.S.m.model(mel.half())[:, -25:]; return torch.logsumexp(h @ s.n.W.T + s.n.b, -1).max(1).values.float()
        hn = H(net).eval(); torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats(dev)
        with torch.inference_mode(): hn(xg)
        torch.cuda.synchronize(); res["vram_mb"] = torch.cuda.max_memory_allocated(dev) / 2 ** 20; res["weights_mb_fp16"] = sum(p.numel() * p.element_size() for p in net.parameters()) / 2 ** 20; res["ctx_mb_nvsmi"] = ctx_mb()
        f = lambda: hn(xg)
        with torch.inference_mode():
            res["gpu_ms_eager"] = float(np.median(_time(f, 200, 50, True)))
            g = torch.cuda.CUDAGraph(); s = torch.cuda.Stream()
            with torch.cuda.stream(s):
                for _ in range(3): f()
            torch.cuda.synchronize()
            with torch.cuda.graph(g): out = f()
            res["gpu_ms_graph"] = float(np.median(_time(lambda: g.replay(), 200, 50, True)))
        res["rtx3050_est_ms_eager"] = [res["gpu_ms_eager"] * 3, res["gpu_ms_eager"] * 4]; res["rtx3050_est_ms_graph"] = [res["gpu_ms_graph"] * 3, res["gpu_ms_graph"] * 4]
else:
    from doorbell.teacher import Teacher
    T = Teacher(a.spec, a.device if dev.type == "cuda" else "cpu")
    x = np.random.randn(160000).astype(np.float32) * 0.1
    parts = {}
    # streaming step of every member (batch 1): BEATs 2 s window (+MLP head), fPaSST 10 s window, CNN14 2 s window
    w2 = torch.randn(1, 32000, device=T.dev) * 0.1; w10 = torch.randn(1, 160000, device=T.dev) * 0.1
    def beats(): return T._beats_emb(w2)
    def cnn(): return T._cnn_p(w2)
    def fp(): return T._fp_bins(T.fp[0][1], w10, True)
    mem = {"beats_head": beats if T.heads else None, "fpasst": fp if T.fp else None, "cnn14": cnn if T.cnn is not None else None}
    res["params"] = {}
    if T.heads: res["params"]["beats_head"] = sum(p.numel() for p in T.beats.parameters()) + sum(h[3].numel() + h[5].numel() for h in T.heads)
    if T.fp: res["params"]["fpasst"] = sum(p.numel() for p in T.fp[0][1].m.parameters())
    if T.cnn is not None: res["params"]["cnn14"] = sum(p.numel() for p in T.cnn.parameters())
    res["params_total"] = int(sum(res["params"].values()))
    nets = ([T.beats] if T.heads else []) + ([T.fp[0][1].m] if T.fp else []) + ([T.cnn] if T.cnn is not None else [])
    for n in nets: n.half()
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats(dev)
    T.half = True
    w2h, w10h = w2, w10
    def beats(): return T._beats_emb(w2h.half())
    def cnn(): return T._cnn_p(w2h)   # cnn runs fp32 front end; inputs fp32 for the mel; net half
    tot = 0.0
    with torch.inference_mode():
        for name, f in (("beats_head", beats if T.heads else None), ("fpasst", fp if T.fp else None)):
            if f is None: continue
            res.setdefault("gpu_ms", {})[name] = float(np.median(_time(f, 100, 20, True))); tot += res["gpu_ms"][name]
    res["vram_mb_members_fp16_beats_fpasst"] = torch.cuda.max_memory_allocated(dev) / 2 ** 20
    res["note"] = "CNN14 fp32 (BatchNorm/logmel fp32 path) not included in the fp16 numbers; see cnn14_fp32"
    if T.cnn is not None:
        T.cnn.float()
        with torch.inference_mode(): res["gpu_ms"]["cnn14_fp32"] = float(np.median(_time(lambda: T._cnn_p(w2h), 100, 20, True))); tot += res["gpu_ms"]["cnn14_fp32"]
    res["gpu_ms_total"] = tot; res["weights_mb_fp16"] = res["params_total"] * 2 / 2 ** 20; res["rtx3050_est_ms_total"] = [tot * 3, tot * 4]
    # CPU (fp32): rebuild on CPU
    del T; torch.cuda.empty_cache()
    Tc = Teacher(a.spec, "cpu"); xc = {"w2": torch.randn(1, 32000) * 0.1, "w10": torch.randn(1, 160000) * 0.1}
    for th in (1, 4):
        torch.set_num_threads(th); t = 0.0; d = {}
        with torch.inference_mode():
            if Tc.heads: d["beats_head"] = float(np.median(_time(lambda: Tc._beats_emb(xc["w2"]), 5, 1, False)))
            if Tc.fp: d["fpasst"] = float(np.median(_time(lambda: Tc._fp_bins(Tc.fp[0][1], xc["w10"], True), 5, 1, False)))
            if Tc.cnn is not None: d["cnn14"] = float(np.median(_time(lambda: Tc._cnn_p(xc["w2"]), 5, 1, False)))
        res[f"cpu_ms_{th}t"] = sum(d.values()); res[f"cpu_ms_{th}t_members"] = d
tag = a.tag or (a.key + f"_W{a.W}" if a.what == "student" else a.spec)
(ROOT / "results/t6").mkdir(exist_ok=True); json.dump(res, open(ROOT / f"results/t6/deploy_{tag}.json", "w"), indent=1); print(json.dumps(res))
