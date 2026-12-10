"""Get a YouTube refresh token for one brand channel (run once per channel).
Step 1: python3 tools/yt_auth.py url
        Open the printed link, sign in, and on "Choose an account or brand account" pick the brand's
        channel (gooddeeds / Qode / Kumpaw). Accept the warning "Google hasn't verified this app"
        (Advanced -> Go to ... ) and allow. The browser then lands on http://localhost/?code=...
        and shows "This site can't be reached": that is expected. Copy the full address from the bar.
Step 2: python3 tools/yt_auth.py exchange "<that full address, or just the code>"
        Prints the channel name and the refresh token. Store it as the env var named in the account's
        config.json "youtube.refresh_env" (e.g. YT_REFRESH_TOKEN_QODE). Never commit it.
Needs env YT_CLIENT_ID and YT_CLIENT_SECRET (OAuth client of type "Desktop app"), or
--client-json path/to/client_secret.json downloaded from Google Cloud.
The Google Cloud consent screen must be "In production" (not "Testing"), otherwise Google expires
refresh tokens after 7 days.
"""
import json, os, sys, urllib.parse, urllib.request

SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
REDIRECT = "http://localhost"
A = sys.argv[1:]

def client():
    if "--client-json" in A:
        j = json.load(open(A[A.index("--client-json") + 1]))
        j = j.get("installed") or j.get("web")
        return j["client_id"], j["client_secret"]
    cid, sec = os.environ.get("YT_CLIENT_ID"), os.environ.get("YT_CLIENT_SECRET")
    if not cid: sys.exit("set YT_CLIENT_ID / YT_CLIENT_SECRET or pass --client-json")
    return cid, sec

def main():
    cid, sec = client()
    if A[0] == "url":
        print("https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
            "client_id": cid, "redirect_uri": REDIRECT, "response_type": "code", "scope": SCOPES,
            "access_type": "offline", "prompt": "consent select_account", "include_granted_scopes": "true"}))
        return
    if A[0] == "exchange":
        raw = A[1]
        code = urllib.parse.parse_qs(urllib.parse.urlparse(raw).query).get("code", [raw])[0]
        data = urllib.parse.urlencode({"code": code, "client_id": cid, "client_secret": sec,
                                       "redirect_uri": REDIRECT, "grant_type": "authorization_code"}).encode()
        try:
            t = json.load(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data)))
        except urllib.error.HTTPError as e:
            sys.exit(f"token exchange failed ({e.code}): {e.read().decode()[:400]} (codes expire after a few minutes and work once)")
        if "refresh_token" not in t: sys.exit(f"no refresh_token in response: {t}")
        req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                                     headers={"Authorization": "Bearer " + t["access_token"]})
        items = json.load(urllib.request.urlopen(req)).get("items", [])
        print("channel:", f'{items[0]["snippet"]["title"]} {items[0]["id"]}' if items else "(none: this Google account has no channel)")
        print("refresh_token:", t["refresh_token"])
        return
    sys.exit(__doc__)

if __name__ == "__main__":
    main()
