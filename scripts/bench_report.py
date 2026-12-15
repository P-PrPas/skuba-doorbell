#!/usr/bin/env python
"""Phase 2F: checksums + sanity stats -> {bench}/CHECKSUMS.txt, results/bench_{v}_generated.md, results/bench_sanity[_v2].json. DOORBELL_BENCH=v2 for v2."""
import sys, hashlib, json, multiprocessing as mp
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E

from doorbell.benchver import BENCH as B, V2, VERSION
STREAMS = ("val_long", "test") if V2 else ("val", "test")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def feats(path):
    x, sr = sf.read(path, dtype="float64")
    e = np.convolve(x ** 2, np.ones(6400) / 6400, "valid")[::1600]  # 400 ms, hop 100 ms
    fd = 10 * np.log10(e + 1e-12)
    rms = 10 * np.log10(np.mean(x ** 2) + 1e-12)
    pk = 20 * np.log10(np.abs(x).max() + 1e-9)
    X = np.abs(np.fft.rfft(x[: 16000 * 10])) ** 2
    cen = float((np.fft.rfftfreq(len(x[:160000]), 1 / sr) * X).sum() / (X.sum() + 1e-12))
    return dict(rms=rms, peak=pk, crest=pk - rms, st_max=fd.max(), st_range=fd.max() - np.median(fd), frac_active=float((fd > fd.max() - 20).mean()), centroid=cen)


