#!/usr/bin/env python
"""Trial 6: append the T6 rows (results/trials/t6/_row_*.md) to results/leaderboards/v2_curated.md and add deployability columns (params / VRAM / V100 ms per 1 s hop / RTX 3050 laptop estimate / CPU ms) from results/trials/t6/deploy_*.json.
Idempotent (strips earlier T6 rows and the deploy columns first)."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]
P = R / "results/leaderboards/v2_curated.md"; L = P.read_text().rstrip("\n").split("\n")
hdr = next(i for i, l in enumerate(L) if l.startswith("| model |"))
head, rows = L[:hdr], [l for l in L[hdr + 2:] if l.startswith("|") and "[T6]" not in l]
cut = lambda l: l.split(" | ")[: 17] if False else l
def strip(l):
    c = [x for x in l.strip().strip("|").split("|")]
    return "|".join(c[:18]) if len(c) > 18 else "|".join(c)
rows = ["|" + strip(l) + "|" for l in rows]; hdrline = "|" + strip(L[hdr]) + "|"
t6 = []
for f in ["t6_s1_mn10", "t6_s2_mn06", "t6_s3_mn10_it2_12k", "t6_s4_mn10_it2b_8k", "t6_s4_mn10_it2b_16k", "t6_s4_mn10_it2b_8k_W4"]:
    p = R / f"results/trials/t6/_row_{f}.md"
    if p.exists(): t6 += [l for l in p.read_text().split("\n") if l.startswith("| [T6]")]
rows = rows[:next(i for i, l in enumerate(rows) if "[T5-ens]" in l) + 1] + t6 + rows[next(i for i, l in enumerate(rows) if "[T5-ens]" in l) + 1:]
J = lambda n: json.load(open(R / f"results/trials/t6/deploy_{n}.json"))
te = J("t4"); tm = te["params"]; M = dict(beats=(tm["beats_head"], te["gpu_ms"]["beats_head"], te["cpu_ms_1t_members"]["beats_head"], te["cpu_ms_4t_members"]["beats_head"]),
    fp=(tm["fpasst"], te["gpu_ms"]["fpasst"], te["cpu_ms_1t_members"]["fpasst"], te["cpu_ms_4t_members"]["fpasst"]), cnn=(tm["cnn14"], te["gpu_ms"]["cnn14_fp32"], te["cpu_ms_1t_members"]["cnn14"], te["cpu_ms_4t_members"]["cnn14"]))
def comp(keys):
    p = sum(M[k][0] for k in keys); g = sum(M[k][1] for k in keys); c1 = sum(M[k][2] for k in keys); c4 = sum(M[k][3] for k in keys)
    return f"{p/1e6:.0f}M", f"~{p*2/2**20:.0f} (fp16 weights)", f"{g:.1f} (eager)", f"{g*3:.0f}-{g*4:.0f}", f"{c1:.0f} / {c4:.0f}"
def stu(key, W):
    d = J(f"{key}_W{W}"); return (f"{d['params_deployed']/1e6:.2f}M", f"{d['vram_mb']:.0f} (measured, W={W})", f"{d['gpu_ms_eager']:.1f} eager / {d['gpu_ms_graph']:.1f} CUDA-graph", f"{d['gpu_ms_graph']*3:.1f}-{d['gpu_ms_graph']*4:.1f} (graph)", f"{d['cpu_ms_1t']:.0f} / {d['cpu_ms_4t']:.0f}")
def dep(label):
    if "[T6]" in label:
        k = "frame_mn06" if "mn06" in label else "frame_mn10"; return stu(k, 4 if "4 s streaming" in label else 10)
    if "-ens]" in label: 
        a = comp(["beats", "fp", "cnn"]); return (a[0], "~720 (BEATs+fPaSST measured 559 + CNN14 fp16 wts 155)", f"{te['gpu_ms_total']:.1f} (eager)", a[3], a[4])
    if "CNN14 zs + BEATs mlp_0" in label: return comp(["cnn", "beats"])
    if "mlp_0 0.75 + FT n4" in label: return comp(["beats", "fp"])
    if "PANNs CNN14" in label: return comp(["cnn"])
    if "BEATs AS2M zero-shot" in label or "BEATs w2 + mlp" in label or "[T4a" in label or "[T5a" in label: return comp(["beats"])
    if "fPaSST" in label and "SED" in label or "[T4b" in label or "[T5b" in label: return comp(["fp"])
    return ("-",) * 5
tag = "| params (deployed) | VRAM MB fp16, batch-1 step | V100 ms per 1 s hop | RTX 3050 laptop est. ms (V100 x3-4) | CPU ms per hop 1 thread / 4 threads |"
out = [hdrline.rstrip("|") + tag[1:], "|" + "--|" * 23]
for l in rows:
    label = l.split("|")[1].strip(); out.append(l.rstrip("|") + "| " + " | ".join(dep(label)) + " |")
note = ("\n\nDeployability columns (Trial 6): V100 ms = median of 200 batch-1 steps (50 warm-up) incl. mel front end; students run the last W s of audio (W=4 for the release candidate, W=10 otherwise) in fp16; ensembles = sum of members "
        "(BEATs 2 s window, fPaSST 10 s window, CNN14 2 s window, fp16 except CNN14 fp32). 'eager' is python-dispatch bound on this machine (small kernels); 'CUDA-graph' is pure GPU time. RTX 3050 laptop estimates assume 3-4x the V100 time (not measured). "
        "VRAM = torch.cuda.max_memory_allocated (weights+activations, CUDA context excluded, ~250-400 MB extra per process). Student params = backbone + 2-row head (the 447-class head is sliced to Doorbell/Ding-dong). Components of ensemble rows use the members' own sizes.\n")
P.write_text("\n".join(head + out) + note); print(len(rows), "rows")
