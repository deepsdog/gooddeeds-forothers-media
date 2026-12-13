// Render a 1080x1350 JPEG post card for Kumpaw (new brand kit, see brand.js).
// Usage: node kumpaw/tools/make_card.js spec.json out.jpg
// spec: {"style": "cream|sunny" ("teal" = sunny), "kicker": "TIPS", "headline": "Line one<br>line two",
//        "body": "...", "items": [["🐾", "short point"], ...] (0-4), "cta": "optional pill text"}
// Exits 1 if text would run into the mascot art; shorten and retry.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const B = require('./brand');
const [specPath, out] = process.argv.slice(2);
const s = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const st = B.style(s.style);
const esc = (t) => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/&lt;br&gt;|\n/g, '<br>');
const items = (s.items || []).map(([e, t]) => `<div class="it"><span class="e">${esc(e)}</span><span>${esc(t)}</span></div>`).join('');
const artH = items ? 250 : 430;
const html = `<html><head><meta charset="utf-8"><style>
${B.fontCss}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Nu,'Noto Color Emoji';width:1080px;height:1350px;overflow:hidden}
#p{width:1080px;height:1350px;position:relative;padding:80px 88px;background:${st.bgV};color:${st.ink}}
.top{display:flex;align-items:center;justify-content:space-between}
.kick{font-family:Nu;font-weight:800;font-size:28px;letter-spacing:1px;background:${st.kickBg};color:${st.kickFg};padding:12px 26px;border-radius:40px}
h1{font-family:Fd;font-weight:600;font-size:88px;line-height:1.04;margin-top:64px}
.body{font-weight:600;font-size:38px;line-height:1.45;margin-top:32px;color:${st.body}}
.its{margin-top:50px;display:flex;flex-direction:column;gap:20px}
.it{display:flex;align-items:center;gap:26px;background:${st.pill};color:${st.ink};border:5px solid ${st.ink};border-radius:30px;padding:22px 30px;font-weight:800;font-size:36px}
.e{font-family:'Noto Color Emoji';font-size:52px}
.cta{margin-top:40px;display:inline-block;font-weight:800;font-size:34px;color:${st.ink};background:${st.pill};padding:16px 30px;border-radius:40px;border:4px solid ${st.ink}}
#art{position:absolute;left:0;right:0;bottom:${items ? 30 : 44}px;display:flex;justify-content:center}
</style></head><body><div id="p">
<div class="top">${B.logo(64, st)}${s.kicker ? `<div class="kick">${esc(s.kicker)}</div>` : ''}</div>
<div id="txt"><h1>${esc(s.headline)}</h1>${s.body ? `<div class="body">${esc(s.body)}</div>` : ''}
${items ? `<div class="its">${items}</div>` : ''}${s.cta ? `<div class="cta">${esc(s.cta)}</div>` : ''}</div>
<div id="art">${B.mascot(artH)}</div></div></body></html>`;
(async () => {
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'kcard-')), 'p.html');
  fs.writeFileSync(tmp, html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto('file://' + tmp);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const [txtBottom, artTop] = await p.evaluate(() => [
    document.getElementById('txt').getBoundingClientRect().bottom,
    document.getElementById('art').getBoundingClientRect().top]);
  if (txtBottom > artTop - 10) { await b.close(); console.error(`text overflow: text ends ${Math.round(txtBottom)}, art starts ${Math.round(artTop)}`); process.exit(1); }
  await p.screenshot({ path: out, type: 'jpeg', quality: 92 });
  await b.close();
  console.log('ok', out);
})();