def main():
    out = {}
    lines = []
    # ---- checksums
    ck = []
    files = ([B / "positives.csv"] if V2 else []) + sorted(B.glob("*/manifest.csv")) + sorted(B.glob("*/synth_manifest.csv")) + sorted(B.glob("*/stream/*.csv"))
    for p in files: ck.append(f"{sha(p)}  {p.relative_to(B)}")
    audio = sorted(B.glob("*/clips/*.flac")) + sorted(B.glob("*/stream/*.flac")) + sorted(B.glob("*/synth_src/*.flac"))
    with mp.Pool(7) as pool:
        for p, h in zip(audio, pool.map(sha, audio, chunksize=64)): ck.append(f"{h}  {p.relative_to(B)}")
    (B / "CHECKSUMS.txt").write_text("\n".join(ck) + "\n")
    man_sums = {str(p.relative_to(B)): sha(p) for p in files}
    L = [f"# SKUBA-DB-Bench {VERSION}", "", "Frozen benchmark (val + test). v2 build: `scripts/prep_bench_v2.sh` -> `DOORBELL_BENCH=v2 build_bench_clips.py {val,test}` -> `DOORBELL_BENCH=v2 build_bench_stream.py {val_long,test}` -> `DOORBELL_BENCH=v2 bench_report.py`.",
         "Audio lives in the bench dir (gitignored); CHECKSUMS.txt there has sha256 of every manifest/audio file. Test must not be changed; changes = new version.", "",
         "## Manifest checksums (sha256)", "", "```", *[f"{v}  {k}" for k, v in man_sums.items()], "```", ""]
    # ---- clip stats + loudness baselines
    for split in ("val", "test"):
        m = pd.read_csv(B / split / "manifest.csv")
        with mp.Pool(7) as pool:
            F = pd.DataFrame(pool.map(feats, [str(B / split / "clips" / f"{i}.flac") for i in m.item_id], chunksize=32))
        m = pd.concat([m, F], axis=1)
        m.to_csv(B / split / "manifest_with_features.csv", index=False)
        L += [f"## Clip benchmark: {split}", "", f"Items: {len(m)} (pos {int(m.label.sum())}, neg {int((1-m.label).sum())}); each item 10 s, 16 kHz mono FLAC.", "",
              "Positives per condition x source:", "", pd.crosstab(m[m.label == 1].condition, m[m.label == 1].role).to_markdown(), "",
              "Negatives per condition x role:", "", pd.crosstab(m[m.label == 0].condition, m[m.label == 0].role).to_markdown(), "",
              "Positive items per source corpus: " + json.dumps(m[m.label == 1].source_corpus.value_counts().to_dict()), "",
              "Positive source clips (distinct): " + json.dumps(m[m.label == 1].groupby("source_corpus").source_path.nunique().to_dict()), "",
              "Background types: " + json.dumps(m.bg_type.value_counts().to_dict()), ""]
        pos = m[(m.label == 1)]
        h, _ = np.histogram(pos.snr_db.clip(-10, 45), bins=[-10, -2.5, 2.5, 7.5, 12.5, 22.5, 45.1])
        L += ["Mix-derived SNR (dB, active-region power, from stems before loudness normalisation) of positives; bins (-10,-2.5,2.5,7.5,12.5,22.5,45]: " + str(h.tolist()), ""]
        res = {}
        for f in ["rms", "peak", "crest", "st_max", "st_range", "frac_active", "centroid", "pre_norm_dbfs", "src_active_s"]:
            d = m.dropna(subset=[f]); 
            a = E.auroc(d[d.label == 1][f].values, d[d.label == 0][f].values)
            res[f] = a
        # per-condition AUROC for the loudness features (post-norm rms, st_max)
        pc = {}
        for c in sorted(set(m.condition) - {"bgonly"}):
            d = m[(m.condition == c)]
            pc[c] = {f: round(E.auroc(d[d.label == 1][f].values, d[d.label == 0][f].values), 3) for f in ["rms", "st_max", "pre_norm_dbfs"]}
        out[split] = dict(auroc_single_feature=res, per_condition=pc)
        L += ["Single-feature AUROC (positive vs ALL negatives; 0.5 = no information):", "",
              pd.Series(res).round(3).to_frame("AUROC").T.to_markdown(), "",
              "Per-condition AUROC of loudness features (rms = final clip RMS dBFS (post-normalisation); st_max = max 400 ms loudness; pre_norm_dbfs = RMS before normalisation, NOT available to a model):", "",
              pd.DataFrame(pc).T.to_markdown(), "",
              "Loudness (final clip RMS dBFS) mean/std per label: " + json.dumps(m.groupby("label").rms.agg(["mean", "std"]).round(2).to_dict()), ""]
    json.dump(out, open(ROOT / ("results/benchmark/bench_sanity_v2.json" if V2 else "results/benchmark/bench_sanity_v1.json"), "w"), indent=1)
    # ---- stream stats
    for split in STREAMS:
        ev = pd.read_csv(B / split / "stream/events.csv"); ds = pd.read_csv(B / split / "stream/distractors.csv"); sc = pd.read_csv(B / split / "stream/scenes.csv")
        nch = len(list((B / split / "stream").glob("chunk_*.flac")))
        L += [f"## Stream benchmark: {split}", "", f"{nch * 10} min = {nch / 6:.1f} h in {nch} chunks; {len(ev)} doorbell events, {len(ds)} distractors, {len(sc)} scenes.", "",
              "Events by condition: " + json.dumps(ev.condition.value_counts().to_dict()), "",
              "Events by source type: " + json.dumps(ev.source.str.split(":").str[0].value_counts().to_dict()), "",
              "Events by label_quality: " + json.dumps(ev.label_quality.value_counts().to_dict() if "label_quality" in ev else {}) + f"; distinct positive sources {ev.source.nunique()}; events per source median {ev.source.value_counts().median():.0f}, max {ev.source.value_counts().max()}", "",
              "Event SNR histogram (bins -5,0,5,10,15,20): " + str(np.histogram(ev.snr_db, bins=[-5, 0, 5, 10, 15, 20.01])[0].tolist()), "",
              "Event duration (s) active region: median %.1f, max %.1f" % ((ev.offset_s - ev.onset_s).median(), (ev.offset_s - ev.onset_s).max()), "",
              "Distractors by role: " + json.dumps(ds.role.value_counts().to_dict()) + f"; per hour: {len(ds) / (nch / 6):.1f}", "",
              "Scenes (count): " + json.dumps(sc.kind.value_counts().to_dict()) + "; share of time by kind: " + json.dumps((sc.groupby("kind").dur_s.sum() / sc.dur_s.sum()).round(3).to_dict()), ""]
    (ROOT / f"results/bench_{VERSION}_generated.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
