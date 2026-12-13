"""Search Freesound for doorbell (or hard-negative) queries; append raw JSONL. usage: freesound_search.py {pos|neg}"""
import sys, json, os
sys.path.insert(0, "src")
from doorbell.freesound_api import Client, LICENSES

POS = [("tag", "doorbell"), ("tag", "door-bell"), ("tag", "ding-dong"), ("tag", "dingdong"),
       ("q", "door bell"), ("q", "doorbell chime"), ("q", "door chime"), ("q", "doorbell ring"),
       ("q", "intercom buzzer door"), ("q", "wireless doorbell"), ("q", "electronic doorbell"), ("q", "ding dong bell"),
       ("q", "doorbell"), ("q", "door buzzer"), ("q", "intercom")]
NEG = [("q", "bicycle bell"), ("q", "hand bell"), ("q", "desk bell"), ("q", "service bell"), ("q", "glockenspiel"),
       ("q", "marimba"), ("q", "music box"), ("q", "wind chime"), ("q", "phone ring"), ("q", "microwave beep"),
       ("q", "alarm clock"), ("q", "elevator ding"), ("q", "elevator chime"), ("q", "door knock"),
       ("q", "church bell"), ("q", "xylophone")]
MAXPAGES = {"pos": 6, "neg": 2}

mode = sys.argv[1]
qs = POS if mode == "pos" else NEG
out = f"data/raw/freesound/meta/search_{mode}.jsonl"
done = set()
if os.path.exists(out):
    for l in open(out):
        d = json.loads(l); done.add((d["qtype"], d["query"], d["lic"], d["page"]))
        if len(d["results"]) < 150:
            done.update((d["qtype"], d["query"], d["lic"], pg) for pg in range(d["page"], 20))
c = Client()
f = open(out, "a")
for qt, q in qs:
    for lk, lf in LICENSES.items():
        filt = lf + " duration:[0 TO 30]"
        if qt == "tag":
            filt = f"tag:{q} " + filt
        for page in range(1, MAXPAGES[mode] + 1):
            if (qt, q, lk, page) in done:
                continue
            j = c.search(query=None if qt == "tag" else q, filt=filt, page=page)
            f.write(json.dumps({"qtype": qt, "query": q, "lic": lk, "page": page, "count": j["count"], "results": j["results"]}) + "\n"); f.flush()
            print(qt, q, lk, page, j["count"], len(j["results"]), flush=True)
            if not j.get("next"):
                break
