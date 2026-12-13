"""Build candidate table from raw search JSONL: dedupe, license, leakage removal, classify. Writes data/raw/freesound/candidates_{pos,neg}.csv"""
import sys, json, re, glob, os
import pandas as pd, yaml
R = yaml.safe_load(open("configs/freesound_rules.yaml"))
rx = lambda k: re.compile(R[k], re.I)
DB, DESC, WEAK, KN, ML, NB = (rx(k) for k in ["doorbell_terms", "doorbell_desc_terms", "door_weak_name_tags", "knock_slam_terms", "music_loop_terms", "nondoor_bell_terms"])

def lic_ok(l):
    l = l.lower()
    return "publicdomain/zero" in l or "licenses/by/" in l
def lic_short(l):
    return "CC0" if "zero" in l.lower() else "CC-BY"

def load(mode):
    rows = {}
    for l in open(f"data/raw/freesound/meta/search_{mode}.jsonl"):
        d = json.loads(l)
        for r in d["results"]:
            e = rows.setdefault(r["id"], {**{k: r[k] for k in ["id", "name", "username", "license", "duration", "samplerate", "avg_rating", "num_downloads", "type"]},
                                          "tags": "|".join(r["tags"]), "description": (r.get("description") or "").replace("\n", " ")[:500],
                                          "preview": r["previews"].get("preview-hq-mp3", ""), "queries": set()})
            e["queries"].add(d["query"])
    df = pd.DataFrame(rows.values())
    df["queries"] = df.queries.map(lambda s: "|".join(sorted(s)))
    return df

def classify_pos(r):
    nt = f"{r['name']} {r['tags'].replace('|', ' ')}"
    strong = bool(DB.search(nt)); knock = bool(KN.search(nt)); music = bool(ML.search(nt))
    d = r["duration"]
    if not strong:
        if knock: return "exclude", "knock_slam_openclose_only"
        if music: return "exclude", "music_loop"
        if NB.search(nt) and not DESC.search(r["description"]): return "exclude", "non_door_bell"
        if DESC.search(r["description"]) or (WEAK.search(nt) and re.search(r"(bell|chime|buzz|ring|ding)", nt, re.I)):
            return "doorbell_maybe", "weak_door_context"
        return "exclude", "no_door_context"
    if knock: return "doorbell_maybe", "doorbell+knock/slam_term"
    if music: return "doorbell_maybe", "doorbell+music_loop_term"
    if not (R["confident_duration_s"][0] <= d <= R["confident_duration_s"][1]): return "doorbell_maybe", "duration_out_of_confident_range"
    return "doorbell_confident", "ok"

def fsd_ids():
    s = set()
    for f in ["data/inventory/fsd50k.csv"]:
        for p in pd.read_csv(f, usecols=["path"], low_memory=False).path:
            s.add(int(os.path.basename(p).split(".")[0]))
    return s

def leak_sets():
    sa = pd.read_csv("data/splits/split_assignment.csv", usecols=["corpus", "source_group", "split"], low_memory=False)
    f = sa[sa.corpus == "fsd50k"]
    return {str(u).lower() for u in f[f.split.isin(["val", "test"])].source_group.dropna()}

if __name__ == "__main__":
    ids = fsd_ids(); ups = leak_sets()
    print("fsd ids", len(ids), "val/test uploaders", len(ups))
    for mode in ["pos", "neg"]:
        df = load(mode)
        df["lic"] = df.license.map(lambda l: lic_short(l) if lic_ok(l) else "other")
        df["status"] = "ok"
        df.loc[df.lic == "other", "status"] = "drop_license"
        df.loc[(df.status == "ok") & (df.duration > R["max_duration_s"]), "status"] = "drop_duration"
        df.loc[(df.status == "ok") & df.id.isin(ids), "status"] = "drop_fsd50k_id"
        df.loc[(df.status == "ok") & df.username.str.lower().isin(ups), "status"] = "drop_uploader_valtest"
        if mode == "pos":
            c = df.apply(classify_pos, axis=1, result_type="expand"); df["cls"], df["reason"] = c[0], c[1]
        df.to_csv(f"data/raw/freesound/candidates_{mode}.csv", index=False)
        print(mode, len(df)); print(df.status.value_counts().to_string())
        if mode == "pos": print(df[df.status == "ok"].cls.value_counts().to_string()); print(df[df.status == "ok"].reason.value_counts().to_string())
