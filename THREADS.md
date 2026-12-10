# Threads auto-posting (all three accounts)

Accounts: @gooddeeds_forothers, @qode.official, @kumpaw.app on Threads (same handles as Instagram).
Tool: python3 tools/publish_threads.py (see its docstring). Host graph.threads.net (allowed on Default env).
Token env vars (Threads long-lived user tokens, 60 days, from Meta app "Good deeds" > Threads use case):
GOODDEEDS_THREADS_TOKEN (root config), QODE_THREADS_TOKEN (--account qode), KUMPAW_THREADS_TOKEN (--account kumpaw).
If the account's token env var is not set, the tool prints SKIP: skip all Threads steps silently, Instagram
work is unaffected.

## When: once per day per account, in the EVENING run, after the Instagram part is finished
(gooddeeds and kumpaw: after tile -1 is published; qode: after the 3 panorama posts are published).
Threads never blocks or changes the Instagram schedule. If Instagram failed, still post to Threads only if
today's 3 tiles exist.

## What: one carousel of today's 3 panorama tiles, left to right
1. python3 tools/publish_threads.py --recent [--account X]; if today's Threads post is already there, stop.
   Do not repeat an idea from recent Threads posts.
2. Write <prefix>-threads.txt next to today's tiles (prefix as in that account's runbook):
   max 480 characters, conversational, same topic as today's panorama but NOT a copy of the IG captions.
   Shape: a hook line, 2-4 short lines of substance, end with a question to invite replies, 0-2 emoji,
   at most 1 hashtag (Threads uses one topic tag): gooddeeds #kebaikankecil, qode #qode, kumpaw #anabul.
   Same content rules as that account's runbook (qode: only qode/FACTS.md facts, Qscale never names a bank,
   no prices or "#1" claims; kumpaw: only existing app features; gooddeeds: no invented studies).
3. Commit + push the .txt, then:
   python3 tools/publish_threads.py <prefix>-threads.txt <prefix>-1.jpg <prefix>-2.jpg <prefix>-3.jpg [--account X]
4. Report the Threads permalink in Indonesian together with the Instagram result.

## Token upkeep (every evening run, before posting)
python3 tools/publish_threads.py --refresh [--account X]. It extends the token another 60 days. If it prints
"CHANGED", tell Pak D to paste the new token into that env var (never post the token in the thread; say it is
in the run log). On OAuthException 190 (expired/invalid): report and skip Threads; do not retry in a loop.
