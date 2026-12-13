"""Download hq mp3 previews (<=4 concurrent) for selected candidates and convert to 16 kHz mono FLAC.
Selection: pos candidates status ok & cls in {doorbell_confident, doorbell_maybe}; neg: capped balanced sample. Writes data/raw/freesound/selection.csv"""
import os, re, subprocess, sys, time, random
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, requests, yaml
R = yaml.safe_load(open("configs/freesound_rules.yaml"))
D = "data/raw/freesound"
os.makedirs(f"{D}/audio", exist_ok=True); os.makedirs(f"{D}/flac", exist_ok=True)

pos = pd.read_csv(f"{D}/candidates_pos.csv"); pos = pos[(pos.status == "ok") & pos.cls.isin(["doorbell_confident", "doorbell_maybe"])].copy()
pos["group"] = "doorbell"; pos["category"] = pos.cls
neg = pd.read_csv(f"{D}/candidates_neg.csv").fillna({"tags": "", "name": "", "description": ""}); neg = neg[neg.status == "ok"].copy()
neg = neg[~neg.id.isin(pd.read_csv(f"{D}/candidates_pos.csv").id)]       # anything seen in a doorbell query stays out of the neg pool
DBRX = re.compile(R["doorbell_terms"], re.I)
neg = neg[~(neg.name + " " + neg.tags.str.replace("|", " ")).map(lambda s: bool(DBRX.search(s)))]
cmap = R["hard_negative_categories"]
def cat(qs):
    qs = qs.split("|")
    for q in qs:
        if cmap.get(q) == "elevator_ambiguous": return "elevator_ambiguous"
    for q in qs:
        if q in cmap: return cmap[q]
neg["category"] = neg.queries.map(cat); neg["group"] = "hard_negative"
rng = random.Random(0)
neg = neg.sample(frac=1, random_state=0)
cap = R["hard_negative_cap_total"]; per_up = R["per_uploader_weight_cap"]
picked, upc, bycat = [], {}, {c: [] for c in neg.category.unique()}
for _, r in neg.iterrows(): bycat[r.category].append(r)
while len(picked) < cap and any(bycat.values()):
    for c in list(bycat):
        while bycat[c]:
            r = bycat[c].pop()
            if upc.get(r.username, 0) < per_up:
                upc[r.username] = upc.get(r.username, 0) + 1; picked.append(r); break
        if len(picked) >= cap: break
neg = pd.DataFrame(picked)
sel = pd.concat([pos, neg], ignore_index=True)
sel.to_csv(f"{D}/selection.csv", index=False)
print(sel.groupby(["group", "category"]).size().to_string())

def get(r):
    mp3, fl = f"{D}/audio/{r.id}.mp3", f"{D}/flac/{r.id}.flac"
    if os.path.exists(fl): return r.id, "cached"
    try:
        if not os.path.exists(mp3):
            for a in range(4):
                x = requests.get(r.preview, timeout=60)
                if x.status_code == 200: open(mp3, "wb").write(x.content); break
                time.sleep(5 * (a + 1))
            else: return r.id, f"http{x.status_code}"
        p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", "16000", "-c:a", "flac", fl], capture_output=True)
        return r.id, "ok" if p.returncode == 0 else "ffmpeg_fail"
    except Exception as e:
        return r.id, "err:" + type(e).__name__
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(get, [r for r in sel.itertuples()]))
pd.DataFrame(res, columns=["id", "dl"]).to_csv(f"{D}/download_status.csv", index=False)
print(pd.Series([s for _, s in res]).value_counts())
