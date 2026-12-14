"""Upload a vertical video to a brand's YouTube channel as a Short (YouTube Data API v3).
Usage: python3 tools/yt_upload.py <video.mp4> <caption.txt> --account gooddeeds|qode|kumpaw
         [--title "..."] [--privacy public|unlisted|private] [--force] [--dry-run]
       python3 tools/yt_upload.py --check --account NAME     (shows which channel the token belongs to)

Shorts: vertical (9:16) or square, up to 3 minutes. YouTube decides Shorts by the video's shape and
length; "#Shorts" is added to the description anyway.
caption.txt: if the first line starts with "TITLE:", that line is the title and the rest is the
description. Otherwise the title is the caption's first line (max 95 chars) and the whole caption is
the description. Titles max 100 chars; "<" and ">" are removed (YouTube rejects them).

Auth (env vars, never in the repo): YT_CLIENT_ID, YT_CLIENT_SECRET (one Google Cloud OAuth client
shared by all brands) and the brand's refresh token, whose env var name is "youtube.refresh_env"
in the account's config.json (gooddeeds: root config.json). Get a refresh token with tools/yt_auth.py.
If any of these is missing the script prints "YOUTUBE SKIPPED" and exits 0, so an Instagram run
never fails because YouTube is not set up yet.

Channel guard: if config.json "youtube.channel_id" is set, the token must belong to that channel; otherwise
the script prints "YOUTUBE SKIPPED: token is for channel X, expected Y" and exits 0 (nothing is uploaded to
the wrong channel). Switching a brand to another channel = new refresh token + new channel_id.

Upload log: <account dir>/youtube-uploads.json maps the video path to its YouTube id. A video already in
the log is not uploaded again (use --force to override). Commit the log after an upload.
Quota: videos.insert has its own bucket (default 100 uploads/day per Google Cloud project).
"""
import datetime, json, os, sys, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[1:]
def opt(name, default=None):
    return A[A.index(name) + 1] if name in A else default

ACCOUNT = opt("--account", "gooddeeds")
ADIR = os.path.join(ROOT, "" if ACCOUNT == "gooddeeds" else ACCOUNT)
CFG = json.load(open(os.path.join(ADIR, "config.json")))
YT = CFG.get("youtube", {})
LOG = os.path.join(ADIR, "youtube-uploads.json")

def skip(msg):
    print("YOUTUBE SKIPPED:", msg); sys.exit(0)

def http(req, raw=False):
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r if raw else json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:800]
        if "invalid_grant" in body:
            sys.exit(f"YOUTUBE AUTH ERROR: refresh token for {ACCOUNT} expired or revoked; run tools/yt_auth.py again. {body}")
        if "quotaExceeded" in body or "uploadLimitExceeded" in body:
            sys.exit(f"YOUTUBE QUOTA: daily limit reached, try tomorrow. {body}")
        sys.exit(f"YOUTUBE HTTP {e.code}: {body}")

def access_token():
    cid, sec = os.environ.get("YT_CLIENT_ID"), os.environ.get("YT_CLIENT_SECRET")
    renv = YT.get("refresh_env", f"YT_REFRESH_TOKEN_{ACCOUNT.upper()}")
    rt = os.environ.get(renv)
    missing = [n for n, v in (("YT_CLIENT_ID", cid), ("YT_CLIENT_SECRET", sec), (renv, rt)) if not v]
    if missing: skip("missing env " + ", ".join(missing))
    data = urllib.parse.urlencode({"client_id": cid, "client_secret": sec, "refresh_token": rt,
                                   "grant_type": "refresh_token"}).encode()
    return http(urllib.request.Request("https://oauth2.googleapis.com/token", data=data))["access_token"]

def channel(tok):
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                                 headers={"Authorization": "Bearer " + tok})
    items = http(req).get("items", [])
    return (items[0]["id"], items[0]["snippet"]["title"]) if items else (None, None)

def clean(s): return s.replace("<", "").replace(">", "")

def meta(cap_path):
    text = open(cap_path, encoding="utf-8").read().strip()
    lines = text.split("\n")
    if lines[0].startswith("TITLE:"):
        title, desc = lines[0][6:].strip(), "\n".join(lines[1:]).strip()
    else:
        title, desc = lines[0].strip(), text
    title = clean(opt("--title", title))
    if len(title) > 95: title = title[:92].rsplit(" ", 1)[0] + "..."
    desc = clean(desc)
    if "#shorts" not in desc.lower(): desc += "\n\n#Shorts"
    tags = [t.lstrip("#") for t in desc.split() if t.startswith("#") and len(t) > 1][:15]
    return title, desc[:4900], tags

def main():
    if "--check" in A:
        tok = access_token(); cid, name = channel(tok)
        print(f"{ACCOUNT}: channel {name!r} id {cid}" if cid else f"{ACCOUNT}: token has no YouTube channel")
        want = YT.get("channel_id")
        if want: print("expected", want, "OK" if cid == want else "MISMATCH: get a new refresh token for the expected channel")
        return
    video, cap = A[0], A[1]
    rel = os.path.relpath(os.path.abspath(video), ROOT)
    log = json.load(open(LOG)) if os.path.exists(LOG) else {}
    if rel in log and "--force" not in A:
        print("already on YouTube:", log[rel]["url"]); return
    title, desc, tags = meta(cap)
    body = {"snippet": {"title": title, "description": desc, "tags": tags,
                        "categoryId": str(YT.get("category", "22")), "defaultLanguage": "id"},
            "status": {"privacyStatus": opt("--privacy", YT.get("privacy", "public")),
                       "selfDeclaredMadeForKids": False, "embeddable": True}}
    if "--dry-run" in A:
        print(json.dumps(body, ensure_ascii=False, indent=1)); return
    tok = access_token()
    want = YT.get("channel_id")
    if want:
        cid, name = channel(tok)
        if cid != want:
            skip(f"token is for channel {name!r} ({cid}), expected {want}; set a new {YT.get('refresh_env')} for that channel")
    size = os.path.getsize(video)
    init = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    loc = http(init, raw=True).headers["Location"]
    put = urllib.request.Request(loc, data=open(video, "rb").read(), method="PUT",
                                 headers={"Content-Type": "video/mp4", "Content-Length": str(size)})
    v = http(put)
    url = f"https://www.youtube.com/shorts/{v['id']}"
    log[rel] = {"id": v["id"], "url": url, "title": title,
                "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"id": v["id"], "url": url, "privacy": v.get("status", {}).get("privacyStatus"),
                      "upload_status": v.get("status", {}).get("uploadStatus")}))

if __name__ == "__main__":
    main()
