"""Publish to Threads (Threads API, graph.threads.net) for gooddeeds / qode / kumpaw.

Usage:
  python3 tools/publish_threads.py <text.txt> [img1.jpg img2.jpg ...] [--account qode|kumpaw] [--dry-run]
      no image   -> text post; 1 image -> image post; 2-20 images -> carousel (in the given order)
  python3 tools/publish_threads.py --check   [--account ...]   who am I + token days left
  python3 tools/publish_threads.py --refresh [--account ...]   extend the 60-day token (token >= 24h old)
  python3 tools/publish_threads.py --recent  [--account ...]   last 25 Threads posts (text, permalink)

Token: env var named by "threads_token_env" in the account's config.json (root config = gooddeeds).
If that env var is not set, the script prints SKIP and exits 0, so runs before setup don't fail.
Images must be committed and pushed (Meta fetches them from the commit's raw.githubusercontent.com URL).
Text limit on Threads: 500 characters.
"""
import json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[1:]
ACCOUNT = None
if "--account" in ARGS:
    i = ARGS.index("--account"); ACCOUNT = ARGS[i + 1]; del ARGS[i:i + 2]
FLAGS = {a for a in ARGS if a.startswith("--")}
POS = [a for a in ARGS if not a.startswith("--")]
CFG = json.load(open(os.path.join(ROOT, ACCOUNT or "", "config.json")))
TOKEN_ENV = CFG.get("threads_token_env", "THREADS_ACCESS_TOKEN")
TOK = os.environ.get(TOKEN_ENV, "")
API = "https://graph.threads.net/v1.0"


def call(method, path, params=None):
    params = dict(params or {})
    data = urllib.parse.urlencode(params).encode() if method == "POST" else None
    url = API + path + ("" if method == "POST" or not params else "?" + urllib.parse.urlencode(params))
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + TOK)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} on {path}: {e.read().decode()[:500]}")


def wait_ready(cid):
    for _ in range(30):
        st = call("GET", f"/{cid}", {"fields": "status,error_message"})
        if st.get("status") == "FINISHED": return
        if st.get("status") in ("ERROR", "EXPIRED"): sys.exit(f"container {cid}: {st}")
        time.sleep(4)
    sys.exit(f"container {cid} not ready in time")


def raw_url(path):
    sha = subprocess.check_output(["git", "-C", ROOT, "rev-parse", "HEAD"], text=True).strip()
    url = f"https://raw.githubusercontent.com/deepsdog/gooddeeds-forothers-media/{sha}/{path}"
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
        assert r.status == 200 and "image/jpeg" in r.headers.get("Content-Type", ""), f"not public JPEG: {url}"
    return url


def main():
    if not TOK:
        print(f"SKIP: {TOKEN_ENV} is not set (Threads not set up for {ACCOUNT or 'gooddeeds'})"); return
    if "--check" in FLAGS:
        me = call("GET", "/me", {"fields": "id,username"})
        print("threads account:", me.get("username"), "id:", me.get("id"))
        return
    if "--refresh" in FLAGS:
        r = call("GET", "/refresh_access_token", {"grant_type": "th_refresh_token", "access_token": TOK})
        days = int(r.get("expires_in", 0)) // 86400
        same = r.get("access_token") == TOK
        print(f"refreshed: valid {days} more days; token string {'unchanged' if same else 'CHANGED'}")
        if not same:
            print(f"ACTION: Pak D must paste the new token into env var {TOKEN_ENV} (Default environment).")
            print("new token (do not post it anywhere else):", r.get("access_token"))
        return
    if "--recent" in FLAGS:
        r = call("GET", "/me/threads", {"fields": "text,timestamp,permalink", "limit": 25})
        for t in r.get("data", []):
            print(t.get("timestamp"), t.get("permalink"), "|", (t.get("text") or "").split("\n")[0][:90])
        return
    if not POS: sys.exit(__doc__)
    text = open(POS[0], encoding="utf-8").read().strip()
    if len(text) > 500: sys.exit(f"text is {len(text)} chars; Threads allows 500")
    imgs = POS[1:]
    urls = [raw_url(p) for p in imgs]
    if "--dry-run" in FLAGS:
        print("dry run ok:", len(text), "chars,", len(urls), "images"); return
    me = call("GET", "/me", {"fields": "id,username"}); uid = me["id"]
    print("threads account:", me.get("username"))
    if not urls:
        cid = call("POST", f"/{uid}/threads", {"media_type": "TEXT", "text": text})["id"]
    elif len(urls) == 1:
        cid = call("POST", f"/{uid}/threads", {"media_type": "IMAGE", "image_url": urls[0], "text": text})["id"]
    else:
        kids = []
        for u in urls:
            k = call("POST", f"/{uid}/threads", {"media_type": "IMAGE", "image_url": u, "is_carousel_item": "true"})["id"]
            wait_ready(k); kids.append(k)
        cid = call("POST", f"/{uid}/threads", {"media_type": "CAROUSEL", "children": ",".join(kids), "text": text})["id"]
    wait_ready(cid)
    pid = call("POST", f"/{uid}/threads_publish", {"creation_id": cid})["id"]
    m = call("GET", f"/{pid}", {"fields": "permalink,timestamp"})
    print("published:", m.get("permalink"), m.get("timestamp"))


if __name__ == "__main__":
    main()
