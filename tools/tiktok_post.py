#!/usr/bin/env python3
"""Post a video to TikTok with the official Content Posting API (open.tiktokapis.com, v2).

Env: TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET (from the TikTok developer app),
     TIKTOK_REFRESH_TOKEN (from `exchange`, valid ~365 days), TIKTOK_REDIRECT_URI (for auth-url/exchange).

Commands
  auth-url                      print the login link; open it while logged in to the TikTok account
  exchange <code-or-full-url>   turn the ?code=... from the redirect into tokens (prints the refresh token)
  creator                       show the account's allowed privacy levels and max video length
  post <video.mp4> <caption.txt> [--mode draft|direct] [--privacy SELF_ONLY|PUBLIC_TO_EVERYONE|...]
      draft  (default): scope video.upload. The video lands in the TikTok app inbox; the owner taps
                         the notification, may add a sound, pastes the caption and posts.
      direct           : scope video.publish. Posts straight to the profile. Until TikTok audits the app,
                         only SELF_ONLY (private) is allowed; after the audit use PUBLIC_TO_EVERYONE.
Exit codes: 0 ok, 1 API error (printed as JSON), 2 usage/env error.
"""
import json, os, secrets, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://open.tiktokapis.com"
SCOPES = "user.info.basic,video.upload,video.publish"


def env(name):
    v = os.environ.get(name, "").strip()
    if not v:
        sys.exit(f"missing env var {name}")
    return v


def call(method, url, data=None, headers=None, form=False, raw=None):
    headers = dict(headers or {})
    body = raw
    if data is not None:
        if form:
            body = urllib.parse.urlencode(data).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            body = json.dumps(data).encode()
            headers["Content-Type"] = "application/json; charset=UTF-8"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            txt = r.read().decode() or "{}"
    except urllib.error.HTTPError as e:
        txt = e.read().decode() or "{}"
        print(f"HTTP {e.code} {url}", file=sys.stderr)
    try:
        return json.loads(txt)
    except ValueError:
        return {"raw": txt}


def fail_if_error(resp, what):
    err = resp.get("error")
    if isinstance(err, dict) and err.get("code") not in (None, "ok"):
        print(json.dumps({"step": what, **resp}, ensure_ascii=False, indent=1))
        sys.exit(1)
    if isinstance(err, str) and err:  # oauth endpoint error shape
        print(json.dumps({"step": what, **resp}, ensure_ascii=False, indent=1))
        sys.exit(1)


def access_token():
    r = call("POST", f"{API}/v2/oauth/token/", {
        "client_key": env("TIKTOK_CLIENT_KEY"), "client_secret": env("TIKTOK_CLIENT_SECRET"),
        "grant_type": "refresh_token", "refresh_token": env("TIKTOK_REFRESH_TOKEN")}, form=True)
    fail_if_error(r, "refresh_token")
    if r.get("refresh_token") and r["refresh_token"] != os.environ["TIKTOK_REFRESH_TOKEN"]:
        print("NOTE: TikTok issued a new refresh token; update TIKTOK_REFRESH_TOKEN to:\n" + r["refresh_token"],
              file=sys.stderr)
    return r["access_token"]


def auth_url():
    q = {"client_key": env("TIKTOK_CLIENT_KEY"), "scope": SCOPES, "response_type": "code",
         "redirect_uri": env("TIKTOK_REDIRECT_URI"), "state": secrets.token_hex(8)}
    print("https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode(q))


def exchange(code):
    if "code=" in code:
        code = urllib.parse.parse_qs(urllib.parse.urlparse(code).query)["code"][0]
    r = call("POST", f"{API}/v2/oauth/token/", {
        "client_key": env("TIKTOK_CLIENT_KEY"), "client_secret": env("TIKTOK_CLIENT_SECRET"),
        "code": code, "grant_type": "authorization_code", "redirect_uri": env("TIKTOK_REDIRECT_URI")}, form=True)
    fail_if_error(r, "exchange")
    print(json.dumps({k: r.get(k) for k in ("open_id", "scope", "expires_in", "refresh_expires_in")}, indent=1))
    print("TIKTOK_REFRESH_TOKEN=" + r["refresh_token"])


def creator(tok):
    r = call("POST", f"{API}/v2/post/publish/creator_info/query/", {}, {"Authorization": f"Bearer {tok}"})
    fail_if_error(r, "creator_info")
    return r["data"]


def upload(upload_url, path):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        data = f.read()
    r = call("PUT", upload_url, raw=data, headers={
        "Content-Type": "video/mp4", "Content-Length": str(size), "Content-Range": f"bytes 0-{size - 1}/{size}"})
    if r.get("error"):
        print(json.dumps({"step": "upload", **r}, indent=1))
        sys.exit(1)


def post(video, caption_file, mode, privacy):
    size = os.path.getsize(video)
    if size > 64 * 1024 * 1024:
        sys.exit("video over 64 MB: chunked upload not implemented, re-encode smaller")
    caption = open(caption_file, encoding="utf-8").read().strip()
    tok = access_token()
    auth = {"Authorization": f"Bearer {tok}"}
    src = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}
    if mode == "direct":
        info = creator(tok)
        allowed = info.get("privacy_level_options", [])
        if privacy not in allowed:
            print(json.dumps({"step": "privacy", "wanted": privacy, "allowed": allowed}))
            sys.exit(1)
        body = {"post_info": {"title": caption[:2200], "privacy_level": privacy,
                              "disable_comment": False, "disable_duet": False, "disable_stitch": False,
                              "video_cover_timestamp_ms": 500, "brand_organic_toggle": True},
                "source_info": src}
        r = call("POST", f"{API}/v2/post/publish/video/init/", body, auth)
    else:
        r = call("POST", f"{API}/v2/post/publish/inbox/video/init/", {"source_info": src}, auth)
    fail_if_error(r, "init")
    pid = r["data"]["publish_id"]
    upload(r["data"]["upload_url"], video)
    status = None
    for _ in range(40):
        time.sleep(6)
        s = call("POST", f"{API}/v2/post/publish/status/fetch/", {"publish_id": pid}, auth)
        fail_if_error(s, "status")
        status = s["data"].get("status")
        if status in ("PUBLISH_COMPLETE", "SEND_TO_USER_INBOX", "FAILED"):
            break
    print(json.dumps({"mode": mode, "publish_id": pid, "status": status, "data": s.get("data")}, ensure_ascii=False))
    if status == "FAILED":
        sys.exit(1)
    if mode == "draft":
        print("\nCaption to paste in the TikTok app:\n" + caption)


def main(a):
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "auth-url":
        auth_url()
    elif cmd == "exchange" and len(a) == 2:
        exchange(a[1])
    elif cmd == "creator":
        print(json.dumps(creator(access_token()), indent=1))
    elif cmd == "post" and len(a) >= 3:
        mode = a[a.index("--mode") + 1] if "--mode" in a else "draft"
        privacy = a[a.index("--privacy") + 1] if "--privacy" in a else "SELF_ONLY"
        post(a[1], a[2], mode, privacy)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
