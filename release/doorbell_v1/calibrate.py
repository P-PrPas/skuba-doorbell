#!/usr/bin/env python
"""On-site calibration of the doorbell detector (run on setup day).

  python calibrate.py --ambient arena_10min.wav arena_20min.wav [--doorbell bell1.wav bell2.wav ...]
                      [--window-min 5] [--budget 0.5] [--model student_frame_mn10_W4.onnx] [--write-preset venue_presets.json]

--ambient   recordings of the ARENA AMBIENCE WITHOUT a doorbell, through the robot's own microphone chain (10-30 min or more; the more the better;
            include the noises the robot will really hear: crowd, announcer, music, robot motors, other bells). Any sample rate / channels.
--doorbell  optional short recordings of the venue's REAL doorbell (one or more rings per file, through the robot mic, ideally at the distance/angle of the task).
--window-min  length (minutes) of the listening window in which the robot waits for the bell (e.g. 5).
--budget    maximum EXPECTED number of false alarms per listening window you accept (e.g. 0.5 = one false alarm every two windows).
It scores everything once, then reports per preset: detections on the ambience (= false alarms), FA/h, expected FAs per window, 95 % upper bound of the FA rate
(Poisson; a short recording cannot prove a low rate: with 0 detections in T minutes the upper bound is 3/T), the share of listening windows that contain >= 1 FA,
and (if --doorbell) which recordings are detected. Finally it recommends the MOST SENSITIVE preset whose FA estimate fits the budget (and, separately, the most
sensitive one whose 95 % upper bound fits), and a venue-specific threshold when doorbell recordings are given.  Nothing is trained or changed; the output is advice."""
import argparse, json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from doorbell_detector import DoorbellDetector, detect_offline, smooth_trailing, load_presets   # noqa: E402

ORDER = ["strict", "balanced", "sensitive", "very_sensitive"]     # least -> most sensitive


def poisson_upper(n, hours, alpha=0.05):
    """one-sided 95 % upper bound of an event rate (per hour): exact Garwood"""
    from scipy.stats import chi2
    return float(chi2.ppf(1 - alpha, 2 * n + 2) / 2 / hours)


def score(det, path):
    r = det.score_file(path, pad="zeros")
    return r["raw_scores"], r["sr"]


