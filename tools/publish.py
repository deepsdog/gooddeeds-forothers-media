"""Publish one image post to Instagram via the Instagram API with Instagram Login.
Carousel: python3 tools/publish.py --carousel posts/stories/X-01.jpg,posts/stories/X-02.jpg,... caption.txt (2-10 JPEGs, in order)
Reel with music: add --audio-id ID (find IDs: GET /ig_audio?audio_type=music&user_id=<ig_user_id>[&search_query=...];
  no query = trending list; EAA tokens only; only music Meta authorizes for third-party use, not chart hits).
Usage: python3 tools/publish.py posts/2026-12-09-am.jpg|.mp4 (mp4 = Reel; add --no-feed to keep it out of the main feed, Reels tab only) posts/2026-12-09-am.txt [--dry-run] [--account kumpaw|qode]
--account NAME reads NAME/config.json (ig_user_id, username, token_env) instead of the root config
(gooddeeds). Each account uses its own token env var (root: IG_ACCESS_TOKEN).
The image must be committed and that commit pushed (any branch) (Meta fetches it from raw.githubusercontent.com).
Auth: the access token is injected by the environment as an Authorization header for
graph.instagram.com (network secret). IG_ACCESS_TOKEN env var is used only as a fallback.
IG_USER_ID comes from config.json.
"""
import json, os, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACCOUNT = sys.argv[sys.argv.index("--account") + 1] if "--account" in sys.argv else None
CFG = json.load(open(os.path.join(ROOT, ACCOUNT or "", "config.json")))
TOKEN_ENV = CFG.get("token_env", "IG_ACCESS_TOKEN")
# IGAA... tokens (Instagram Login) use graph.instagram.com; EAA... tokens (Unified/Facebook login,
# system-user) use graph.facebook.com. Both expose /{ig_user_id}/media and /media_publish.
_TOK = os.environ.get(TOKEN_ENV, "")
if not _TOK and "--dry-run" not in sys.argv:
    sys.exit(f"{TOKEN_ENV} is not set in this environment")
HOST = "graph.facebook.com" if _TOK.startswith("EAA") else "graph.instagram.com"
API = f"https://{HOST}/{CFG['api_version']}"
import subprocess
SHA = subprocess.check_output(["git", "-C", ROOT, "rev-parse", "HEAD"], text=True).strip()
RAW = f"https://raw.githubusercontent.com/deepsdog/gooddeeds-forothers-media/{SHA}/"

def call(method, path, params=None):
    data = urllib.parse.urlencode(params or {}).encode() if method == "POST" else None
    url = API + path + ("" if method == "POST" or not params else "?" + urllib.parse.urlencode(params))
    req = urllib.request.Request(url, data=data, method=method)
    tok = _TOK
    if tok: req.add_header("Authorization", "Bearer " + tok)
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} on {path}: {e.read().decode()[:500]}")

def find_uid():
    """Resolve the IG user id when config has none: IGAA tokens via /me, EAA tokens via the Pages
    (or the business) the token can see, matched on config username when given."""
    if HOST == "graph.instagram.com":
        me = call("GET", "/me", {"fields": "user_id,username"})
        print("account:", me.get("username")); return str(me["user_id"])
    want = CFG.get("username", "").lower().lstrip("@")
    found = []
    pages = call("GET", "/me/accounts", {"fields": "name,instagram_business_account{id,username}", "limit": 100})
    for pg in pages.get("data", []):
        ig = pg.get("instagram_business_account")
        if ig: found.append((ig["id"], ig.get("username", "")))
    for ig_id, name in found:
        if not want or name.lower() == want:
            print("account:", name, "id:", ig_id, "(add this id to config.json)"); return ig_id
    sys.exit(f"IG account {want or '?'} not found for this token; seen: {found}")

def wait(cid, tries):
    for _ in range(tries):
        st = call("GET", f"/{cid}", {"fields": "status_code"}).get("status_code")
        if st == "FINISHED": return
        if st in ("ERROR", "EXPIRED"): sys.exit(f"container {cid} status {st}")
        time.sleep(5)

def carousel():
    files = sys.argv[sys.argv.index("--carousel") + 1].split(",")
    cap = [a for a in sys.argv[1:] if a.endswith(".txt")][0]
    caption = open(cap, encoding="utf-8").read().strip()
    assert 2 <= len(files) <= 10, "carousel needs 2-10 images"
    for f in files:
        with urllib.request.urlopen(urllib.request.Request(RAW + f, method="HEAD"), timeout=30) as r:
            assert r.status == 200 and "image/jpeg" in r.headers.get("Content-Type", ""), f"{f} not public as JPEG"
    if "--dry-run" in sys.argv:
        print("dry run ok:", len(files), "slides", len(caption), "chars"); return
    uid = CFG["ig_user_id"]
    print("account:", call("GET", f"/{uid}", {"fields": "username"}).get("username"), "id:", uid)
    kids = []
    for f in files:
        k = call("POST", f"/{uid}/media", {"image_url": RAW + f, "is_carousel_item": "true"})["id"]
        wait(k, 20); kids.append(k)
    c = call("POST", f"/{uid}/media", {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": caption})["id"]
    wait(c, 30)
    p = call("POST", f"/{uid}/media_publish", {"creation_id": c})
    print(json.dumps(call("GET", f"/{p['id']}", {"fields": "permalink,timestamp"})))

def main():
    if "--carousel" in sys.argv: return carousel()
    img, cap = sys.argv[1], sys.argv[2]
    caption = open(cap, encoding="utf-8").read().strip()
    url = RAW + img
    reel = img.lower().endswith(".mp4")
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
        assert r.status == 200, "media not public"
        if not reel: assert "image/jpeg" in r.headers.get("Content-Type", ""), "image not public as JPEG"
    if "--dry-run" in sys.argv:
        print("dry run ok:", url, len(caption), "chars"); return
    uid = CFG["ig_user_id"]
    if not uid.isdigit():
        uid = find_uid()
    else:
        print("account:", call("GET", f"/{uid}", {"fields": "username"}).get("username"), "id:", uid)
    params = ({"media_type": "REELS", "video_url": url, "caption": caption, "share_to_feed": "false" if "--no-feed" in sys.argv else "true"}
              if reel else {"image_url": url, "caption": caption})
    if reel and "--audio-id" in sys.argv:  # Instagram Audio API (EAA/Facebook-login tokens only): music from GET /ig_audio
        params["audio_configuration"] = json.dumps({"audio_id": sys.argv[sys.argv.index("--audio-id") + 1],
                                                    "audio_volume": 100, "video_volume": 0})
    c = call("POST", f"/{uid}/media", params)
    cid = c["id"]
    for _ in range(60 if reel else 20):
        st = call("GET", f"/{cid}", {"fields": "status_code"}).get("status_code")
        if st == "FINISHED": break
        if st in ("ERROR", "EXPIRED"): sys.exit(f"container {cid} status {st}")
        time.sleep(5)
    p = call("POST", f"/{uid}/media_publish", {"creation_id": cid})
    m = call("GET", f"/{p['id']}", {"fields": "permalink,timestamp"})
    print(json.dumps(m))

if __name__ == "__main__":
    main()
