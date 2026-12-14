#!/usr/bin/env python3
"""Build docs/kumpaw/rekomendasi.html (GitHub Pages) from kumpaw/affiliate.json.
Only products with active=true and a non-empty url are listed. Usage: python3 kumpaw/tools/make_affiliate_page.py"""
import html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
cfg = json.loads((ROOT / "kumpaw/affiliate.json").read_text())
items = [p for p in cfg.get("products", []) if p.get("active") and p.get("url", "").startswith("https://")]
LABEL = {"shopee": "Shopee", "tiktok_shop": "TikTok Shop", "lazada": "Lazada"}

cards = []
for p in items:
    e = lambda k: html.escape(str(p.get(k, "")))
    cards.append(f"""<a class="card" href="{e('url')}" target="_blank" rel="sponsored noopener">
  <span class="tag">{e('category')} &middot; {e('species')}</span>
  <b>{e('name')}</b><span class="why">{e('why')}</span>
  <span class="go">Lihat di {html.escape(LABEL.get(p.get('platform'), p.get('platform', '')))} &rarr;</span></a>""")
body = "\n".join(cards) or '<p class="empty">Daftar rekomendasi segera hadir. Pantau terus @kumpaw.app ya!</p>'

page = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rekomendasi Kumpaw untuk anabul</title>
<style>
body{{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;background:#FFF6E5;color:#4A2C1A}}
main{{max-width:560px;margin:0 auto;padding:24px 16px 48px}}
header{{text-align:center}} header img.k{{width:64px;border-radius:16px}}
h1{{font-size:24px;margin:8px 0 4px}} .sub{{margin:0 0 12px;color:#6B4A33}}
.disc{{background:#FFC93C;border-radius:12px;padding:10px 14px;font-size:14px;margin:12px 0 20px}}
.card{{display:block;background:#fff;border-radius:16px;padding:14px 16px;margin:0 0 12px;text-decoration:none;color:#4A2C1A;box-shadow:0 2px 6px rgba(74,44,26,.08)}}
.card b{{display:block;font-size:17px;margin:4px 0}} .why{{display:block;font-size:14px;color:#6B4A33}}
.tag{{font-size:12px;color:#F28C38;font-weight:700;text-transform:uppercase}} .go{{display:block;margin-top:8px;font-weight:700;color:#F28C38}}
.empty{{text-align:center;color:#6B4A33}} footer{{text-align:center;font-size:13px;color:#6B4A33;margin-top:24px}}
footer a{{color:#4A2C1A}} img.m{{width:160px;margin-top:16px}}
</style></head><body><main>
<header><img class="k" src="img/icon-k.png" alt="Kumpaw"><h1>Rekomendasi Kumpaw</h1>
<p class="sub">Barang kecil yang bikin hari anabul lebih seru.</p></header>
<div class="disc"><b>#iklan / link afiliasi.</b> Kalau kamu beli lewat link di halaman ini, Kumpaw dapat komisi kecil dari toko, tanpa biaya tambahan buat kamu. Harga dan stok mengikuti toko. Untuk makanan khusus, obat, atau masalah kesehatan, tanya dokter hewan dulu ya.</div>
{body}
<footer><img class="m" src="img/mascot.png" alt=""><p>Kumpul bareng anabul &middot; <a href="https://www.instagram.com/kumpaw.app/">@kumpaw.app</a> &middot; <a href="https://deepsdog.github.io/pet-app-alpha/">Coba Kumpaw (alpha)</a></p></footer>
</main></body></html>
"""
out = ROOT / "docs/kumpaw/rekomendasi.html"
out.write_text(page)
print(f"{out.relative_to(ROOT)}: {len(items)} product(s)")
