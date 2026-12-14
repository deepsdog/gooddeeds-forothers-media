# Kumpaw Instagram auto-posting run guide

Kumpaw is a pet app (Flutter, repo deepsdog/pet-app-alpha, web https://deepsdog.github.io/pet-app-alpha/).
Brand (new since 2026-12-13, Pak D): yellow "K" app icon + lowercase "kumpaw" wordmark, mascot = an orange tabby cat and a
cream puppy hugging a heart, tagline "Kumpul bareng anabul". Palette yellow #FFC93C, brown #4A2C1A, orange #F28C38, cream #FFF6E5.
All renderers take it from kumpaw/tools/brand.js + kumpaw/assets/ (logo-horizontal.png, mascot.png, icon-k.png, fonts/).
The old teal look (bakpau, pug, British Shorthair; kumpaw/assets/fg.svg) is retired: do not use or describe it. Owner: Pak D (Indonesian).
Account: @kumpaw.app. Schedule: daily 08:00, 13:00 and 18:00 WIB, one panorama piece per run. This guide replaces the root CLAUDE.md (that one is for @gooddeeds_forothers).

## Environment
Needs env var KUMPAW_IG_ACCESS_TOKEN (EAA token, host graph.facebook.com; IGAA token, host graph.instagram.com)
and network access to that host. If missing, report it and stop. IG user id and username are in kumpaw/config.json;
if ig_user_id is SET_ME, publish.py looks it up and prints it: commit it to kumpaw/config.json.

## Grid rule: one panorama per day
Every day is one 3-piece panorama that fills one profile grid row: piece -1 (left), -2 (middle), -3 (right)
of kumpaw/posts/YYYY-MM-DD-{1,2,3}.jpg/.txt. Publish order: 08:00 WIB piece 3, 13:00 piece 2, 18:00 piece 1,
so the row reads left to right once all three are up. Never post anything else to the feed: one extra or
missing post shifts every row. (The daily Reel below is fine: it is published with --no-feed and stays
out of the grid.) Each piece must still make sense alone (own headline and caption).

## Weekend story carousel (Saturday + Sunday, Jakarta date; Pak D 2026-12-11; overrides the grid rule on weekends)
Pak D wants weekend feed posts as a multi-slide storytelling carousel with music. On Sat/Sun:
- 08:00 run: publish the day's story carousel. If kumpaw/stories/YYYY-MM-DD-<topic>-NN.jpg + .txt exist (prepared and
  shown to Pak D earlier), publish those. Otherwise write one: spec for tools/make_story.js
  {"brand":"kumpaw","theme":"cream|sunny","handle":"@kumpaw.app","title","slides":[{"kind","kicker","headline","body","emoji"}]}
  6-8 slides: 1 "cover" (title, say "fiksi" if fictional), story slides that build one small scene (anabul life, the new mascots (orange cat + cream puppy) welcome, other anabul characters fine; general safe care tips, "tanya dokter hewan" for health)
  optionally 1 "Tahukah kamu?" fact slide (source + year), last
  "end" slide = call to action (existing Kumpaw features only). Same content rules as step 4-7 above; a fictional story must say
  it is fiction (slide 1 and caption), never presented as true. Render:
  node tools/make_story.js kumpaw/stories/YYYY-MM-DD-<topic>.json kumpaw/stories/YYYY-MM-DD-<topic>  (exits on overflow:
  shorten). LOOK at the -preview.jpg. Caption .txt per step 6 (say "geser" / swipe; no "lihat profil/panorama").
  Commit spec, slides (not -preview.jpg) and txt, push main, then:
  python3 tools/publish.py --carousel <comma-separated -01..-NN.jpg> kumpaw/stories/YYYY-MM-DD-<topic>.txt --account kumpaw
  Dedupe via the recent media list (same first caption line = already published).
- 13:00 run: publish nothing. 18:00 run: Saturday nothing. Sunday: python3 tools/ig_status.py --account kumpaw; if feed_count % 3 != 0,
  publish one more short story carousel (4-6 slides, different topic);
  if still % 3 != 0 after it, note it in the report (Monday rows will be offset). No Threads and no YouTube Short on weekends.
- Music: the API cannot attach music to carousels. Remind Pak D in the report that he can add a trending song himself
  in the Instagram app (open the post link, ⋯ > Edit > add/replace audio).
