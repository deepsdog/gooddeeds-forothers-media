// Render a weekend story carousel: N slides of 1080x1350 (4:5) that read as one swipeable story.
// Usage: node tools/make_story.js spec.json <prefix>     -> <prefix>-01.jpg ... <prefix>-NN.jpg + <prefix>-preview.jpg
// spec: {"brand": "gooddeeds"|"kumpaw", "theme": "sunrise|sage|ocean|rose" (gooddeeds) | "cream|sunny" (kumpaw; "teal" = sunny),
//        "handle": "@...", "title": "story title",
//        "slides": [{"kind": "cover"|"story"|"fact"|"end", "kicker", "headline", "body", "emoji" (optional big illustration)}]}  (5-10 slides)
// One wide canvas is drawn and cut into slides, so the ribbon line runs across the seams while swiping.
// Slide 1 should be "cover", the last "end" (the concrete action). Exits 1 on text overflow: shorten and retry.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const [specPath, prefix] = process.argv.slice(2);
const s = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const N = s.slides.length;
if (N < 3 || N > 10) { console.error('need 3-10 slides'); process.exit(1); }
const T = 1080, H = 1350, W = T * N;
const F = '/usr/share/fonts/opentype/inter/';
const kp = s.brand === 'kumpaw';
const KB = kp ? require('../kumpaw/tools/brand') : null;
const kst = kp ? KB.style(s.theme) : null;
const THEMES = {
  sunrise: ['#FFDEB2', '#FA9682', '#3C2014', '#E86E46'], sage: ['#E2F0D6', '#8CBA9C', '#193223', '#468C5F'],
  ocean: ['#CEE9FA', '#6496D2', '#0F233C', '#326EBE'], rose: ['#FEE4E8', '#E48CA5', '#461423', '#C85073'],
  cream: ['#FFF6E5', '#FFE6BC', '#4A2C1A', '#F28C38'], sunny: ['#FFD660', '#FFC23A', '#4A2C1A', '#FFF6E5'],
};
const [c1, c2, ink, acc] = kp ? THEMES[kst.name] : (THEMES[s.theme] || THEMES.sage);
const esc = (t) => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\n/g, '<br>');
// ribbon: one wavy line through all slides
let d = '';
for (let x = 0; x <= W; x += 12) d += `${x ? 'L' : 'M'}${x} ${(1150 + 70 * Math.sin(x / 520) + 25 * Math.sin(x / 170)).toFixed(1)} `;
let dots = '';
for (let i = 0; i < N * 9; i++) { const x = (i * 977) % W, y = 90 + (i * 613) % 1000, r = 5 + (i * 7) % 12;
  dots += `<circle cx="${x}" cy="${y}" r="${r}" fill="${acc}" opacity="${(0.12 + ((i * 37) % 10) / 40).toFixed(2)}"/>`; }
