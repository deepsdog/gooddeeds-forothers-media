# Qode Instagram auto-posting run guide

Qode is a developer and technology solutions company. Account: @qode.official. Owner: Pak D (Indonesian).

## Content direction (Pak D, 2026-12-10): posts are about Qode's own products and services
Read qode/FACTS.md first and use only the facts in it (no extra features, prices, client names, rankings,
numbers). Rotate pillars, never the same one twice in a row: Qcards (digital business card, Pak D's
"Qode Card"), Qdevices (NFC & QR card, edit anytime, lost mode), Qbio, Qsite, Qshop, Qwrty, the
all-in-one dashboard / leads-to-sales story, Qode Solutions (pendirian perusahaan to digital systems;
Grow, Digitize, Innovate). Qscale may be posted (Pak D, 2026-12-10) but WITHOUT mentioning
any bank or client user. CTA: "DM kami". General tech tips only rarely, and tied to Qode.
Reels: publish with --no-feed (Reels tab only, Pak D's choice).

## Environment
Needs env var QODE_IG_ACCESS_TOKEN (EAA token, host graph.facebook.com; IGAA token, host graph.instagram.com)
and network access to that host. If missing, report it and stop. IG user id and username are in qode/config.json;
if ig_user_id is SET_ME, publish.py looks it up and prints it: commit it to qode/config.json.

## Scheduled material from Pak D (check FIRST in every run)
Pak D sometimes supplies his own photos/videos (e.g. QODE x iBox Ignite Summit 2026, Drive folder
"Highlight Video QODE X IBOX"). Prepared posts live in qode/posts/scheduled/YYYY-MM-DD/ (Jakarta date):
- reel.mp4 + reel.txt (+ reel-yt.txt): the MORNING run publishes this instead of rendering a new Reel
  (still only if reels_today is empty): python3 tools/publish.py qode/posts/scheduled/<date>/reel.mp4
  qode/posts/scheduled/<date>/reel.txt --account qode --no-feed --audio-id <id>. YouTube Short: use reel-yt.txt as is.
- panorama-1/2/3.jpg + .txt: the EVENING run publishes these instead of rendering a new panorama, in order
  3, 2, 1, then Threads/LinkedIn as usual with these tiles. Photo panoramas are made with
  qode/tools/make_photo_panorama.py (spec saved as panorama-spec.json).
Before publishing, check the recent captions: if the same caption is already live, do not publish it again.
If qode/posts/scheduled/<date>/published.json exists, that day's material was already published early
(Pak D asked): the run publishes NOTHING for the items listed there (Reel, panorama, Threads, LinkedIn, YouTube)
and does not render a replacement; just report the links from published.json.
These posts may name iBox and the event (Pak D's material), but never claim Qode is an Apple partner, never
name people from the video, and never claim more than FACTS.md says about Qcard/Qdevices.

## Pak D's real material library (Google Drive daunmint, folder "QODE"; Pak D 2026-12-14)
Pak D wants real Qode material used in posts instead of only generated graphics. Already copied to
qode/assets/drive/ (see qode/assets/drive/CATALOG.md for what each file is, its Drive link and the rules):
how-to-use-qcard.mp4 (official app tutorial), Qcard LITE white/black card designs. When you render a new
Qcard/Qdevices Reel or panorama, prefer these assets:
- a real video: python3 qode/tools/make_video_reel.py spec.json out.mp4 --frames dir (video full width,
  title on top, timed Indonesian captions below; source audio is dropped);
- photos/cards/stills: compose 1080x1920 scenes and render with qode/tools/make_photo_reel.py.
Do not reuse the same clip/scene combination as a recent Reel. Never use Drive files that show client
brands (custom cards for real brands, contracts, purchase orders, price lists).

## Music on EVERY Reel (Pak D 2026-12-14: "kurang ok kalau tidak ada music")
Never publish a Reel without music (morning Reels, scheduled/draft Reels, early publishes). Pick a track first:
GET https://graph.facebook.com/v23.0/ig_audio?audio_type=music&user_id=<ig_user_id>[&search_query=elevate|corporate|upbeat]
(Bearer token of the account; no query = trending). Choose an upbeat, instrumental-friendly track that fits a tech
brand; no religious, political or explicit titles; prefer a different track than the previous Reel. Proven: "Elevate" by
Giulio Cercato (audio_id 24357110390657450). Add --audio-id <audio_id> to every Reel publish.py command and report
the song title + artist. Music cannot be added to an already published Reel by API. If the Audio API errors, do NOT
publish silently: report the error and ask Pak D (or tell him to add music in the app: open the Reel, ... > Edit).

## Morning run (am): one Reel, Reels tab only
Every day, exactly one Reel (Pak D 2026-12-10: never skipped, never doubled). First run
python3 tools/ig_status.py --account qode: if reels_today is not empty, today's Reel is already live: publish
nothing and report that link. Otherwise always publish one, even if a panorama went out in the last hours.
Pick a pillar from qode/FACTS.md not used by the last Reel. Spec for qode/tools/make_reel.py:
{"theme","prompt":">","title" (use \n to break, max 2 lines),"subtitle","steps":[{"cmd": short label,
"desc": one sentence}] x3,"outro" (use \n),"cta":"DM @qode.official"}. No emoji in the spec (they don't
render). Render to qode/posts/reels/YYYY-MM-DD-<topic>.mp4, check frames with ffmpeg, write the .txt
caption (rules below), commit + push, then: python3 tools/publish.py <mp4> <txt> --account qode --no-feed --audio-id <id>

## YouTube Shorts (morning run, after the Reel is published)
The same Reel goes to the Qode YouTube channel (@qodeofficial5477, "Qode Official", since 2026-12-11;
qode/config.json youtube.channel_id guards it) as a Short. Write qode/posts/reels/YYYY-MM-DD-<topic>-yt.txt:
first line "TITLE: <hook, max 90 chars>", then the Reel caption adapted for YouTube ("DM kami" becomes
"DM @qode.official di Instagram"), then its hashtags. Then:
python3 tools/yt_upload.py qode/posts/reels/YYYY-MM-DD-<topic>.mp4 qode/posts/reels/YYYY-MM-DD-<topic>-yt.txt --account qode
Commit + push the -yt.txt and qode/youtube-uploads.json; report the Shorts link. "YOUTUBE SKIPPED" = not set
up yet: just mention it. A YouTube error never blocks Instagram; no retry loops (invalid_grant = token
revoked, quotaExceeded = try next day). The evening panorama is not uploaded to YouTube.

## Evening run (pm): one panorama = 3 feed posts
Spec for qode/tools/make_panorama.py: {"top_right","cta":"DM kami →","tiles":[{"kicker","headline",
"body"} x3]} telling one story left to right (e.g. a product's 3 benefits, a problem/solution/CTA, or an
ecosystem trio). Render: python3 qode/tools/make_panorama.py spec.json qode/posts/panorama/YYYY-MM-DD-<topic>
and LOOK at the -preview.jpg. Write 3 captions (-1.txt, -2.txt, -3.txt; each stands alone, mention that the
full picture is on the profile). Commit + push, then publish in order 3, 2, 1 (right tile first):
python3 tools/publish.py <prefix>-3.jpg <prefix>-3.txt --account qode (then -2, then -1). If any of the
three fails, stop and report which ones went out.
Then Threads: follow THREADS.md in the repo root with --account qode (carousel of the 3 tiles; skips itself if
QODE_THREADS_TOKEN is not set).
If the opening queue still has unposted items, the evening run may instead publish them, but only 3 at a
time (and only if at least 3 remain); otherwise skip the opening queue.

## Each scheduled run (general rules)
1. Fetch recent posts: GET https://<host>/v23.0/<ig_user_id>/media?fields=caption,timestamp&limit=60
   (Authorization: Bearer $QODE_IG_ACCESS_TOKEN). Do not repeat an idea or headline from those captions.
2. Opening queue (qode/posts/opening/post-02..05, single cards): see the evening-run note above; publish
   them only as a set of 3 in one evening run, never one by one in the morning.
3. Rotate panorama/Reel colour themes; do not repeat the same pillar in consecutive runs.
4. Reels: speech-free, no music added by us; Pak D may add music in the app.
5. Captions: Indonesian with light English tech terms, 60-150 words, 1-3 emoji,
   end with a question or call to action, then 5-7 hashtags, always #qode.
6. Rules: no politics, religion, fundraising, hype or financial/crypto advice, no security advice that could
   enable harm, no bashing of competitors, people or other tech stacks. Never claim Qode clients, projects,
   prices, team size, features or services beyond the facts listed under Content direction.
7. Commit and push to main before publishing (Meta fetches media from the commit's raw URL).
9. REPORT (Pak D, 2026-12-10): end every run with one reply to Pak D in Indonesian listing each post made
   this run: platform, type (Reel / post kiri, tengah, kanan), short topic, and its own link, e.g.
   "Instagram @qode.official, Reel Qshop: https://www.instagram.com/reel/...". Include every platform posted
   to in this run (Instagram today; Threads/LinkedIn/YouTube too if those are ever added). If the run skipped
   or failed, say so in the report with the reason.
8. If publishing fails (expired or invalid token = OAuthException code 190), do not retry in a loop; report it.

## LinkedIn (evening run only, after the Instagram panorama)
Follow qode/LINKEDIN.md: one LinkedIn post with today's 3 panorama tiles and a professional caption.
If QODE_LINKEDIN_TOKEN is missing, skip LinkedIn silently (mention it in one line of the report).
A LinkedIn failure never blocks or undoes the Instagram part.
