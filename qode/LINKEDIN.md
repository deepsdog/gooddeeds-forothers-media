# Qode LinkedIn (www.linkedin.com/in/qode/)

**PAUSED since 2026-12-11 09:14 WIB (Pak D): no automatic LinkedIn posts until he says to resume.**
qode/linkedin.json "paused": true; publish_linkedin.py then exits without posting. Only Pak D may lift it.
Posts already live stay up.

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
