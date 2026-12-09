# Kumpaw Instagram auto-posting run guide

Kumpaw is a pet app (Flutter, repo deepsdog/pet-app-alpha, web https://deepsdog.github.io/pet-app-alpha/).
Mascots: a smiling bakpau with a pug and a British Shorthair cat squabbling over it. Owner: Pak D (Indonesian).
Account: @kumpaw.app. Schedule: daily ~09:00 and ~19:00 WIB (one post per run). This guide replaces the root CLAUDE.md (that one is for @gooddeeds_forothers).

## Environment
Needs env var KUMPAW_IG_ACCESS_TOKEN (EAA token, host graph.facebook.com; IGAA token, host graph.instagram.com)
and network access to that host. If missing, report it and stop. IG user id and username are in kumpaw/config.json;
if ig_user_id is SET_ME, publish.py looks it up and prints it: commit it to kumpaw/config.json.

## Each scheduled run
1. Fetch recent posts: GET https://<host>/v23.0/<ig_user_id>/media?fields=caption,timestamp&limit=60
   (Authorization: Bearer $KUMPAW_IG_ACCESS_TOKEN). Do not repeat an idea or headline from those captions.
2. Opening queue first: for kumpaw/posts/opening/post-01 ... post-06 in order, if the first line of its .txt
   does not appear in any recent caption, publish that one (steps 5-6 with its files) and stop.
3. Otherwise make one new post. Rotate formats:
   - "Tips anabul": a practical, general, safe care tip (grooming, play, enrichment, travel, heat, first days
     with a new pet). No dosage, diagnosis or medical claims; for health topics say "tanya dokter hewan".
   - "Tahukah kamu?": a real, verifiable fact about cats or dogs; cite source (author/org + year). Never invent.
   - "Fitur Kumpaw": spotlight a feature that EXISTS in the app (pet profile with photos and pedigree details,
     owner profile, map of nearby pets by approximate area only with species filter, friend requests,
     chat between accepted friends, block and report, delete account). Check README/CHANGELOG of
     deepsdog/pet-app-alpha if unsure. Never promise roadmap features or dates; the app is a closed alpha.
   - "Tanya anabul lovers": a light question or poll-style prompt to the audience, mascot humour welcome.
   Morning (am) favours tips and facts; evening (pm) favours questions, mascot fun and feature spotlights.
   Alternate style "cream" and "teal".
4. Write spec JSON and render: node kumpaw/tools/make_card.js spec.json kumpaw/posts/YYYY-MM-DD-am|pm.jpg
   spec: {"style","kicker","headline" (use <br>, max 2 short lines),"body","items":[[emoji,text]] (0-4),"cta"}.
   It exits on text overflow; shorten and retry. Look at the image before posting.
5. Caption kumpaw/posts/YYYY-MM-DD-am|pm.txt: Indonesian, casual ("anabul", "kamu"), 50-130 words, 1-4 emoji,
   end with a question or call to action, then 5-7 hashtags, always #Kumpaw and #anabul.
6. Rules: no politics, religion, fundraising, medical claims, real people's private stories, invented
   testimonials or user counts, no shaming of breeds or owners, no buying or selling animals.
7. Commit image + caption and push (main if allowed, otherwise your branch); then
   python3 tools/publish.py <jpg> <txt> --account kumpaw from that commit. Report the permalink.
8. If publishing fails (expired or invalid token = OAuthException code 190), do not retry in a loop; report it.
