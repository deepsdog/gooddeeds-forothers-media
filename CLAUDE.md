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

On Saturday/Sunday (Jakarta date) skip this section: follow "Weekend story carousel" below.
Morning run:
1. python3 tools/ig_status.py and read feed_count (grid posts only; never use media_count, which also
   counts the daily no-feed Reels). If feed_count % 3 != 0 the grid is misaligned: set mode "align",
   publish ONE standalone single card (old style, steps under "Single card"), and stop. Do not start a panorama.
2. Else (mode "panorama"): write today's whole panorama now: a spec for tools/make_panorama.py
   {"theme","footer","tiles":[{"kicker","headline","body"} x3]} telling one idea left to right
   (tile 1 hook, tile 2 why/explanation, tile 3 the concrete action). Render:
   python3 tools/make_panorama.py spec.json posts/panorama/YYYY-MM-DD and LOOK at the -preview.jpg.
   Write 3 captions posts/panorama/YYYY-MM-DD-1.txt, -2.txt, -3.txt (rules under "Captions"); each must stand
   alone in the feed and say the full panorama is on the profile. Save the spec as YYYY-MM-DD-spec.json.
   Commit + push to main, then publish -3 and record it in the state file; commit + push again.
Midday run: read the state file. mode "panorama": publish -2 (only if -3 is published). mode "align" (or no
   state file): check feed_count (tools/ig_status.py); if % 3 != 0 publish one standalone single card, else publish nothing.
Evening run: mode "panorama": publish -1 (only if -2 is published). mode "align"/no state: same as midday.
Threads: after the evening run's Instagram part, follow THREADS.md (carousel of today's 3 tiles; skips itself
   if GOODDEEDS_THREADS_TOKEN is not set).
Never publish tiles out of order (3, then 2, then 1). If a tile failed earlier, the next run publishes the missing
tile first, still in order. Before publishing anything, check the recent media list: if the same file/caption is
already live, do not publish it again. Always git pull main first; commit + push before each publish
(publish.py uses the commit's raw URL).

## Weekend story carousel (Saturday + Sunday, Jakarta date; Pak D 2026-12-11; overrides "Panorama day" on weekends)
Pak D wants weekend feed posts as a multi-slide storytelling carousel with music. On Sat/Sun:
- 08:00 run: publish the day's story carousel. If posts/stories/YYYY-MM-DD-<topic>-NN.jpg + .txt exist (prepared and
  shown to Pak D earlier), publish those. Otherwise write one: spec for tools/make_story.js
  {"brand":"gooddeeds","theme","handle":"@gooddeeds_forothers","title","slides":[{"kind","kicker","headline","body","emoji"}]}
  6-8 slides: 1 "cover" (title, say "fiksi" if fictional), story slides that build one small scene (a person keeps a
  small promise / helps quietly, and later is trusted), optionally 1 "fact" slide (real finding, author + year), last
  "end" slide = the concrete weekend challenge. Same CONTENT DIRECTION and Rules as below; a fictional story must say
  it is fiction (slide 1 and caption), never presented as true. Render:
  node tools/make_story.js posts/stories/YYYY-MM-DD-<topic>.json posts/stories/YYYY-MM-DD-<topic>  (exits on overflow:
  shorten). LOOK at the -preview.jpg. Caption .txt per "Captions" (say "geser" / swipe; no "lihat profil/panorama").
  Commit spec, slides (not -preview.jpg) and txt, push main, then:
  python3 tools/publish.py --carousel <comma-separated -01..-NN.jpg> posts/stories/YYYY-MM-DD-<topic>.txt
  State file posts/panorama/YYYY-MM-DD-state.json {"mode":"story","published":{"story":permalink}}.
- 13:00 run: publish nothing. 18:00 run: Saturday nothing. Sunday: python3 tools/ig_status.py; if feed_count % 3 != 0,
  publish one more short story carousel (4-6 slides, different topic);
  if still % 3 != 0 after it, Monday's morning align mode fixes it. No Threads and no YouTube Short on weekends.
- Music: the API cannot attach music to carousels. Remind Pak D in the report that he can add a trending song himself
  in the Instagram app (open the post link, ⋯ > Edit > add/replace audio).
- Weekend Daily Reel (20:00): instead of a new Reel topic, turn today's story into a slideshow with music:
  python3 tools/make_story_reel.py posts/stories/YYYY-MM-DD-<topic>  -> <prefix>-reel.mp4 (check 2 frames with ffmpeg).
  Pick music: GET https://graph.facebook.com/v23.0/ig_audio?audio_type=music&user_id=<ig_user_id>[&search_query=calm|warm|acoustic]
  (no query = trending). Choose a calm, warm, instrumental-friendly track; no religious, political or explicit titles.
  Commit mp4 + caption txt (posts/reels/YYYY-MM-DD-<topic>.txt), push main, then
  python3 tools/publish.py posts/stories/YYYY-MM-DD-<topic>-reel.mp4 posts/reels/YYYY-MM-DD-<topic>.txt --no-feed --audio-id <id>
  Report the song title + artist. If the Audio API errors, publish without --audio-id and say so.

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

