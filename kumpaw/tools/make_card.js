// Render a 1080x1350 JPEG post card for Kumpaw.
// Usage: node kumpaw/tools/make_card.js spec.json out.jpg
// spec: {"style": "cream|teal", "kicker": "TIPS", "headline": "Line one<br>line two",
//        "body": "...", "items": [["🐾", "short point"], ...] (0-4), "cta": "optional pill text"}
// Exits 1 if text would run into the mascot art; shorten and retry.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const [specPath, out] = process.argv.slice(2);
const s = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const FG = 'file://' + path.resolve(__dirname, '../assets/fg.svg');
const F = '/usr/share/fonts/opentype/inter/';
const teal = s.style === 'teal';
const esc = (t) => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/&lt;br&gt;|\n/g, '<br>');
const chars = (w) => `<svg width="${w}" viewBox="170 360 640 370"><image href="${FG}" width="1024" height="1024"/></svg>`;
const items = (s.items || []).map(([e, t]) => `<div class="it"><span class="e">${esc(e)}</span><span>${esc(t)}</span></div>`).join('');
const artW = items ? 380 : 700;
const html = `<html><head><meta charset="utf-8"><style>
@font-face{font-family:I;src:url(file://${F}Inter-Medium.otf);font-weight:500}
@font-face{font-family:I;src:url(file://${F}Inter-Bold.otf);font-weight:700}
@font-face{font-family:I;src:url(file://${F}Inter-Black.otf);font-weight:900}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:I,'Noto Color Emoji';width:1080px;height:1350px;overflow:hidden}
#p{width:1080px;height:1350px;position:relative;padding:84px 88px;background:${teal ? 'linear-gradient(180deg,#5CD0CF,#2FA7B0)' : '#FFF3D6'};color:${teal ? '#fff' : '#3B2A20'}}
.top{display:flex;align-items:center;justify-content:space-between}
.brand{font-weight:900;font-size:40px;letter-spacing:2px;color:${teal ? '#fff' : '#2FA7B0'}}
.kick{font-weight:700;font-size:28px;background:#E5533D;color:#fff;padding:12px 26px;border-radius:40px;border:4px solid #3B2A20}
h1{font-weight:900;font-size:86px;line-height:1.05;margin-top:70px}
.body{font-weight:500;font-size:38px;line-height:1.45;margin-top:36px;color:${teal ? '#F2FFFE' : '#5B4A3E'}}
.its{margin-top:56px;display:flex;flex-direction:column;gap:22px}
.it{display:flex;align-items:center;gap:26px;background:#fff;color:#3B2A20;border:5px solid #3B2A20;border-radius:30px;padding:24px 30px;font-weight:700;font-size:36px}
.e{font-family:'Noto Color Emoji';font-size:52px}
.cta{margin-top:40px;display:inline-block;font-weight:700;font-size:34px;color:#3B2A20;background:${teal ? '#FFF3D6' : '#fff'};padding:16px 30px;border-radius:40px;border:4px solid #3B2A20}
#art{position:absolute;left:0;right:0;bottom:${items ? 28 : 40}px;display:flex;justify-content:center}
</style></head><body><div id="p">
<div class="top"><div class="brand">KUMPAW</div>${s.kicker ? `<div class="kick">${esc(s.kicker)}</div>` : ''}</div>
<div id="txt"><h1>${esc(s.headline)}</h1>${s.body ? `<div class="body">${esc(s.body)}</div>` : ''}
${items ? `<div class="its">${items}</div>` : ''}${s.cta ? `<div class="cta">${esc(s.cta)}</div>` : ''}</div>
<div id="art">${chars(artW)}</div></div></body></html>`;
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
