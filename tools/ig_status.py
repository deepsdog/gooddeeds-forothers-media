"""Grid/Reel status for an Instagram account (read-only).
Usage: python3 tools/ig_status.py [--account kumpaw|qode]
Prints JSON: feed_count (posts in the profile grid = media_product_type FEED; use this, NOT media_count,
for the panorama %3 check, because Reels kept out of the feed still count in media_count),
media_count, and reels_today (Reels published on today's Jakarta date, with permalink and caption start).
"""
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACCOUNT = sys.argv[sys.argv.index("--account") + 1] if "--account" in sys.argv else ""
CFG = json.load(open(os.path.join(ROOT, ACCOUNT, "config.json")))
TOK = os.environ.get(CFG.get("token_env", "IG_ACCESS_TOKEN"), "")
if not TOK: sys.exit(f"{CFG.get('token_env', 'IG_ACCESS_TOKEN')} is not set in this environment")
HOST = "graph.facebook.com" if TOK.startswith("EAA") else "graph.instagram.com"
API = f"https://{HOST}/{CFG['api_version']}"
JKT = timezone(timedelta(hours=7))

def get(url):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOK})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:400]}")

uid = CFG["ig_user_id"]
mc = get(f"{API}/{uid}?fields=media_count")["media_count"]
url = f"{API}/{uid}/media?" + urllib.parse.urlencode(
    {"fields": "media_product_type,timestamp,permalink,caption", "limit": 100})
items = []
while url and len(items) < 1000:
    page = get(url); items += page.get("data", []); url = page.get("paging", {}).get("next")
today = datetime.now(JKT).date()
reels_today = [{"permalink": m.get("permalink"), "time_wib": datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(JKT).strftime("%H:%M"),
                "caption": (m.get("caption") or "")[:80]}
               for m in items if m.get("media_product_type") == "REELS"
               and datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(JKT).date() == today]
print(json.dumps({"feed_count": sum(m.get("media_product_type") == "FEED" for m in items),
                  "media_count": mc, "reels_today": reels_today, "date_wib": str(today)}, ensure_ascii=False, indent=1))
