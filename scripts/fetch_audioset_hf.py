"""Filter-download AudioSet clips from the HF mirror agkphysics/AudioSet by label.

Step 'scan': read only the label columns of every parquet shard (cheap range reads) -> label index.
Step 'fetch': for shards/row-groups containing target-labelled rows, download only those row groups and
              save the clips as original-rate FLAC + a metadata CSV (ytid, split, labels).
Usage: python scripts/fetch_audioset_hf.py scan|plan|fetch
"""
import io, sys, json, time
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pyarrow.parquet as pq
import pandas as pd
from huggingface_hub import HfFileSystem

REPO = "datasets/agkphysics/AudioSet"
OUT = Path("data/raw/audioset")
SPLITS = {"bal_train": "balanced_train", "eval": "eval", "unbal_train": "unbalanced_train"}
DOOR = {"/m/03wwcy", "/m/07r67yg"}  # Doorbell, Ding-dong
# hard negatives + knock: fetched from bal_train and eval only (unbal is 2.4 TB)
EXTRA = {"/m/0395lw", "/m/03w41f", "/m/027m70_", "/m/0gy1t2s", "/m/0f8s22", "/m/026fgl", "/m/0150b9",
         "/m/0239kh", "/m/016622", "/m/0dwtp", "/m/0dwt5", "/m/0dwsp", "/m/0j45pbj", "/m/0mbct",
         "/m/07pp8cl", "/m/01hnzm", "/m/07pp_mv", "/m/046dlr", "/m/030rvx", "/m/01y3hg", "/m/0c3f7m",
         "/m/02fs_r", "/m/07qwdck", "/m/07phxs1", "/m/0fx9l", "/m/07r4wb8", "/m/02dgv", "/m/02y_763",
         "/m/07qfgpx", "/m/01sb50", "/m/02rhddq", "/m/0l156b", "/m/02mfyn"}
fs = HfFileSystem()

def shards(split):
    return sorted(x["name"] for x in fs.ls(f"{REPO}/data/{split}", detail=True))

CACHE = OUT / "scan_cache"

def scan_one(path):
    cp = CACHE / (path.split("/")[-2] + "_" + path.split("/")[-1] + ".pkl")
    if cp.exists():
        return pd.read_pickle(cp)
    for attempt in range(6):
        try:
            f = pq.ParquetFile(fs.open(path, cache_type="none"))  # exact range reads, no readahead of audio bytes
            t = f.read(columns=["video_id", "labels"])
            break
        except Exception as e:
            print("retry", path, repr(e)[:100], flush=True)
            import time; time.sleep(3 * (attempt + 1))
    else:
        raise RuntimeError(path)
    ids, labs = t.column("video_id").to_pylist(), t.column("labels").to_pylist()
    rgs = []
    for g in range(f.metadata.num_row_groups):
        rgs += [g] * f.metadata.row_group(g).num_rows
    r = [(path.split("/")[-2], path, i, "|".join(l), rgs[k], k) for k, (i, l) in enumerate(zip(ids, labs))]
    df = pd.DataFrame(r, columns=["split", "shard", "ytid", "labels", "rg", "row"])
    df.to_pickle(cp)
    return df

def scan():
    CACHE.mkdir(exist_ok=True)
    ps = [p for sp in SPLITS for p in shards(sp)]
    dfs = []
    with ThreadPoolExecutor(16) as ex:
        for i, r in enumerate(ex.map(scan_one, ps)):
            dfs.append(r)
            if i % 20 == 0: print(i, "/", len(ps), "shards", flush=True)
    pd.concat(dfs, ignore_index=True).to_parquet(OUT / "label_index.parquet")

def target_mids():
    """Doorbell/Ding-dong always; hard negatives + knock (configs/label_roles.yaml) + EXTRA, bal_train/eval only."""
    import yaml
    cfg = yaml.safe_load(Path("configs/label_roles.yaml").read_text())
    return set(cfg["doorbell"]), set(cfg["hard_negative"]) | set(cfg["knock"]) | EXTRA

