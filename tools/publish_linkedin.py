"""Publish one post (text + 1..9 images) to LinkedIn via the Posts API.

Usage:
  python3 tools/publish_linkedin.py --account qode <caption.txt> [img1.jpg img2.jpg ...] [--dry-run]
  python3 tools/publish_linkedin.py --account qode --whoami      # check the token, print the author URN

Config: <account>/linkedin.json  ("paused": true makes every publish a no-op that prints {"skipped":"paused"})
  {"author_urn": "urn:li:person:XXXX" | "urn:li:organization:NNN" | "SET_ME",
   "token_env": "QODE_LINKEDIN_TOKEN", "api_version": "202511"}
If author_urn is SET_ME the script reads the member id from /v2/userinfo (needs scopes openid profile)
and prints it: commit it to linkedin.json.

Token: a member access token with w_member_social (personal profile) or w_organization_social
(Company Page, needs the Community Management API product). LinkedIn member tokens last 60 days;
on HTTP 401 the token has expired: report it, do not retry.
Network: api.linkedin.com and www.linkedin.com (image upload URLs) must be allowed.
Images are uploaded from the local file, so they need not be pushed first.
Prints JSON {"urn": ..., "url": ...} on success.
"""
import json, os, re, sys, urllib.error, urllib.request
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:]]
if "--account" not in args:
    sys.exit("--account NAME is required (reads NAME/linkedin.json)")
i = args.index("--account"); ACCOUNT = args[i + 1]; del args[i:i + 2]
DRY = "--dry-run" in args; WHOAMI = "--whoami" in args
args = [a for a in args if not a.startswith("--")]
CFG_PATH = os.path.join(ROOT, ACCOUNT, "linkedin.json")
CFG = json.load(open(CFG_PATH))
if CFG.get("paused") and not WHOAMI and not DRY:
    # Pak D 2026-12-11: all automatic LinkedIn posting is paused until he says to resume.
    print(json.dumps({"skipped": "paused", "account": ACCOUNT, "note": CFG.get("paused_note", "")}, ensure_ascii=False))
    sys.exit(0)
TOKEN = os.environ.get(CFG.get("token_env", "LINKEDIN_ACCESS_TOKEN"), "")
if not TOKEN and not DRY:
    sys.exit(f"{CFG.get('token_env')} is not set in this environment")
# LinkedIn only keeps ~12 monthly versions active, so a fixed old version goes stale: start at the
# current month (or the config value if newer) and step back on NONEXISTENT_VERSION.
VERSION = [max(CFG.get("api_version", "000000"), date.today().strftime("%Y%m"))]


def _prev_month(v):
    y, m = int(v[:4]), int(v[4:6])
    y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return f"{y}{m:02d}"


def call(method, url, body=None, raw=None, headers=None, rest=True):
    """JSON call; on 'version not active' (HTTP 426/400 NONEXISTENT_VERSION) steps back one month."""
    for _ in range(14):
        h = {"Authorization": "Bearer " + TOKEN, "X-Restli-Protocol-Version": "2.0.0"}
        if rest: h["LinkedIn-Version"] = VERSION[0]
        data = raw
        if body is not None:
            data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
        h.update(headers or {})
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                txt = r.read().decode() or "{}"
                return (json.loads(txt) if txt.strip().startswith("{") else {}), dict(r.headers)
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:600]
            if rest and ("VERSION" in msg.upper() and e.code in (400, 426)):
                VERSION[0] = _prev_month(VERSION[0]); continue
            if e.code == 401:
                sys.exit(f"HTTP 401 (token expired or invalid, re-authorise): {msg}")
            sys.exit(f"HTTP {e.code} on {method} {url}: {msg}")
    sys.exit("no active LinkedIn-Version found")


def little_text(s):
    """Escape LinkedIn 'little text' reserved chars; turn #word into a hashtag."""
    out = re.sub(r"([\\|{}@\[\]()<>*_~])", r"\\\1", s)
    out = re.sub(r"#(\w+)", r"{hashtag|\\#|\1}", out)
    return out


def author():
    a = CFG.get("author_urn", "SET_ME")
    if a.startswith("urn:li:"): return a
    me, _ = call("GET", "https://api.linkedin.com/v2/userinfo", rest=False)
    urn = "urn:li:person:" + me["sub"]
    print("author:", me.get("name"), urn, f"(put this in {ACCOUNT}/linkedin.json)")
    return urn


def upload(path, owner):
    init, _ = call("POST", "https://api.linkedin.com/rest/images?action=initializeUpload",
                   {"initializeUploadRequest": {"owner": owner}})
    v = init["value"]
    call("PUT", v["uploadUrl"], raw=open(path, "rb").read(),
         headers={"Content-Type": "application/octet-stream"}, rest=False)
    return v["image"]


def main():
    if WHOAMI:
        print(author()); return
    if not args: sys.exit(__doc__)
    cap, imgs = args[0], args[1:]
    text = open(cap, encoding="utf-8").read().strip()
    assert len(text) <= 3000, "LinkedIn commentary max 3000 chars"
    assert len(imgs) <= 9, "max 9 images"
    for p in imgs: assert os.path.isfile(p), p
    if DRY:
        print("dry run ok:", len(text), "chars,", len(imgs), "images"); print(little_text(text)); return
    owner = author()
    alt = os.path.splitext(os.path.basename(cap))[0]
    ids = [upload(p, owner) for p in imgs]
    post = {"author": owner, "commentary": little_text(text), "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [],
                             "thirdPartyDistributionChannels": []},
            "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
    if len(ids) == 1:
        post["content"] = {"media": {"id": ids[0], "altText": alt}}
    elif ids:
        post["content"] = {"multiImage": {"images": [{"id": x, "altText": f"{alt} {n + 1}"} for n, x in enumerate(ids)]}}
    _, hdr = call("POST", "https://api.linkedin.com/rest/posts", post)
    urn = hdr.get("x-restli-id") or hdr.get("X-RestLi-Id")
    print(json.dumps({"urn": urn, "url": f"https://www.linkedin.com/feed/update/{urn}/", "date": str(date.today())}))


if __name__ == "__main__":
    main()
