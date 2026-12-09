# gooddeeds_forothers media repo

Kumpaw Instagram runs: follow kumpaw/RUNBOOK.md instead of this file.
Qode Instagram runs: follow qode/RUNBOOK.md instead of this file.

Public storage for Instagram post images of @gooddeeds_forothers, plus the tools that publish them.
Owner: Pak D (writes Indonesian). Two posts per day, ~06:45 and ~18:45 WIB.

## Environment
Needs the IG_ACCESS_TOKEN env var and network access to graph.instagram.com (IGAA token) or graph.facebook.com (EAA token from Meta Unified login). IG user id is in config.json. If either is missing, report it and stop.

## Each scheduled run
1. Fetch recent posts: GET https://<host>/v23.0/<ig_user_id>/media (host as above)?fields=caption,timestamp&limit=60 (Authorization: Bearer $IG_ACCESS_TOKEN). Do not repeat an idea or headline from those captions.
2. Morning slot: "Tantangan kebaikan" (a small, concrete, safe good deed for today) or "Tahukah kamu?" (a real, verifiable finding on kindness/generosity, cite author + year; never invent studies or statistics). Evening slot: "Renungan" (short original reflection) or a gentle question to the audience. Rotate themes: sunrise, sage, ocean, rose.
3. Write a spec JSON and render: python3 tools/make_card.py spec.json posts/YYYY-MM-DD-am|pm.jpg (it exits on text overflow; shorten and retry). Look at the image before posting.
4. Caption in Indonesian with light English accents, 60-150 words, 1-3 emoji, ending with a question or call to action, then 5-7 hashtags (always #gooddeeds and #kebaikankecil). Save as posts/YYYY-MM-DD-am|pm.txt.
5. Rules: no politics, religion-specific preaching, fundraising requests, health/medical claims, real people's private stories, or invented "true stories". Nothing that could shame anyone.
6. Commit image + caption and push (main if allowed, otherwise your branch); then python3 tools/publish.py <jpg> <txt> from that commit. Report the permalink.
7. If publishing fails (token expired = OAuthException code 190), do not retry in a loop; report the error.