def targets(df):
    door_m, extra_m = target_mids()
    ls = df["labels"].str.split("|")
    door = ls.map(lambda l: bool(door_m & set(l)))
    extra = ls.map(lambda l: bool(extra_m & set(l)))
    sel = door | (extra & df["split"].isin(["bal_train", "eval"]))
    return df[sel]

def plan():
    df = pd.read_parquet(OUT / "label_index.parquet")
    t = targets(df)
    print("rows selected", len(t), t.groupby("split").size().to_dict())
    rg = t.groupby(["split", "shard", "rg"]).size().reset_index()
    print("row groups to fetch", rg.groupby("split").size().to_dict(), "(~130MB each for unbal)")
    ls = df["labels"].str.split("|")
    for sp in SPLITS:
        s = df["split"] == sp
        print(sp, "doorbell", ls[s].map(lambda l: "/m/03wwcy" in l).sum(),
              "dingdong", ls[s].map(lambda l: "/m/07r67yg" in l).sum())

def fpath(split, ytid):
    return OUT / "audio" / split / f"{ytid}.flac"

def fetch_shard(args):
    """Memory-safe: exact range reads (no read-ahead), one row group at a time, freed right after use."""
    shard, rgs_rows, todo = args   # todo: {(rg,row): (split,ytid)} still missing
    sp = shard.split("/")[-2]
    (OUT / "audio" / sp).mkdir(parents=True, exist_ok=True)
    for attempt in range(6):
        try:
            with fs.open(shard, cache_type="none") as fh:
                f = pq.ParquetFile(fh)
                starts = np.cumsum([0] + [f.metadata.row_group(i).num_rows for i in range(f.metadata.num_row_groups)])
                for g, rows in rgs_rows.items():
                    need = [r for r in rows if r in todo]
                    if not need:
                        continue
                    t = f.read_row_group(g, columns=["video_id", "audio"], use_threads=False)
                    vid, aud = t.column("video_id"), t.column("audio")
                    for r in need:
                        k = r - starts[g]
                        ytid = vid[k].as_py()
                        b = aud[k].as_py()["bytes"]
                        tmp = fpath(sp, ytid).with_suffix(".tmp")
                        tmp.write_bytes(b)
                        tmp.rename(fpath(sp, ytid))
                        del b
                    del t, vid, aud
            return len(todo)
        except Exception as e:
            print("retry", shard, repr(e)[:100], flush=True)
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(shard)

def write_meta(t):
    names = dict(pd.read_csv(OUT / "class_labels_indices.csv")[["mid", "display_name"]].values)
    m = t[[fpath(s, y).exists() for s, y in zip(t["split"], t["ytid"])]]
    m = m.assign(file=[f"audio/{s}/{y}.flac" for s, y in zip(m["split"], m["ytid"])],
                 human_labels=m["labels"].map(lambda l: "|".join(names.get(x, x) for x in l.split("|"))))
    m[["split", "ytid", "file", "labels", "human_labels"]].to_csv(OUT / "audioset_meta.csv", index=False)
    return len(m)

def fetch(workers=2):
    df = pd.read_parquet(OUT / "label_index.parquet")
    t = targets(df).drop_duplicates(["split", "ytid"])
    print("targets", len(t), t.groupby("split").size().to_dict(), flush=True)
    jobs = {}
    for r in t.itertuples():
        if fpath(r.split, r.ytid).exists():
            continue
        j = jobs.setdefault(r.shard, ({}, {}))
        j[0].setdefault(r.rg, []).append(r.row)
        j[1][r.row] = (r.split, r.ytid)
    args = [(sh, j[0], j[1]) for sh, j in jobs.items()]
    print("shards with missing clips:", len(args), flush=True)
    done = 0
    with ThreadPoolExecutor(workers) as ex:
        for _ in ex.map(fetch_shard, args):
            done += 1
            if done % 10 == 0:
                print(done, "/", len(args), "shards;", write_meta(t), "clips on disk", flush=True)
    print("final clips:", write_meta(t), flush=True)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    {"scan": scan, "plan": plan, "fetch": fetch}[sys.argv[1]]()
