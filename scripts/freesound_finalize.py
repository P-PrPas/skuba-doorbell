"""Assemble final CSVs, attribution and harvest report from candidates/selection/scores/dupcheck."""
import pandas as pd, numpy as np, yaml
D = "data/raw/freesound"
R = yaml.safe_load(open("configs/freesound_rules.yaml"))
sel = pd.read_csv(f"{D}/selection.csv").fillna({"tags": "", "name": "", "description": ""})
sc = pd.read_csv(f"{D}/scores.csv"); dup = pd.read_csv(f"{D}/dupcheck.csv")
import os
sel = sel[sel.id.map(lambda i: os.path.exists(f"{D}/flac/{i}.flac"))]
df = sel.merge(sc, on="id", how="left").merge(dup[["id", "max_sim"]], on="id", how="left")
df["uploader"] = df.username; df["source_group"] = df.username
df["license_short"] = df.license.map(lambda l: "CC0" if "zero" in l.lower() else "CC-BY")
df["path"] = df.id.map(lambda i: f"{D}/flac/{i}.flac")
df["attribution"] = df.apply(lambda r: f'"{r["name"]}" by {r.username}, https://freesound.org/s/{r.id}/, {r.license}' if r.license_short == "CC-BY" else "", axis=1)
df["class"] = df.category
df["dup_drop"] = (df.group == "doorbell") & (df.max_sim >= 0.90)
def tq(r):
    if r.group != "doorbell": return ""
    if r["class"] == "doorbell_maybe": return "low"
    return "high" if (r.score >= R["train_quality"]["high_score"] or re_db(r["name"])) else "medium"
import re
re_db = lambda n: bool(re.search(r"door[\s_-]?bell", n, re.I))
df["train_quality"] = df.apply(tq, axis=1)
cols = ["id", "path", "uploader", "source_group", "license_short", "license", "attribution", "class", "score", "p_doorbell", "p_dingdong", "top_class", "train_quality", "duration", "max_sim", "name", "tags", "queries", "preview"]
pos = df[(df.group == "doorbell")]
k = pos[~pos.dup_drop].copy()
n = k.groupby("uploader").id.transform("count"); k["weight"] = np.minimum(1.0, R["per_uploader_weight_cap"] / n); k["split"] = "train"
k[cols + ["weight", "split"]].to_csv(f"{D}/freesound_doorbells.csv", index=False)
pos[pos.dup_drop][cols].to_csv(f"{D}/freesound_doorbells_dropped_dup.csv", index=False)
neg = df[df.group == "hard_negative"].copy()
neg["ambiguous"] = neg["class"] == "elevator_ambiguous"
n = neg.groupby("uploader").id.transform("count"); neg["weight"] = np.minimum(1.0, R["per_uploader_weight_cap"] / n); neg["split"] = "train"
neg[[c for c in cols if c != "train_quality"] + ["ambiguous", "weight", "split"]].to_csv(f"{D}/freesound_hardnegs.csv", index=False)
ex = pd.read_csv(f"{D}/candidates_pos.csv"); ex = ex[(ex.status == "ok") & (ex.cls == "exclude")]
ex.to_csv(f"{D}/freesound_excluded_possible_hardnegs.csv", index=False)

# attribution
by = pd.concat([k, neg]); by = by[by.license_short == "CC-BY"].sort_values("id")
with open("results/benchmark/freesound_attribution.md", "w") as f:
    f.write("# Freesound attribution (CC-BY items used for training)\n\nCC0 items need no attribution and are not listed. Preview-quality MP3s were downscaled to 16 kHz mono FLAC (a modification). Licence URL as returned by the Freesound API.\n\n")
    for r in by.itertuples():
        f.write(f'- "{r.name}" by {r.uploader}, https://freesound.org/s/{r.id}/, {r.license} ({"doorbell" if r.group=="doorbell" else "hard negative: "+r.category})\n')

# report
q = lambda s: s.quantile([.1, .25, .5, .75, .9]).round(3).tolist()
L = ["# Freesound harvest (training data only)\n", "Scripts: `scripts/freesound_{search,candidates,download,score,dupcheck,finalize}.py`, rules `configs/freesound_rules.yaml`. Data under `data/raw/freesound/` (gitignored). Everything harvested is assigned to **train only**; benchmark v2 untouched.\n"]
c = {m: pd.read_csv(f"{D}/candidates_{m}.csv") for m in ["pos", "neg"]}
for m, nm in [("pos", "Doorbell queries"), ("neg", "Hard-negative queries")]:
    d = c[m]; L += [f"\n## Leakage and filter funnel: {nm}\n", f"unique ids returned (CC0/CC-BY, <=30 s): {len(d)}\n", d.status.value_counts().rename_axis("status").reset_index(name="n").to_markdown(index=False) + "\n"]
