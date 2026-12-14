#!/usr/bin/env python
"""Export the deployed student (waveform W s -> last-second binary doorbell logit; MelFast front end + frame_mn + 2-row head) to ONNX and check parity (max abs diff on 50 random windows, torch fp32 CPU vs onnxruntime CPU).
Random windows = 50 real 10 s train-mixture windows (data/distill/audio.npy) cropped to the last W s, plus gain variation.  usage: t6_onnx.py --ckpt X --key frame_mn10 --W 10 --out data/release_candidate/student.onnx"""
import argparse, sys, json
from pathlib import Path
import numpy as np, torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell.student import Student
ap = argparse.ArgumentParser(); ap.add_argument("--ckpt", required=True); ap.add_argument("--key", default="frame_mn10"); ap.add_argument("--W", type=int, default=10); ap.add_argument("--out", required=True); a = ap.parse_args()
S = Student(a.key, a.ckpt, "cpu").eval()
for p in S.parameters(): p.requires_grad_(False)
class Net(torch.nn.Module):
    def __init__(s):
        super().__init__(); h = S.m.strong_head; s.W = torch.nn.Parameter(h.weight[S.tidx].detach().clone(), requires_grad=False); s.b = torch.nn.Parameter(h.bias[S.tidx].detach().clone(), requires_grad=False)
    def forward(s, x):   # x [1, W*16000] float32 in [-1,1] -> [1] logit of the last second (max over its 25 frames of logsumexp(Doorbell, Ding-dong))
        h = S.m.model(S.mel(x))[:, -25:]
        return torch.logsumexp(h @ s.W.T + s.b, -1).max(1).values
net = Net().eval(); Path(a.out).parent.mkdir(parents=True, exist_ok=True); x0 = torch.randn(1, a.W * 16000) * 0.1
torch.onnx.export(net, (x0,), a.out, input_names=["wav"], output_names=["logit"], opset_version=17, dynamo=False)
import onnxruntime as ort
so = ort.SessionOptions(); so.log_severity_level = 3; sess = ort.InferenceSession(a.out, so, providers=["CPUExecutionProvider"])
A = np.load(ROOT / "data/distill/audio.npy", mmap_mode="r"); rng = np.random.default_rng(0); idx = rng.choice(len(A), 50, replace=False); d = []; ref = []
for i in idx:
    x = (np.asarray(A[i], np.float32) / 32768)[-a.W * 16000:][None] * 10 ** (rng.uniform(-6, 6) / 20)
    with torch.no_grad(): t = net(torch.from_numpy(x.astype(np.float32))).numpy()
    o = sess.run(None, {"wav": x.astype(np.float32)})[0]; d.append(float(np.abs(t - o).max())); ref.append(float(t[0]))
# also vs the evaluation path (Student.stream last bin)
with torch.no_grad(): ev = Student.bins(S.frame_z(torch.from_numpy(x.astype(np.float32)), amp=False))[:, -1].numpy()
res = dict(onnx=a.out, W=a.W, max_abs_diff_torch_vs_onnx=max(d), mean_abs_diff=float(np.mean(d)), n_windows=50, logit_range=[min(ref), max(ref)], eval_path_diff_last_window=float(abs(ev - o).max()), size_mb=Path(a.out).stat().st_size / 2 ** 20)
print(json.dumps(res)); json.dump(res, open(Path(a.out).with_suffix(".parity.json"), "w"), indent=1)
