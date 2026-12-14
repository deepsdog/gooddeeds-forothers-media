# Kumpaw TikTok run guide

Account: TikTok @kumpaw.app (same brand as IG @kumpaw.app). One video per day, posted at ~19:00 WIB.
Content rules are the same as kumpaw/RUNBOOK.md steps 4 and 7 (only features that exist, no medical claims,
real cited facts only, no buying or selling animals). This guide covers only what is different for TikTok.

## Environment
Env vars: TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_REFRESH_TOKEN, TIKTOK_REDIRECT_URI
(https://deepsdog.github.io/gooddeeds-forothers-media/kumpaw/tiktok-callback.html).
Network: open.tiktokapis.com. If any is missing, report it and stop.
Mode: env var TIKTOK_MODE = "draft" (default) or "direct". Draft = video lands in the TikTok app inbox and
Pak D taps Post (used until TikTok audits the app). Direct = posts publicly by itself (after the audit).

## Each daily run
1. Files are kumpaw/tiktok/YYYY-MM-DD.mp4 + .txt (+ -spec.json, -cover.jpg). If today's mp4 exists, go to 4.
2. Spec for kumpaw/tools/make_tiktok.js: {"style":"cream|sunny","scenes":[{"kicker","headline","body",
   "emoji" (optional; omitted = mascots),"seconds"}],"cta":"Follow @kumpaw.app"}. 3-5 scenes, 12-20 s total.
   Scene 1 is the hook (a question or surprising claim, max ~6 words headline). A logo closing scene is
   added automatically. Alternate cream/sunny and rotate formats: Fitur Kumpaw, Tips anabul, Tahukah kamu?,
   Tanya anabul lovers. Tahukah kamu? must name the source (author + journal/org + year) on screen.
3. Render: node kumpaw/tools/make_tiktok.js kumpaw/tiktok/YYYY-MM-DD-spec.json kumpaw/tiktok/YYYY-MM-DD.mp4
   (exits 1 on text overflow: shorten). LOOK at the -scenes/*.png before posting.
   Caption .txt: Indonesian, casual, 1-3 sentences (max ~300 chars), 1-3 emoji, ends with a question,
   then 4-5 hashtags, always #Kumpaw and #anabul. Commit + push.
4. Post: python3 tools/tiktok_post.py post kumpaw/tiktok/YYYY-MM-DD.mp4 kumpaw/tiktok/YYYY-MM-DD.txt
   --mode $TIKTOK_MODE --privacy PUBLIC_TO_EVERYONE (draft mode ignores --privacy).
   Record the result line in kumpaw/tiktok/log.md (date, mode, publish_id, status). Commit + push.
5. Report in Indonesian. In draft mode tell Pak D: open TikTok, tap the inbox notification, optionally pick a
   sound, paste the caption (printed by the tool), Post.
6. Errors: access_token_invalid / refresh token expired = report, do not loop. spam_risk_too_many_posts or
   rate limits = report and skip today.
