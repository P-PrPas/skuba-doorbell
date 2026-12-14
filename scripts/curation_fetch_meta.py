#!/usr/bin/env python
"""Fetch Freesound metadata (name, tags, description, username) for every FSD50K doorbell positive and every Freesound-harvest positive.
Output: data/raw/freesound/meta/curation_meta.csv (id, name, tags, description, username, found). Ids not returned by the API are found=False.
The API key is only sent as the Authorization header (src/doorbell/freesound_api.Client) and is never printed."""
import sys, re, json
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell.freesound_api import Client
import os; os.chdir(ROOT)
a = pd.read_csv("data/splits/split_assignment.csv", low_memory=False)
fsd = a[(a.role == "doorbell") & (a.corpus == "fsd50k")].path.map(lambda p: int(Path(p).stem)).tolist()
hv = pd.read_csv("data/raw/freesound/freesound_doorbells.csv").id.tolist()
ex = pd.read_csv("data/raw/freesound/freesound_excluded_possible_hardnegs.csv").id.tolist()
ids = sorted(set(fsd) | set(hv) | set(ex)); print(len(ids), "ids")
c = Client(); rows = {}
for i in range(0, len(ids), 40):
    b = ids[i:i + 40]
    r = c.search(filt="id:(" + " OR ".join(map(str, b)) + ")", page_size=100)
    for x in r["results"]:
        rows[x["id"]] = dict(id=x["id"], name=x.get("name"), tags="|".join(x.get("tags", [])), description=re.sub(r"\s+", " ", x.get("description") or ""), username=x.get("username"), found=True)
    print(i, len(rows), flush=True)
out = [rows.get(i, dict(id=i, name="", tags="", description="", username="", found=False)) for i in ids]
pd.DataFrame(out).to_csv("data/raw/freesound/meta/curation_meta.csv", index=False)
print("found", sum(r["found"] for r in out), "missing", sum(not r["found"] for r in out))
