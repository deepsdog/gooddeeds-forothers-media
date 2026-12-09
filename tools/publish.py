"""Publish one image post to Instagram via the Instagram API with Instagram Login.
Usage: python3 tools/publish.py posts/2026-12-09-am.jpg posts/2026-12-09-am.txt [--dry-run]
The image must be committed and that commit pushed (any branch) (Meta fetches it from raw.githubusercontent.com).
Auth: the access token is injected by the environment as an Authorization header for
graph.instagram.com (network secret). IG_ACCESS_TOKEN env var is used only as a fallback.
IG_USER_ID comes from config.json.
"""
import json, os, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "config.json")))
# IGAA... tokens (Instagram Login) use graph.instagram.com; EAA... tokens (Unified/Facebook login,
# system-user) use graph.facebook.com. Both expose /{ig_user_id}/media and /media_publish.
_TOK = os.environ.get("IG_ACCESS_TOKEN", "")
HOST = "graph.facebook.com" if _TOK.startswith("EAA") else "graph.instagram.com"
API = f"https://{HOST}/{CFG['api_version']}"
import subprocess
SHA = subprocess.check_output(["git", "-C", ROOT, "rev-parse", "HEAD"], text=True).strip()
RAW = f"https://raw.githubusercontent.com/deepsdog/gooddeeds-forothers-media/{SHA}/"

def call(method, path, params=None):
    data = urllib.parse.urlencode(params or {}).encode() if method == "POST" else None
    url = API + path + ("" if method == "POST" or not params else "?" + urllib.parse.urlencode(params))
    req = urllib.request.Request(url, data=data, method=method)
    tok = os.environ.get("IG_ACCESS_TOKEN")
    if tok: req.add_header("Authorization", "Bearer " + tok)
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} on {path}: {e.read().decode()[:500]}")

def main():
    img, cap = sys.argv[1], sys.argv[2]
    caption = open(cap, encoding="utf-8").read().strip()
    url = RAW + img
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
        assert r.status == 200 and "image/jpeg" in r.headers.get("Content-Type", ""), "image not public as JPEG"
    if "--dry-run" in sys.argv:
        print("dry run ok:", url, len(caption), "chars"); return
    uid = CFG["ig_user_id"]
    if not uid.isdigit():
        me = call("GET", "/me", {"fields": "user_id,username"})
        print("account:", me.get("username")); uid = str(me["user_id"])
    else:
        print("account:", call("GET", f"/{uid}", {"fields": "username"}).get("username"), "id:", uid)
    c = call("POST", f"/{uid}/media", {"image_url": url, "caption": caption})
    cid = c["id"]
    for _ in range(20):
        st = call("GET", f"/{cid}", {"fields": "status_code"}).get("status_code")
        if st == "FINISHED": break
        if st in ("ERROR", "EXPIRED"): sys.exit(f"container {cid} status {st}")
        time.sleep(5)
    p = call("POST", f"/{uid}/media_publish", {"creation_id": cid})
    m = call("GET", f"/{p['id']}", {"fields": "permalink,timestamp"})
    print(json.dumps(m))

if __name__ == "__main__":
    main()
