# Qode Instagram auto-posting run guide

Qode is a developer and technology solutions company. Account: @qode.official. Owner: Pak D (Indonesian).

## Content direction (Pak D, 2026-12-10): posts are about Qode's own products and services
Facts you may use (from Pak D; do not add features, prices, client names, numbers or links beyond these):
- Qode Card: a smart card holding your business-card profile plus any information you want to share.
  Through the Qode platform you create and arrange its content freely to share information.
  Also via a QR code you generate yourself on the Qode platform.
- Qode Solutions: all-around services to optimise companies, from company establishment (pendirian
  perusahaan) to building digital systems that enhance the business.
- Qscale: Qode's smart scale, used by one of the largest state-owned banks in Indonesia for gold recording.
  Never name the bank; always say "salah satu bank negara terbesar di Indonesia".
Rotate the pillars: Qode Card, QR code on the Qode platform, Qode Solutions (pendirian / sistem digital),
Qscale, and use-case posts (e.g. who benefits from Qode Card at events, how a digital system helps an
SME) that tie back to a Qode offering. CTA: "DM kami". General tech tips only rarely, and tied to Qode.
Schedule: daily ~09:00 and ~19:00 WIB (one post per run). This guide replaces the root CLAUDE.md for qode runs.

## Environment
Needs env var QODE_IG_ACCESS_TOKEN (EAA token, host graph.facebook.com; IGAA token, host graph.instagram.com)
and network access to that host. If missing, report it and stop. IG user id and username are in qode/config.json;
if ig_user_id is SET_ME, publish.py looks it up and prints it: commit it to qode/config.json.

## Each scheduled run
1. Fetch recent posts: GET https://<host>/v23.0/<ig_user_id>/media?fields=caption,timestamp&limit=60
   (Authorization: Bearer $QODE_IG_ACCESS_TOKEN). Do not repeat an idea or headline from those captions.
2. Opening queue first: for qode/posts/opening/post-01 ... post-05 in order, if the first line of its .txt
   does not appear in any recent caption, publish that one (steps 6-7 with its files) and stop.
3. Otherwise make one new post. Formats:
   - Morning (am): a product/service post from the pillars above (benefit-led, concrete use case).
   - Evening (pm): a lighter angle on the same pillars: a question to the audience, a scenario
     ("bayangkan kamu di pameran..."), or why digitalising a process matters, ending with a Qode CTA.
   Do not repeat the same pillar two posts in a row.
   Rotate themes: midnight, cobalt, violet, terminal.
4. Write spec JSON and render: python3 qode/tools/make_card.py spec.json qode/posts/YYYY-MM-DD-am|pm.jpg
   spec: {"theme","kicker","headline","body","code" (optional),"footer"}. It exits on text overflow;
   shorten and retry. Look at the image before posting.
5. Caption qode/posts/YYYY-MM-DD-am|pm.txt: Indonesian with light English tech terms, 60-150 words, 1-3 emoji,
   end with a question or call to action, then 5-7 hashtags, always #qode.
6. Rules: no politics, religion, fundraising, hype or financial/crypto advice, no security advice that could
   enable harm, no bashing of competitors, people or other tech stacks. Never claim Qode clients, projects,
   prices, team size, features or services beyond the facts listed under Content direction.
7. Commit image + caption and push (main if allowed, otherwise your branch); then
   python3 tools/publish.py <jpg> <txt> --account qode from that commit. Report the permalink.
8. If publishing fails (expired or invalid token = OAuthException code 190), do not retry in a loop; report it.