## Music on every Reel (Pak D 2026-12-14; all accounts)
Every Instagram Reel gets music: pick a track via GET /v23.0/ig_audio (see Weekend Daily Reel) and publish with
--audio-id <id>; report the song title + artist. If the Audio API errors, do not publish silently: report it.

## Daily Reel (~20:00 WIB, Pak D 2026-12-10; separate scheduled run, Reels tab only)
On Saturday/Sunday follow "Weekend story carousel" (Weekend Daily Reel) instead of steps 2-3 below.
One Instagram Reel per day, published with --no-feed so it never enters the grid (the panorama rows stay intact).
1. git pull main. python3 tools/ig_status.py: if reels_today is not empty, a Reel already went out today:
   publish nothing, report that Reel's link. Never publish a second Reel on the same Jakarta date.
2. If posts/reels/YYYY-MM-DD-*.mp4 + .txt for today exist, use them. Otherwise write a spec for
   tools/make_reel.py: {"theme","handle":"@gooddeeds_forothers","scenes":[{"kicker","headline","body",
   "seconds"}] x3-5,"outro"} (16-25 s; scene 1 = hook, last scene = the concrete action; no emoji, the
   font has none). Same CONTENT DIRECTION as below (kindness as reputation/trust), and pick an idea or
   finding that is NOT today's panorama/card topic and not in the recent captions. A "Tahukah kamu?" Reel
   names author + year on screen. Theme: not the same as the previous Reel.
   Render: python3 tools/make_reel.py posts/reels/YYYY-MM-DD-<topic>.json posts/reels/YYYY-MM-DD-<topic>.mp4
   (exits on text overflow: shorten). LOOK at the -scenes/*.png. Caption .txt per "Captions" below
   (no "lihat profil/panorama" wording).
3. Commit the json, mp4 and txt (not the -scenes folder) + push to main, then:
   python3 tools/publish.py posts/reels/YYYY-MM-DD-<topic>.mp4 posts/reels/YYYY-MM-DD-<topic>.txt --no-feed --audio-id <id>
4. Report per "Reporting" (platform Instagram, @gooddeeds_forothers, "Reel", WIB time, link).
   Token errors (OAuthException 190): report once, no retry loop. No YouTube/Threads for the Reel.

## Content (all runs)
1. Fetch recent posts: GET https://<host>/v23.0/<ig_user_id>/media?fields=caption,timestamp&limit=60
   (Authorization: Bearer $IG_ACCESS_TOKEN). Do not repeat an idea or headline from those captions.
2. CONTENT DIRECTION (Pak D, 2026-12-10, applies from the 12:55 run on 2026-12-10): the main theme is now
   kindness as reputation: helping others builds trust. Talk about merit systems, trust systems, honor systems,
   an "honor badge", and how good deeds convert into being seen as trustworthy (reputation as earned, slowly,
   by consistent small acts). Every post should carry this angle. Formats to rotate:
   - "Tantangan kebaikan": a small, concrete deed framed as earning trust (e.g. keep a small promise today).
   - "Tahukah kamu?": a real, verifiable finding on reciprocity, reputation or trust (e.g. indirect reciprocity,
     Nowak & Sigmund 1998/2005; image scoring; reputation in online marketplaces). Cite author + year; never
     invent studies, statistics or real platforms' rules.
   - "Renungan": reflections on honor, integrity, being reliable when nobody is watching.
   Keep it sincere: kindness is not a transaction; reputation is a by-product, not the goal. No financial,
   credit-score or crypto/token promises, no real company's rating system presented as endorsement.
   Older ideas ("Tantangan kebaikan" / "Tahukah kamu?" / "Renungan" on general kindness) only as the trust angle.
   Background notes: "Tantangan kebaikan" (a small, concrete, safe good deed), "Tahukah kamu?" (a real, verifiable finding on
   kindness/generosity, cite author + year; never invent studies or statistics), "Renungan" (short original
   reflection). Rotate themes: sunrise, sage, ocean, rose (never the same as the previous panorama).
3. Single card (align mode only): python3 tools/make_card.py spec.json posts/YYYY-MM-DD-<slot>.jpg, caption .txt.
4. Captions: Indonesian with light English accents, 60-150 words, 1-3 emoji, ending with a question or call to
   action, then 5-7 hashtags (always #gooddeeds and #kebaikankecil).
5. Rules: no politics, religion-specific preaching, fundraising requests, health/medical claims, real people's
   private stories, or invented "true stories". Nothing that could shame anyone.
6. Publish: python3 tools/publish.py <jpg> <txt> (no --account). Report the permalink in Indonesian.
7. If publishing fails (token expired = OAuthException code 190), do not retry in a loop; report the error.