L.append(f"\nNear-duplicate fingerprint (>=0.90) vs v2 val+test positive sources ({'116'} refs): dropped {int(pos.dup_drop.sum())} of {len(pos)} downloaded doorbell candidates (>=0.95: {(pos.max_sim>=0.95).sum()}; >=0.80: {(pos.max_sim>=0.80).sum()}). Note: two reference clips attract most matches; see below.\n")
vc = pos[pos.dup_drop].merge(dup[["id", "best_match"]], on="id").best_match.value_counts().head(5)
L.append("Top matched references: " + "; ".join(f"`{a}` x{b}" for a, b in vc.items()) + ". Top uploaders among dropped: " + ", ".join(f"{a} x{b}" for a, b in pos[pos.dup_drop].uploader.value_counts().head(5).items()) + ". Dropped list kept in `freesound_doorbells_dropped_dup.csv` (with max_sim) in case the lead wants a stricter threshold.\n")
L.append("\n## Per query (unique ids hit / after leakage+license filters / kept in final doorbell CSV)\n")
rows = []
kid = set(k.id)
for qq in sorted({x for s in c["pos"].queries for x in s.split("|")}):
    m = c["pos"][c["pos"].queries.str.split("|").map(lambda l: qq in l)]
    rows.append((qq, len(m), int((m.status == "ok").sum()), int(m.id.isin(kid).sum())))
L.append(pd.DataFrame(rows, columns=["query", "hits", "after_filters", "kept_final"]).to_markdown(index=False) + "\n")
L.append("\n## Final doorbell set (train)\n")
L.append(f"clips: {len(k)}; minutes: {k.duration.sum()/60:.1f}; unique uploaders: {k.uploader.nunique()}\n")
L.append(pd.crosstab(k["class"], k.license_short, margins=True).to_markdown() + "\n")
L.append("\nper train_quality (high = confident and (score>=0.10 or 'doorbell' in name); medium = other confident; low = maybe):\n")
L.append(pd.crosstab(k.train_quality, k.license_short, margins=True).to_markdown() + "\n")
L.append("\n## PANNs CNN14 zero-shot score (max of Doorbell/Ding-dong over 2 s windows)\n")
rows = []
for nm, s in [("confident", k[k["class"] == "doorbell_confident"].score), ("maybe", k[k["class"] == "doorbell_maybe"].score), ("hard negatives", neg.score)]:
    rows.append((nm, len(s), *q(s), round(float((s >= .1).mean()), 3), round(float((s >= .5).mean()), 3)))
L.append(pd.DataFrame(rows, columns=["group", "n", "p10", "p25", "median", "p75", "p90", "frac>=0.1", "frac>=0.5"]).to_markdown(index=False) + "\n")
L.append("\nScores are for training-side sanity only; no clip was dropped on score.\n")
t = neg.groupby("class").agg(n=("id", "count"), median_score=("score", "median"), frac_ge_0_5=("score", lambda s: (s >= .5).mean()), uploaders=("uploader", "nunique")).round(3).reset_index()
L.append("\n## Hard negatives (train only)\n")
L.append(f"clips: {len(neg)}; minutes: {neg.duration.sum()/60:.1f}; unique uploaders: {neg.uploader.nunique()}; licences: {neg.license_short.value_counts().to_dict()}. `elevator_ambiguous` clips are flagged `ambiguous=True` in the CSV. Capped at <=40 clips per uploader and {R['hard_negative_cap_total']} total (random with seed 0, round-robin over categories).\n\n")
L.append(t.to_markdown(index=False) + "\n")
L.append("\n## Uploaders (doorbell set): 15 largest\n")
u = k.groupby("uploader").agg(n=("id", "count"), minutes=("duration", lambda s: round(s.sum() / 60, 1)), weight=("weight", "first")).sort_values("n", ascending=False).head(15).reset_index()
L.append(u.to_markdown(index=False) + "\n\nTraining weight per clip = min(1, 40 / n_uploader_clips), column `weight` in the CSV.\n")
L.append("\nTotals (doorbell + hard negatives): " + f"{(k.duration.sum()+neg.duration.sum())/60:.1f} minutes, {pd.concat([k.uploader, neg.uploader]).nunique()} unique uploaders, CC-BY attributions: {len(by)}.\n")
L.append(f"\nOther excluded doorbell-query hits kept as possible hard negatives (not downloaded): {len(ex)} in `freesound_excluded_possible_hardnegs.csv`, by reason: {ex.reason.value_counts().to_dict()}.\n")
open("results/benchmark/freesound_harvest.md", "w").write("\n".join(L))
print("\n".join(L))
