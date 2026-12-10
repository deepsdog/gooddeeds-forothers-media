# gooddeeds_forothers media repo

Kumpaw Instagram runs: follow kumpaw/RUNBOOK.md instead of this file.
Qode Instagram runs: follow qode/RUNBOOK.md instead of this file.
Kumpaw TikTok runs: follow kumpaw/TIKTOK.md instead of this file.

## Reporting (Pak D, 2026-12-10; applies to EVERY account in this repo: gooddeeds, kumpaw, qode, any platform)
Every scheduled run ends with one reply in its thread, in Indonesian, listing each item it published:
platform (Instagram/Threads/YouTube/TikTok), account (@...), what went out (e.g. "panorama kanan 3/3", "post tunggal",
"Reel"), the Jakarta time, and the direct link (permalink) for each one. If nothing was published, say so and why.
If something failed, give the exact error (never a token). Never end a run without this report.

Public storage for Instagram post images of @gooddeeds_forothers, plus the tools that publish them.
Owner: Pak D (writes Indonesian). Since 2026-12-10 (Pak D): 3 posts per day at ~08:00, ~13:00 and ~18:00 WIB
that together form one panorama row in the profile grid.

## Environment
Needs the IG_ACCESS_TOKEN env var and network access to graph.instagram.com (IGAA token) or graph.facebook.com
(EAA token from Meta Unified login). IG user id is in config.json. If either is missing, report it and stop.

## Panorama day (how the 3 slots work)
The grid shows newest first, left to right, 3 per row. So the tiles go up right tile first:
morning slot publishes <prefix>-3.jpg (right), midday slot -2 (middle), evening slot -1 (left).
Slot = Jakarta time (Asia/Jakarta): before 11:00 morning, 11:00-15:59 midday, from 16:00 evening.
State file: posts/panorama/YYYY-MM-DD-state.json, {"published": {"3": permalink, ...}, "mode": "panorama"|"align"}.

Morning run:
1. GET /<ig_user_id>?fields=media_count. If media_count % 3 != 0 the grid is misaligned: set mode "align",
   publish ONE standalone single card (old style, steps under "Single card"), and stop. Do not start a panorama.
2. Else (mode "panorama"): write today's whole panorama now: a spec for tools/make_panorama.py
   {"theme","footer","tiles":[{"kicker","headline","body"} x3]} telling one idea left to right
   (tile 1 hook, tile 2 why/explanation, tile 3 the concrete action). Render:
   python3 tools/make_panorama.py spec.json posts/panorama/YYYY-MM-DD and LOOK at the -preview.jpg.
   Write 3 captions posts/panorama/YYYY-MM-DD-1.txt, -2.txt, -3.txt (rules under "Captions"); each must stand
   alone in the feed and say the full panorama is on the profile. Save the spec as YYYY-MM-DD-spec.json.
   Commit + push to main, then publish -3 and record it in the state file; commit + push again.
Midday run: read the state file. mode "panorama": publish -2 (only if -3 is published). mode "align" (or no
   state file): check media_count; if % 3 != 0 publish one standalone single card, else publish nothing.
Evening run: mode "panorama": publish -1 (only if -2 is published). mode "align"/no state: same as midday.
Threads: after the evening run's Instagram part, follow THREADS.md (carousel of today's 3 tiles; skips itself
   if GOODDEEDS_THREADS_TOKEN is not set).
Never publish tiles out of order (3, then 2, then 1). If a tile failed earlier, the next run publishes the missing
tile first, still in order. Before publishing anything, check the recent media list: if the same file/caption is
already live, do not publish it again. Always git pull main first; commit + push before each publish
(publish.py uses the commit's raw URL).

## YouTube Shorts (evening run, after tile -1 is published; panorama mode only)
1. python3 tools/make_short.py posts/panorama/YYYY-MM-DD posts/panorama/YYYY-MM-DD-short.mp4 --handle @gooddeeds_forothers
   (do not commit the mp4; it is rebuilt from the tiles). Check 2 frames with ffmpeg.
2. Write posts/panorama/YYYY-MM-DD-yt.txt: first line "TITLE: <hook, max 90 chars>", then a 40-120 word
   Indonesian description of the whole idea (no "lihat profil/grid" wording; you may invite people to follow
   @gooddeeds_forothers on Instagram), then the hashtags from the captions.
3. python3 tools/yt_upload.py posts/panorama/YYYY-MM-DD-short.mp4 posts/panorama/YYYY-MM-DD-yt.txt
   Then commit + push the -yt.txt and youtube-uploads.json. Report the Shorts link.
4. "YOUTUBE SKIPPED" = not set up yet: just mention it. Any YouTube error must not block or undo Instagram;
   no retry loops (invalid_grant = token revoked, quotaExceeded = try next day).

## Content (all runs)
1. Fetch recent posts: GET https://<host>/v23.0/<ig_user_id>/media?fields=caption,timestamp&limit=60
   (Authorization: Bearer $IG_ACCESS_TOKEN). Do not repeat an idea or headline from those captions.
2. Ideas: "Tantangan kebaikan" (a small, concrete, safe good deed), "Tahukah kamu?" (a real, verifiable finding on
   kindness/generosity, cite author + year; never invent studies or statistics), "Renungan" (short original
   reflection). Rotate themes: sunrise, sage, ocean, rose (never the same as the previous panorama).
3. Single card (align mode only): python3 tools/make_card.py spec.json posts/YYYY-MM-DD-<slot>.jpg, caption .txt.
4. Captions: Indonesian with light English accents, 60-150 words, 1-3 emoji, ending with a question or call to
   action, then 5-7 hashtags (always #gooddeeds and #kebaikankecil).
5. Rules: no politics, religion-specific preaching, fundraising requests, health/medical claims, real people's
   private stories, or invented "true stories". Nothing that could shame anyone.
6. Publish: python3 tools/publish.py <jpg> <txt> (no --account). Report the permalink in Indonesian.
7. If publishing fails (token expired = OAuthException code 190), do not retry in a loop; report the error.
