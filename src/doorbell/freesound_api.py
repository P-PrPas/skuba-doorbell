"""Minimal Freesound API client: token via header (never in URL), 60 req/min throttle, request counter."""
import json, os, time, threading
import requests

BASE = "https://freesound.org/apiv2"
KEYFILE = "data/secrets/freesound_api_key"
COUNTER = "data/raw/freesound/meta/request_count.json"
FIELDS = "id,name,tags,description,username,license,duration,samplerate,previews,avg_rating,num_downloads,type"
LICENSES = {"cc0": 'license:"Creative Commons 0"', "by": 'license:"Attribution"'}


class Client:
    def __init__(self, min_interval=1.1):
        self.key = open(KEYFILE).read().strip()
        self.s = requests.Session()
        self.s.headers["Authorization"] = "Token " + self.key
        self.min_interval = min_interval
        self.last = 0.0
        self.lock = threading.Lock()

    def _count(self, n=1):
        try:
            d = json.load(open(COUNTER))
        except Exception:
            d = {}
        day = time.strftime("%Y-%m-%d")
        d[day] = d.get(day, 0) + n
        json.dump(d, open(COUNTER, "w"))

    def search(self, query=None, filt=None, page=1, page_size=150):
        with self.lock:
            wait = self.min_interval - (time.time() - self.last)
            if wait > 0:
                time.sleep(wait)
            self.last = time.time()
        p = {"page_size": page_size, "page": page, "fields": FIELDS}
        if query:
            p["query"] = query
        if filt:
            p["filter"] = filt
        for attempt in range(5):
            r = self.s.get(BASE + "/search/", params=p, timeout=60)
            self._count()
            if r.status_code == 429:
                time.sleep(30 * (attempt + 1)); continue
            if r.status_code >= 500:
                time.sleep(5); continue
            r.raise_for_status()
            return r.json()
        raise RuntimeError("search failed")