def windows_with_fa(det_times, dur_s, win_s, step_s=10.0):
    """share of sliding listening windows (length win_s, step 10 s) that contain >= 1 detection"""
    if dur_s < win_s:
        return None
    starts = np.arange(0, dur_s - win_s + 1e-9, step_s)
    return float(np.mean([(det_times > s0).any() and ((det_times > s0) & (det_times <= s0 + win_s)).any() for s0 in starts])) if len(det_times) else 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ambient", nargs="+", required=True); ap.add_argument("--doorbell", nargs="*", default=[])
    ap.add_argument("--window-min", type=float, default=5.0); ap.add_argument("--budget", type=float, default=0.5, help="max expected false alarms per listening window")
    ap.add_argument("--model", default=str(HERE / "student_frame_mn10_W4.onnx")); ap.add_argument("--presets", default=None); ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--write-preset", default=None, help="write the recommended operating point(s) to this json (usable as DoorbellDetector(presets_path=..., preset='venue'))"); ap.add_argument("--json", default=None)
    a = ap.parse_args()
    presets = load_presets(a.presets); names = [n for n in ORDER if n in presets] + [n for n in presets if n not in ORDER]
    det = DoorbellDetector(a.model, "balanced", providers=["CPUExecutionProvider"] if a.cpu else None, presets_path=a.presets)
    print(f"providers: {det.providers}")
    amb = []                                                           # list of (raw scores per recording)
    for p in a.ambient:
        s, sr = score(det, p); amb.append(s); print(f"ambient {Path(p).name}: {len(s) / 60:.1f} min, sr {sr}, hop scores: median {np.median(s):.4f}, p99 {np.percentile(s, 99):.3f}, p99.9 {np.percentile(s, 99.9):.3f}, max {s.max():.3f}")
    hours = sum(len(s) for s in amb) / 3600.0
    allv = np.concatenate(amb)
    print(f"\nAMBIENCE total {hours * 60:.1f} min. Score percentiles (raw hop score): " + ", ".join(f"p{q}={np.percentile(allv, q):.3f}" for q in (50, 90, 99, 99.9, 100)))
    if hours * 60 < 10:
        print("WARNING: less than 10 min of ambience -> FA estimates are very uncertain, record more.")
    win_s = a.window_min * 60
    rows = {}
    for n in names:
        p = presets[n]; times = []; off = 0.0; nwin = []
        for s in amb:
            t = detect_offline(smooth_trailing(s, p["k"]), p["thr"], p.get("cooldown_s", 3.0)); times.append(t + off); nwin.append((t, len(s))); off += len(s)
        t_all = np.concatenate(times) if times else np.array([]); nfa = int(len(t_all))
        wfrac = [windows_with_fa(t, d, win_s) for t, d in nwin]; wfrac = [w for w in wfrac if w is not None]
        rate = nfa / hours
        rows[n] = dict(k=p["k"], thr=p["thr"], n_detections=nfa, fa_per_h=rate, fa_per_window=rate * a.window_min / 60, fa_per_h_upper95=poisson_upper(nfa, hours),
                       fa_per_window_upper95=poisson_upper(nfa, hours) * a.window_min / 60, share_windows_with_fa=float(np.mean(wfrac)) if wfrac else None,
                       benchmark_fa_per_h_test=p.get("test", {}).get("fa_per_h"), benchmark_recall_test=p.get("test", {}).get("recall_curated"))
    bells = {}
    for p in a.doorbell:
        s, sr = score(det, p); bells[Path(p).name] = s
    for n in names:
        if bells:
            pr = presets[n]; hit = {}
            for f, s in bells.items():
                t = detect_offline(smooth_trailing(s, pr["k"]), pr["thr"], pr.get("cooldown_s", 3.0)); hit[f] = [float(x) for x in t]
            rows[n]["doorbell_files_detected"] = sum(1 for v in hit.values() if v); rows[n]["doorbell_files"] = len(hit); rows[n]["doorbell_hit_rate"] = rows[n]["doorbell_files_detected"] / len(hit)
            rows[n]["doorbell_detail"] = hit
    print(f"\nPer preset (listening window {a.window_min:g} min, budget {a.budget:g} expected FA/window):")
    hdr = "preset          k  thr     det  FA/h   FA/window (95%UB)   windows with FA   benchmark FA/h" + ("   doorbell files hit" if bells else "")
    print(hdr)
    for n in names:
        r = rows[n]
        print(f"{n:<15} {r['k']}  {r['thr']:.4f}  {r['n_detections']:>3}  {r['fa_per_h']:>5.2f}   {r['fa_per_window']:.2f} ({r['fa_per_window_upper95']:.2f})        "
              f"{'-' if r['share_windows_with_fa'] is None else format(r['share_windows_with_fa'], '.0%'):>6}            {r['benchmark_fa_per_h_test'] if r['benchmark_fa_per_h_test'] is None else format(r['benchmark_fa_per_h_test'], '.2f'):>5}"
              + (f"            {r['doorbell_files_detected']}/{r['doorbell_files']}" if bells else ""))
    ok_pt = [n for n in names if rows[n]["fa_per_window"] <= a.budget]; ok_ub = [n for n in names if rows[n]["fa_per_window_upper95"] <= a.budget]
    rec = dict(budget_fa_per_window=a.budget, window_min=a.window_min, ambient_minutes=hours * 60)
    print()
    for label, ok, key in (("point estimate", ok_pt, "recommended_point"), ("95 % upper bound (conservative)", ok_ub, "recommended_conservative")):
        if ok:
            best = ok[-1]; rec[key] = best
            print(f"RECOMMENDED ({label}): preset '{best}'  [{rows[best]['fa_per_window']:.2f} expected FA per {a.window_min:g}-min window on this ambience]")
        else:
            rec[key] = None
            print(f"RECOMMENDED ({label}): none of the presets fits the budget of {a.budget:g} FA/window (even '{names[0]}' has {rows[names[0]]['fa_per_window']:.2f}); raise the budget, use a custom higher threshold, or record the noise sources that cause the alarms.")
    if rec["recommended_point"] and bells:
        b = rec["recommended_point"]; print(f"  with the doorbell recordings: '{b}' detects {rows[b]['doorbell_files_detected']}/{rows[b]['doorbell_files']} files")
        miss = [f for f, v in rows[b]["doorbell_detail"].items() if not v]
        if miss:
            print(f"  NOT detected by '{b}': {', '.join(miss)}")
    if bells:
        mx = {f: float(s.max()) for f, s in bells.items()}; rec["doorbell_file_max_raw_score"] = mx
        print("\nDOORBELL recordings, max raw hop score per file: " + ", ".join(f"{f}={v:.3f}" for f, v in mx.items()))
        thr_all = min(mx.values()) * 0.9
        t = [detect_offline(s, thr_all, 3.0) for s in amb]; nfa = int(sum(len(x) for x in t))
        rec["venue_threshold_k1"] = dict(k=1, thr=float(thr_all), cooldown_s=3.0, ambient_fa_per_h=nfa / hours, ambient_fa_per_window=nfa / hours * a.window_min / 60, fa_upper95_per_h=poisson_upper(nfa, hours))
        print(f"custom venue threshold (k=1, 0.9 x the weakest doorbell file's max score = {thr_all:.3f}): detects all {len(bells)} recordings; ambience FA/h {nfa / hours:.2f} ({nfa / hours * a.window_min / 60:.2f} per window). "
              f"If that FA rate is acceptable, use set_threshold({thr_all:.3f}). Few recordings => the margin is uncertain; record more rings (different distance/angle).")
        if a.write_preset:
            json.dump({"presets": {**{n: dict(k=presets[n]["k"], thr=presets[n]["thr"], cooldown_s=presets[n].get("cooldown_s", 3.0)) for n in names}, "venue": dict(k=1, thr=float(thr_all), cooldown_s=3.0)}}, open(a.write_preset, "w"), indent=1)
            print(f"wrote {a.write_preset} (presets + 'venue')")
    elif a.write_preset and rec.get("recommended_point"):
        b = rec["recommended_point"]; json.dump({"presets": {"venue": dict(k=presets[b]["k"], thr=presets[b]["thr"], cooldown_s=presets[b].get("cooldown_s", 3.0))}}, open(a.write_preset, "w"), indent=1)
        print(f"wrote {a.write_preset} ('venue' = '{b}')")
    if a.json:
        json.dump(dict(presets=rows, recommendation=rec), open(a.json, "w"), indent=1, default=float)
    print("\nNote: benchmark numbers (FA/h, recall) come from synthetic scenes; the ambience above is the real measurement. Re-run calibrate.py whenever the microphone, gain or venue changes.")


if __name__ == "__main__":
    main()