- Weekend Daily Reel (20:00; replaces the TikTok-video Reel on Instagram only, TikTok unchanged): instead of a new Reel topic, turn today's story into a slideshow with music:
  python3 tools/make_story_reel.py kumpaw/stories/YYYY-MM-DD-<topic>  -> <prefix>-reel.mp4 (check 2 frames with ffmpeg).
  Pick music: GET https://graph.facebook.com/v23.0/ig_audio?audio_type=music&user_id=<ig_user_id>[&search_query=happy|playful|cute]
  (no query = trending). Choose a cheerful, playful track; no religious, political or explicit titles.
  Commit mp4 + caption txt (kumpaw/reels/YYYY-MM-DD-<topic>.txt), push main, then
  python3 tools/publish.py kumpaw/stories/YYYY-MM-DD-<topic>-reel.mp4 kumpaw/reels/YYYY-MM-DD-<topic>.txt --no-feed --audio-id <id> --account kumpaw
  Report the song title + artist. If the Audio API errors, publish without --audio-id and say so.

## YouTube Shorts (18:00 run only, after piece 1 is published)
1. python3 tools/make_short.py kumpaw/posts/YYYY-MM-DD kumpaw/posts/YYYY-MM-DD-short.mp4 --handle @kumpaw.app
   (needs all 3 pieces; do not commit the mp4). Check 2 frames with ffmpeg.
2. Write kumpaw/posts/YYYY-MM-DD-yt.txt: first line "TITLE: <hook, max 90 chars>", then a 40-120 word
   description of the day's theme (casual, "anabul"; no "lihat profil/grid" wording; may invite people to
   follow @kumpaw.app on Instagram and try the web app link), then the day's hashtags.
3. python3 tools/yt_upload.py kumpaw/posts/YYYY-MM-DD-short.mp4 kumpaw/posts/YYYY-MM-DD-yt.txt --account kumpaw
   Then commit + push the -yt.txt and kumpaw/youtube-uploads.json. Report the Shorts link.
4. "YOUTUBE SKIPPED" = not set up yet: just mention it. A YouTube error never blocks Instagram; no retry
   loops (invalid_grant = token revoked, quotaExceeded = try next day).

## Each scheduled run
0. Saturday/Sunday (Jakarta date): follow "Weekend story carousel" above instead of the steps below.
1. Slot by Jakarta time: before 11:00 = piece 3; 11:00-15:59 = piece 2; from 16:00 = piece 1.
2. Fetch recent posts: GET https://<host>/v23.0/<ig_user_id>/media?fields=caption,timestamp&limit=60
   (Authorization: Bearer the token above). If the first line of today's piece caption is already there,
   it was published: stop. Do not repeat an idea or headline from those captions when writing new ones.
3. If today's files exist (prepared earlier), publish this slot's piece (step 7). Otherwise create today's
   whole panorama first (steps 4-6), commit all six files, then publish this slot's piece.
4. Pick three related topics (a theme for the day), one per piece. Formats:
   - "Tips anabul": a practical, general, safe care tip (grooming, play, enrichment, travel, heat, first days
     with a new pet). No dosage, diagnosis or medical claims; for health topics say "tanya dokter hewan".
   - "Tahukah kamu?": a real, verifiable fact about cats or dogs; cite source (author/org + year). Never invent.
   - "Fitur Kumpaw": spotlight a feature that EXISTS in the app (pet profile with photos and pedigree details,
     owner profile, map of nearby pets by approximate area only with species filter, friend requests,
     chat between accepted friends, block and report, delete account). Check README/CHANGELOG of
     deepsdog/pet-app-alpha if unsure. Never promise roadmap features or dates; the app is a closed alpha.
   - "Tanya anabul lovers": a light question or poll-style prompt, mascot humour welcome.
   Alternate style "cream" and "sunny" (yellow) day by day ("teal" still works and means sunny).
5. Write spec JSON and render: node kumpaw/tools/make_panorama.js spec.json kumpaw/posts/YYYY-MM-DD
   spec: {"style", "tiles": [left, middle, right]}, tile = {"kicker","headline" (<br>, max 2 short lines),
   "body","items":[[emoji,text]] (max 3, none on the middle tile)}. The mascots sit on the middle tile, so keep
   its text short. It exits on text overflow; shorten and retry. Look at all three images side by side.
6. Captions YYYY-MM-DD-{1,2,3}.txt: Indonesian, casual ("anabul", "kamu"), 40-130 words, 1-4 emoji,
   end with a question or call to action, then 5-7 hashtags, always #Kumpaw and #anabul. The evening piece
   (-1) may invite people to view the full panorama on the profile.
7. Rules: no politics, religion, fundraising, medical claims, real people's private stories, invented
   testimonials or user counts, no shaming of breeds or owners, no buying or selling animals.
8. Commit and push (main if allowed, otherwise your branch); then from that commit:
   python3 tools/publish.py kumpaw/posts/YYYY-MM-DD-N.jpg kumpaw/posts/YYYY-MM-DD-N.txt --account kumpaw
   Report the permalink.
