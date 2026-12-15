"""Summarize data/inventory/*.csv -> SUMMARY.md (imported by build_inventory.py; also runnable)."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from doorbell.roles import load_config

POS_ROLES = ["doorbell"]


def _tbl(df, floatfmt=None):
    return df.to_markdown(floatfmt=floatfmt) if hasattr(df, "to_markdown") else df.to_string()


def write_summary(inv_dir=ROOT / "data" / "inventory"):
    inv_dir = Path(inv_dir)
    dfs = [pd.read_csv(p, dtype={"mids": str, "labels": str}, keep_default_na=False,
                       na_values=[""]) for p in sorted(inv_dir.glob("*.csv"))]
    df = pd.concat(dfs, ignore_index=True)
    df["dur_min"] = df.duration_s / 60
    out = ["# Data inventory summary", "", f"Total files: {len(df)}, total hours: {df.duration_s.sum()/3600:.1f}", ""]

    out += ["## Files / minutes by corpus and role", ""]
    g = df.groupby(["corpus", "role"]).agg(files=("path", "size"), minutes=("dur_min", "sum"),
                                           groups=("source_group", "nunique")).round(1)
    out += [g.to_markdown(), ""]

    out += ["## Doorbell clips by corpus and original split", ""]
    d = df[df.role == "doorbell"]
    g = d.groupby(["corpus", "original_split"]).agg(clips=("path", "size"), minutes=("dur_min", "sum"),
                                                    unique_source_groups=("source_group", "nunique"),
                                                    median_dur_s=("duration_s", "median"),
                                                    max_dur_s=("duration_s", "max")).round(2)
    out += [g.to_markdown(), ""]
    out += ["Unique doorbell source groups per corpus: " +
            ", ".join(f"{c}={n}" for c, n in d.groupby("corpus").source_group.nunique().items()), ""]

    out += ["## Hard-negative / knock classes (clip counts; a clip counts once per matching class; "
            "clips that are also doorbells are excluded)", ""]
    cfg = load_config()
    rows = []
    for corpus, c in df[df.role.isin(["hard_negative", "knock"])].groupby("corpus"):
        if corpus == "esc50":
            for lab, n in c.labels.value_counts().items():
                rows.append((corpus, lab, n, c[c.labels == lab].source_group.nunique()))
            continue
        if corpus == "musan":
            continue
        names = {**cfg["hard_negative"], **cfg["knock"]}
        cnt = {}
        for mids, grp in zip(c.mids.fillna(""), c.source_group):
            for m in mids.split(","):
                if m in names:
                    cnt.setdefault(names[m], []).append(grp)
        for k, v in cnt.items():
            rows.append((corpus, k, len(v), len(set(v))))
    hn = pd.DataFrame(rows, columns=["corpus", "class", "clips", "source_groups"])
    if len(hn):
        hn = hn.sort_values(["corpus", "clips"], ascending=[True, False]).set_index(["corpus", "class"])
        out += [hn.to_markdown(), ""]

    out += ["## Backgrounds and RIRs", ""]
    bg = df[df.role.isin(["noise_bg", "speech_bg", "music_bg", "rir"])]
    g = bg.groupby(["corpus", "role"]).agg(files=("path", "size"), hours=("duration_s", lambda s: s.sum() / 3600),
                                           groups=("source_group", "nunique")).round(2)
    out += [g.to_markdown(), ""]

    bad = df[df.duration_s.isna()]
    out += [f"Unreadable/unprobed files: {len(bad)}", ""]
    (inv_dir / "SUMMARY.md").write_text("\n".join(out))
    res = ROOT / "results" / "benchmark"
    res.mkdir(parents=True, exist_ok=True)
    (res / "data_inventory.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    write_summary()