const slide = (t, i) => {
  const k = t.kind || 'story';
  const prog = s.slides.map((_, j) => `<i class="${j === i ? 'on' : ''}"></i>`).join('');
  const art = t.emoji ? `<div class="emo">${esc(t.emoji)}</div>` : kp && (k === 'cover' || k === 'end') ? `<div class="art">${KB.mascot(420)}</div>` : '';
  return `<div class="sl ${k}" style="left:${i * T}px">
<div class="top"><div class="brand">${kp ? KB.logo(54, kst) : 'GOOD DEEDS'}</div><div class="num">${i + 1}/${N}</div></div>
<div class="txt" id="t${i}">${t.kicker ? `<div class="kick">${esc(t.kicker)}</div>` : ''}<h1>${esc(t.headline)}</h1>${t.body ? `<div class="body">${esc(t.body)}</div>` : ''}</div>
${art}<div class="foot"><div class="prog">${prog}</div><div class="sw">${i < N - 1 ? 'geser &rarr;' : esc(s.handle || '')}</div></div></div>`;
};
const html = `<html><head><meta charset="utf-8"><style>
${kp ? KB.fontCss : ''}
@font-face{font-family:I;src:url(file://${F}Inter-Medium.otf);font-weight:500}
@font-face{font-family:I;src:url(file://${F}Inter-Bold.otf);font-weight:700}
@font-face{font-family:D;src:url(file://${F}InterDisplay-Bold.otf);font-weight:700}
@font-face{font-family:D;src:url(file://${F}InterDisplay-MediumItalic.otf);font-weight:500;font-style:italic}
*{margin:0;padding:0;box-sizing:border-box}
body{width:${W}px;height:${H}px;overflow:hidden;font-family:I,'Noto Color Emoji'}
#p{width:${W}px;height:${H}px;position:relative;background:linear-gradient(90deg,${c1},${c2} 50%,${c1});color:${ink}}
svg.bg{position:absolute;left:0;top:0}
.sl{position:absolute;top:0;width:${T}px;height:${H}px;padding:80px 110px}
.top{display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:30px;letter-spacing:3px}
.brand{color:${ink};opacity:${kp ? 1 : .85}}
.num{font-size:28px;opacity:.7}
.txt{margin-top:90px}
.kick{display:inline-block;font-weight:700;font-size:28px;letter-spacing:2px;text-transform:uppercase;padding:12px 26px;border-radius:40px;background:${kp ? kst.kickBg : ink};color:${kp ? kst.kickFg : c1};margin-bottom:44px}
h1{font-family:D;font-weight:700;font-size:74px;line-height:1.08}
.body{font-weight:500;font-size:42px;line-height:1.45;margin-top:38px;opacity:.92}
.cover h1{font-size:96px;line-height:1.02;margin-top:20px}
.cover .txt{margin-top:110px}
.fact .txt{background:rgba(255,255,255,.72);border-radius:36px;padding:50px 56px;margin-top:70px;color:#222}
.fact .kick{background:${kp ? kst.accent : acc};color:#fff}
.end h1{font-size:80px}
.foot{position:absolute;left:110px;right:110px;bottom:70px;display:flex;justify-content:space-between;align-items:center}
.prog{display:flex;gap:12px}.prog i{width:16px;height:16px;border-radius:9px;background:${ink};opacity:.25}.prog i.on{opacity:.9;width:44px}
.sw{font-weight:700;font-size:32px}
.emo{position:absolute;left:0;right:0;bottom:150px;text-align:center;font-family:'Noto Color Emoji';font-size:200px;line-height:1}
.art{position:absolute;left:0;right:0;bottom:150px;display:flex;justify-content:center}
${kp ? `body{font-family:Nu,'Noto Color Emoji'}h1{font-family:Fd;font-weight:600}.body{font-weight:600}` : ''}
</style></head><body><div id="p">
<svg class="bg" width="${W}" height="${H}">${dots}<path d="${d}" stroke="${acc}" stroke-width="14" fill="none" stroke-linecap="round" opacity=".55"/></svg>
${s.slides.map(slide).join('')}</div></body></html>`;
(async () => {
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'story-')), 'p.html');
  fs.writeFileSync(tmp, html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('file://' + tmp);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  const r = await p.evaluate((n) => [...Array(n).keys()].map(i => {
    const el = document.getElementById('t' + i).getBoundingClientRect();
    const art = document.querySelectorAll('.sl')[i].querySelector('.art,.emo');
    return { bottom: el.bottom, right: el.right - i * 1080, lim: art ? art.getBoundingClientRect().top - 20 : 1060 };
  }), N);
  const bad = r.map((x, i) => (x.bottom > x.lim || x.right > 1080 - 100) ? `slide ${i + 1} text ends ${Math.round(x.bottom)} > ${Math.round(x.lim)}` : '').filter(Boolean);
  if (bad.length) { await b.close(); console.error('text overflow: ' + bad.join('; ')); process.exit(1); }
  const out = [];
  for (let i = 0; i < N; i++) {
    const f = `${prefix}-${String(i + 1).padStart(2, '0')}.jpg`; out.push(f);
    await p.screenshot({ path: f, type: 'jpeg', quality: 92, clip: { x: i * T, y: 0, width: T, height: H } });
  }
  // preview strip (not for publishing)
  await p.setViewportSize({ width: W, height: H });
  await p.screenshot({ path: `${prefix}-preview.jpg`, type: 'jpeg', quality: 70, fullPage: true });
  await b.close();
  console.log('ok', out.join(' '));
})();
