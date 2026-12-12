"""Build data/inventory/*.csv (one row per audio file) + SUMMARY.md from data/raw/.

Columns: corpus, path (relative to repo root), duration_s, orig_sr, channels, labels (raw), mids,
         source_group, original_split, role, extra.
Run:  .venv/bin/python scripts/build_inventory.py
"""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from doorbell.audio_io import probe
from doorbell.roles import ROOT, load_config, role_from_mids

RAW = ROOT / "data" / "raw"
INV = ROOT / "data" / "inventory"
COLS = ["corpus", "path", "duration_s", "orig_sr", "channels", "labels", "mids",
        "source_group", "original_split", "role", "extra"]


def add_audio_info(rows):
    def f(r):
        try:
            r["duration_s"], r["orig_sr"], r["channels"] = probe(ROOT / r["path"])
        except Exception as e:  # unreadable file: keep row, flag it
            r["duration_s"], r["orig_sr"], r["channels"] = None, None, None
            r["extra"] = f"PROBE_FAIL:{e}"
        return r
    with ThreadPoolExecutor(16) as ex:
        out = list(tqdm(ex.map(f, rows), total=len(rows), desc="probe", leave=False, disable=not sys.stderr.isatty()))
    df = pd.DataFrame(out)
    for c in COLS:
        if c not in df: df[c] = ""
    return df[COLS]


def rel(p):
    return str(Path(p).relative_to(ROOT))


# ---------------------------------------------------------------- FSD50K
def fsd50k():
    base = RAW / "fsd50k"
    gt = base / "gt" / "FSD50K.ground_truth"
    meta = base / "meta"
    rows = []
    for split_file, audio_dir, info_json in [("dev.csv", "FSD50K.dev_audio", "FSD50K.dev_audio"),
                                             ("eval.csv", "FSD50K.eval_audio", "FSD50K.eval_audio")]:
        df = pd.read_csv(gt / split_file, dtype=str)
        infos = {}
        for jp in meta.rglob("*clips_info*.json"):
            if ("dev" in jp.name) == (split_file == "dev.csv"):
                infos = json.loads(jp.read_text())
        for r in df.itertuples():
            info = infos.get(r.fname, {})
            sp = ("dev_" + r.split) if split_file == "dev.csv" else "eval"
            mids = r.mids.split(",")
            rows.append(dict(corpus="fsd50k", path=f"data/raw/fsd50k/{audio_dir}/{r.fname}.wav",
                             labels=r.labels, mids=r.mids,
                             source_group=str(info.get("uploader", "UNKNOWN_" + r.fname)),
                             original_split=sp, role=role_from_mids(mids),
                             extra=json.dumps({"license": info.get("license", ""), "title": info.get("title", "")[:80]})))
    return add_audio_info(rows)


# ---------------------------------------------------------------- ESC-50
def esc50():
    cfg = load_config()["esc50"]
    base = RAW / "esc50" / "ESC-50-master"
    m = pd.read_csv(base / "meta" / "esc50.csv")
    rows = [dict(corpus="esc50", path=rel(base / "audio" / r.filename), labels=r.category, mids="",
                 source_group=f"esc50_fs{r.src_file}", original_split=f"fold{r.fold}",
                 role=cfg.get(r.category, "general_negative"), extra="")
            for r in m.itertuples()]
    return add_audio_info(rows)


# ---------------------------------------------------------------- MUSAN
def musan():
    cfg = load_config()["musan"]
    base = RAW / "musan" / "musan"
    rows = []
    for sub in ["speech", "music", "noise"]:
        for p in sorted((base / sub).rglob("*.wav")):
            parts = p.relative_to(base).parts  # speech/librivox/xxx.wav
            rows.append(dict(corpus="musan", path=rel(p), labels="/".join(parts[:-1]), mids="",
                             source_group=f"musan/{'/'.join(parts[:-1])}/{p.stem}", original_split="",
                             role=cfg[sub], extra=""))
    return add_audio_info(rows)


# ---------------------------------------------------------------- RIRS_NOISES
def rirs_noises():
    """Rooms come from the official rir_list/noise_list files (room-id / room-linkage)."""
    base = RAW / "rirs_noises" / "RIRS_NOISES"
    rows = []
    rx = re.compile(r"--room-id (\S+) (\S+\.wav)|--room-linkage (\S+) (\S+\.wav)")
    lists = [("real_rirs_isotropic_noises/rir_list", "rir", "real_rir"),
             ("real_rirs_isotropic_noises/noise_list", "noise_bg", "isotropic_noise"),
             ("simulated_rirs/smallroom/rir_list", "rir", "sim_rir_small"),
             ("simulated_rirs/mediumroom/rir_list", "rir", "sim_rir_medium"),
             ("simulated_rirs/largeroom/rir_list", "rir", "sim_rir_large")]
    for lst, role, lab in lists:
        for line in (base / lst).read_text().splitlines():
            m = rx.search(line)
            room, f = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            rows.append(dict(corpus="rirs_noises", path=f"data/raw/rirs_noises/{f}", labels=lab, mids="",
                             source_group=f"rirroom/{room}", original_split=lst.split("/")[0], role=role,
                             extra=""))
    for p in sorted((base / "pointsource_noises").glob("*.wav")):
        # NOTE: these are re-cuts of MUSAN free-sound noises -> same underlying material as musan/noise
        rows.append(dict(corpus="rirs_noises", path=rel(p), labels="pointsource_noise_(MUSAN freesound)", mids="",
                         source_group=f"rirnoise/{p.stem}", original_split="pointsource_noises", role="noise_bg",
                         extra="overlaps_musan_freesound"))
    return add_audio_info(rows)


# ---------------------------------------------------------------- DEMAND
def demand():
    base = RAW / "demand" / "ex"
    rows = [dict(corpus="demand", path=rel(p), labels=p.parent.name, mids="",
                 source_group=f"demand/{p.parent.name}/{p.stem}", original_split="",
                 role="noise_bg", extra="") for p in sorted(base.rglob("*.wav"))]
    return add_audio_info(rows)


# ---------------------------------------------------------------- AudioSet (HF mirror)
def audioset():
    base = RAW / "audioset"
    meta_p = base / "audioset_meta.csv"
    if not meta_p.exists():
        return None
    m = pd.read_csv(meta_p, dtype=str).fillna("")
    # dedupe in case a clip is in several splits (keep first, record all)
    # label names from the ontology mids
    rows = []
    for r in m.itertuples():
        mids = r.labels.split("|")
        rows.append(dict(corpus="audioset", path=f"data/raw/audioset/{r.file}", labels=r.human_labels,
                         mids=",".join(mids), source_group=r.ytid, original_split=r.split,
                         role=role_from_mids(mids), extra=""))
    return add_audio_info(rows)


BUILDERS = {"fsd50k": fsd50k, "esc50": esc50, "musan": musan, "rirs_noises": rirs_noises,
            "demand": demand, "audioset": audioset}


def main():
    INV.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or list(BUILDERS)
    for n in names:
        try:
            df = BUILDERS[n]()
        except FileNotFoundError as e:
            print(f"[skip] {n}: {e}"); continue
        if df is None:
            print(f"[skip] {n}: no data"); continue
        df.to_csv(INV / f"{n}.csv", index=False)
        print(f"[ok] {n}: {len(df)} files, {df.duration_s.sum()/3600:.2f} h")
    from summarize_inventory import write_summary
    write_summary(INV)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main()
