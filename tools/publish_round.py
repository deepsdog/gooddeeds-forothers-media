"""One-off year-end round: publish slot N to IG (3 accounts) + Threads (qode). Skips anything already live.
Usage: python3 tools/publish_round.py N [HH:MM Jakarta: containers are prepared first, then published at that time]
"""
import json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
N = sys.argv[1]; JKT = timezone(timedelta(hours=7)); at = None
if len(sys.argv) > 2:
    h, m = map(int, sys.argv[2].split(":")); now = datetime.now(JKT)
    at = now.replace(hour=h, minute=m, second=0, microsecond=0)
    if (now - at).total_seconds() > 43200: at += timedelta(days=1)
    if (at - now).total_seconds() > 3600: sys.exit("target more than 1 h away")
SHA = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
RAW = f"https://raw.githubusercontent.com/deepsdog/gooddeeds-forothers-media/{SHA}/"
def call(base, tok, method, path, params):
    q = urllib.parse.urlencode(params); post = method == "POST"
    req = urllib.request.Request(base + path + ("" if post else "?" + q), data=q.encode() if post else None, method=method,
                                 headers={"Authorization": "Bearer " + tok})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: raise RuntimeError(f"HTTP {e.code} {path}: {e.read().decode()[:400]}")
def one(job):
    name, d, thr = job
    try:
        cfg = json.load(open(os.path.join(d, "config.json"))); pre = os.path.join(d, f"posts/yearend-2026/{N}")
        text = open(pre + ("-threads.txt" if thr else ".txt"), encoding="utf-8").read().strip(); first = text.split("\n")[0]
        if thr:
            tok = os.environ[cfg["threads_token_env"]]; base = "https://graph.threads.net/v1.0"; uid = "me"
            lst, cap, mk, pub, stf = "threads", "text", "threads", "threads_publish", "status"
            p = {"media_type": "IMAGE", "image_url": RAW + pre + ".jpg", "text": text}
        else:
            tok = os.environ[cfg.get("token_env", "IG_ACCESS_TOKEN")]; uid = cfg["ig_user_id"]
            base = f"https://graph.{'facebook' if tok.startswith('EAA') else 'instagram'}.com/{cfg['api_version']}"
            lst, cap, mk, pub, stf = "media", "caption", "media", "media_publish", "status_code"
            p = {"image_url": RAW + pre + ".jpg", "caption": text}
        def live():
            for m in call(base, tok, "GET", f"/{uid}/{lst}", {"fields": f"{cap},permalink,timestamp", "limit": 10})["data"]:
                if (m.get(cap) or "").split("\n")[0].strip() == first.strip(): return m
        m = live()
        if m: return f"{name}: ALREADY LIVE {m['timestamp']} {m['permalink']}"
        cid = call(base, tok, "POST", f"/{uid}/{mk}", p)["id"]
        for _ in range(40):
            st = call(base, tok, "GET", f"/{cid}", {"fields": stf}).get(stf)
            if st == "FINISHED": break
            if st in ("ERROR", "EXPIRED"): return f"{name}: FAILED container {st}"
            time.sleep(3)
        else: return f"{name}: FAILED container not ready"
        if at: time.sleep(max(0, (at - datetime.now(JKT)).total_seconds()))
        note = ""
        try: call(base, tok, "POST", f"/{uid}/{pub}", {"creation_id": cid})
        except Exception as e: note = f" (publish call said: {e})"   # kumpaw 2207051 is often a false failure
        for _ in range(6):
            time.sleep(4); m = live()
            if m: return f"{name}: OK {m['timestamp']} {m['permalink']}{note}"
        return f"{name}: NOT FOUND after publish{note}"
    except Exception as e: return f"{name}: FAILED {e}"
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(one, [("IG gooddeeds", "", 0), ("IG kumpaw", "kumpaw", 0), ("IG qode", "qode", 0), ("Threads qode", "qode", 1)]): print(r, flush=True)