9. If publishing fails (expired or invalid token = OAuthException code 190), do not retry in a loop; report it.
   Catch-up rule (2026-12-14): never publish out of order (3, then 2, then 1). Before publishing this slot's piece,
   check the recent media list for today's earlier pieces; if one is missing (an earlier run failed), publish the
   missing piece(s) first, in order, then this slot's piece. Say in the report which pieces were caught up.
10. Evening slot only (piece 1), after the Instagram step: follow THREADS.md in the repo root with --account kumpaw
   (carousel of today's 3 pieces; skips itself if KUMPAW_THREADS_TOKEN is not set).

## Report (required, Pak D 2026-12-10)
Every scheduled run ends with one reply to Pak D in Indonesian in its thread, even when nothing was published:
- for each post published this run: platform (Instagram @kumpaw.app; add Threads, YouTube or TikTok only if
  this run actually posted there), which panorama piece (kanan/tengah/kiri), headline, time in WIB, and the
  permalink as a clickable link;
- if nothing was published or a step failed: what happened and what (if anything) Pak D needs to do.

## Daily Reel (~20:00 WIB, Pak D 2026-12-10; separate scheduled run, Reels tab only)
On Saturday/Sunday follow "Weekend story carousel" (Weekend Daily Reel) instead of steps 2-3 below.
One Instagram Reel per day on @kumpaw.app, published with --no-feed so it never enters the grid.
1. git pull main. python3 tools/ig_status.py --account kumpaw: if reels_today is not empty, a Reel already
   went out today: publish nothing, report that Reel's link. Never two Reels on one Jakarta date.
2. Video: the day's vertical video kumpaw/tiktok/YYYY-MM-DD.mp4 (the same video serves TikTok). If it does
   not exist, create it exactly as kumpaw/TIKTOK.md steps 2-3 say (spec, render, LOOK at the scenes, TikTok
   caption .txt). Its topic should differ from today's panorama topic where possible.
3. Instagram caption kumpaw/reels/YYYY-MM-DD.txt: rules of step 6 above (40-130 words, casual, 1-4 emoji,
   question or CTA, 5-7 hashtags incl. #Kumpaw and #anabul; no #fyp; no "lihat panorama" wording).
4. Commit + push to main, then:
   python3 tools/publish.py kumpaw/tiktok/YYYY-MM-DD.mp4 kumpaw/reels/YYYY-MM-DD.txt --account kumpaw --no-feed
5. Report (section above): Instagram @kumpaw.app, "Reel", topic, WIB time, link. OAuthException 190: report
   once, no retry loop. Do not post to TikTok, Threads or YouTube in this run.

## Affiliate (Pak D 2026-12-14; OFF until kumpaw/affiliate.json has "enabled": true)
Pak D owns the affiliate accounts (Shopee Affiliate first; TikTok Shop / Lazada later) and their payouts. Claude never
signs up, logs in, or touches bank/KTP/tax data. Links live in kumpaw/affiliate.json (products with active=true).
- If enabled is false or no product is active: no affiliate content anywhere. Stop reading this section.
- Link page: python3 kumpaw/tools/make_affiliate_page.py rebuilds docs/kumpaw/rekomendasi.html
  (https://deepsdog.github.io/gooddeeds-forothers-media/kumpaw/rekomendasi.html), which Pak D puts in the IG/TikTok bio.
  Rebuild + commit whenever affiliate.json changes.
- Where: only the Daily Reel (no-feed), at most max_affiliate_reels_per_week (default 2, never two days in a row).
  Never in the panorama grid pieces, weekend story carousels, Threads or YouTube.
- Content: the Reel stays a real "Tips anabul" (e.g. play, enrichment, grooming routine); the product is one helpful
  example, not the topic. Only toys, scratchers, cat trees, beds, crates/playpens (as a calm safe space, never as punishment or for breeding), bowls, litter/boxes, carriers, grooming tools, leashes, and
  ordinary food without health claims. Never medicine, supplements, vitamins, flea/worm treatments, or animals for sale.
  No prices, discounts, "termurah", stock, or anything Claude cannot verify; no fake reviews or "dipakai tim Kumpaw".
- Disclosure (required): caption line 1 starts with "#iklan" and the caption contains
  "Link afiliasi: Kumpaw dapat komisi kecil kalau kamu beli lewat link di bio, tanpa biaya tambahan buat kamu."
  Add #iklan to the hashtags too. CTA: "Link produk ada di bio (Rekomendasi Kumpaw)". Captions cannot hold clickable links on IG.
- Report: mark the Reel "Reel (afiliasi: <product id>)".
