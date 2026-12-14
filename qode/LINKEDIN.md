# Qode LinkedIn (www.linkedin.com/in/qode/)

**Pak D (2026-12-15): post ONLY to the Company Page "Qode Official" (https://www.linkedin.com/company/qode-official/),
NEVER to his personal profile.** Page posts go through Buffer (connector), channel "Qode Official"
(service linkedin, type page, channel id 6b207fa8b77058c040c67e0a, Buffer org 6b1ece61b3bb1f8032c74e58).
tools/publish_linkedin.py posts as Dendy Asmara personally: it stays disabled ("paused": true in qode/linkedin.json)
and must not be used for publishing. Only Pak D may change that. Old personal posts (10-11 Dec) stay up.

## Daily Page post via Buffer (~19:25 WIB, after the Qode evening panorama)
1. Skip if qode/posts/linkedin/log.jsonl already has today's Jakarta date.
2. Take today's Qode material: the 3 panorama tiles qode/posts/panorama/YYYY-MM-DD-*-1/2/3.jpg (or
   qode/posts/scheduled/YYYY-MM-DD/panorama-1/2/3.jpg). If there is no new panorama, use today's Reel mp4
   (qode/posts/reels/YYYY-MM-DD-*.mp4). Nothing new: skip and say so.
3. Write qode/posts/linkedin/YYYY-MM-DD-<topic>.txt (caption rules below), commit + push to main.
4. Buffer upload_asset with the raw.githubusercontent.com URL of each file (order 1, 2, 3), then create_post
   on the channel above, mode shareNow, schedulingType automatic. get_post until status "sent" and take
   externalLink as the permalink. Append {"date","topic","url","via":"buffer-page"} to log.jsonl, commit + push.
5. Report in Indonesian: LinkedIn, Page Qode Official, type, WIB time, link. A failure: exact error, no retry loop.

Pak D (2026-12-10): Qode already has a LinkedIn profile at https://www.linkedin.com/in/qode/ ; Claude manages it.
It is a personal-profile URL (/in/), so posts go out as a member post (author urn:li:person:...),
scope w_member_social ("Share on LinkedIn" product, self-serve, no review).
If Pak D later moves to a Company Page (/company/...), set author_urn to urn:li:organization:<id> and use
a token with w_organization_social (Community Management API product, needs LinkedIn review).

## Environment
- Token: env var QODE_LINKEDIN_TOKEN (member token, valid 60 days). Config: qode/linkedin.json.
- Hosts: api.linkedin.com, www.linkedin.com (allowed on the Default environment since 2026-12-10).
- Check: python3 tools/publish_linkedin.py --account qode --whoami
  If author_urn is SET_ME, commit the printed urn into qode/linkedin.json.
- HTTP 401 = token expired: report once in Indonesian ("token LinkedIn kedaluwarsa, buat ulang lewat
  token generator") and stop. Never print the token.

## What to post (part of the Qode evening run, after the Instagram panorama)
One LinkedIn post per day, reusing today's Qode panorama tiles:
  python3 tools/publish_linkedin.py --account qode qode/posts/linkedin/YYYY-MM-DD-<topic>.txt \
      <prefix>-1.jpg <prefix>-2.jpg <prefix>-3.jpg
(left, middle, right: LinkedIn shows them as one multi-image post, read in that order).
If no panorama was made today (e.g. the opening queue went out instead), post those 3 images the same way;
if there are no new images at all, skip LinkedIn for the day.
Skip if qode/posts/linkedin/log.jsonl already has a line for today (Jakarta date).
After publishing append {"date","topic","url"} to qode/posts/linkedin/log.jsonl, commit and push.

## Caption rules (LinkedIn is B2B: owners, managers, decision makers)
- Professional, Indonesian with natural English business terms. 80-200 words. Max 1 emoji (or none).
- Structure: a one-line hook, 2-4 short paragraphs or a 3-point list on the business benefit,
  closing line with a CTA ("Diskusikan kebutuhan bisnis Anda dengan tim Qode: kirim pesan ke kami.").
- 3-5 hashtags at the end, always #Qode (e.g. #DigitalTransformation #UMKM #BisnisDigital #SmartBusiness).
- Do not say "lihat profil" or refer to the Instagram grid; the post must stand alone.
- Same fact rules as qode/RUNBOOK.md and qode/FACTS.md: no prices, client or bank names, rankings,
  user counts, or capabilities beyond FACTS.md. Qscale: never name a bank or client.
