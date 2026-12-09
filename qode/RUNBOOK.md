# Qode Instagram auto-posting run guide

Qode is a developer and technology solutions company. Account: @qode.official. Owner: Pak D (Indonesian).
Schedule: daily ~09:00 and ~19:00 WIB (one post per run). This guide replaces the root CLAUDE.md for qode runs.

## Environment
Needs env var QODE_IG_ACCESS_TOKEN (EAA token, host graph.facebook.com; IGAA token, host graph.instagram.com)
and network access to that host. If missing, report it and stop. IG user id and username are in qode/config.json;
if ig_user_id is SET_ME, publish.py looks it up and prints it: commit it to qode/config.json.

## Each scheduled run
1. Fetch recent posts: GET https://<host>/v23.0/<ig_user_id>/media?fields=caption,timestamp&limit=60
   (Authorization: Bearer $QODE_IG_ACCESS_TOKEN). Do not repeat an idea or headline from those captions.
2. Opening queue first: for qode/posts/opening/post-01 ... post-03 in order, if the first line of its .txt
   does not appear in any recent caption, publish that one (steps 6-7 with its files) and stop.
3. Otherwise make one new post. Formats:
   - Morning (am): "Tech tip" (a practical, correct tip for developers or tech users; optional short code
     snippet, max ~6 lines, test that it is correct) or "Tahukah kamu?" (a real, verifiable tech/computing
     fact; cite source org/author + year in the caption; never invent facts, dates or statistics).
   - Evening (pm): "Dev talk" (short original reflection on software craft, teamwork, product, learning)
     or "Tanya dev" (a question or poll-style prompt to the audience).
   Rotate themes: midnight, cobalt, violet, terminal.
4. Write spec JSON and render: python3 qode/tools/make_card.py spec.json qode/posts/YYYY-MM-DD-am|pm.jpg
   spec: {"theme","kicker","headline","body","code" (optional),"footer"}. It exits on text overflow;
   shorten and retry. Look at the image before posting.
5. Caption qode/posts/YYYY-MM-DD-am|pm.txt: Indonesian with light English tech terms, 60-150 words, 1-3 emoji,
   end with a question or call to action, then 5-7 hashtags, always #qode.
6. Rules: no politics, religion, fundraising, hype or financial/crypto advice, no security advice that could
   enable harm, no bashing of competitors, people or other tech stacks. Never claim Qode clients, projects,
   prices, team size or services beyond "developer and technology solutions" unless Pak D provided them.
7. Commit image + caption and push (main if allowed, otherwise your branch); then
   python3 tools/publish.py <jpg> <txt> --account qode from that commit. Report the permalink.
8. If publishing fails (expired or invalid token = OAuthException code 190), do not retry in a loop; report it.
