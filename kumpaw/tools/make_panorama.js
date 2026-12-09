// Render one Kumpaw panorama: three 1080x1350 JPEGs that join into one picture in a profile grid row.
// Usage: node kumpaw/tools/make_panorama.js spec.json kumpaw/posts/2026-12-10
//   writes <prefix>-1.jpg (left), -2.jpg (middle), -3.jpg (right).
// Publish order: -3 (08:00), -2 (13:00), -1 (18:00), so the row reads left to right once all three are up.
// spec: {"style": "cream|teal", "tiles": [left, middle, right]}
//   each tile: {"kicker", "headline" (<br> allowed), "body", "items": [[emoji, text]] (max 3; not on middle)}
// Mascots sit large on the middle tile; a wave band with paw prints runs across all three.
// Keep content 50px away from tile edges: the grid crops a little at each side.
// Exits 1 on text overflow; shorten and retry.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const [specPath, prefix] = process.argv.slice(2);
const s = JSON.parse(fs.readFileSync(specPath, 'utf8'));
if (!s.tiles || s.tiles.length !== 3) { console.error('spec needs 3 tiles'); process.exit(1); }
if ((s.tiles[1].items || []).length) { console.error('middle tile takes no items'); process.exit(1); }
const FG = 'file://' + path.resolve(__dirname, '../assets/fg.svg');
const F = '/usr/share/fonts/opentype/inter/';
const teal = s.style === 'teal';
const W = 3240, H = 1350, T = 1080;
const esc = (t) => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/&lt;br&gt;|\n/g, '<br>');
// wave band across the whole width
let d = `M0 ${H} L0 1060`;
for (let x = 0; x <= W; x += 20) d += ` L${x} ${(1060 + 38 * Math.sin(x / 260)).toFixed(1)}`;
d += ` L${W} ${H} Z`;
const paw = (x, y, r, rot) => `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${r})" fill="#FFF3D6" opacity=".9">
<ellipse cx="0" cy="8" rx="16" ry="13"/><circle cx="-15" cy="-10" r="6.5"/><circle cx="-5" cy="-18" r="6.5"/><circle cx="6" cy="-18" r="6.5"/><circle cx="16" cy="-10" r="6.5"/></g>`;
let paws = '';
for (let i = 0; i < 22; i++) { const x = 70 + i * 150; paws += paw(x, 1225 + (i % 2 ? -34 : 34) + 22 * Math.sin(x / 260), 1.5, 80); }
const tile = (t, i) => {
  const items = (t.items || []).map(([e, x]) => `<div class="it"><span class="e">${esc(e)}</span><span>${esc(x)}</span></div>`).join('');
  return `<div class="tile" style="left:${i * T}px"><div class="top"><div class="brand">KUMPAW</div>${t.kicker ? `<div class="kick">${esc(t.kicker)}</div>` : ''}</div>
<div class="txt" id="t${i}"><h1>${esc(t.headline)}</h1>${t.body ? `<div class="body">${esc(t.body)}</div>` : ''}${items ? `<div class="its">${items}</div>` : ''}</div></div>`;
};
const html = `<html><head><meta charset="utf-8"><style>
@font-face{font-family:I;src:url(file://${F}Inter-Medium.otf);font-weight:500}
@font-face{font-family:I;src:url(file://${F}Inter-Bold.otf);font-weight:700}
@font-face{font-family:I;src:url(file://${F}Inter-Black.otf);font-weight:900}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:I,'Noto Color Emoji';width:${W}px;height:${H}px;overflow:hidden}
#p{width:${W}px;height:${H}px;position:relative;background:${teal ? 'linear-gradient(90deg,#5CD0CF,#2FA7B0 50%,#5CD0CF)' : 'linear-gradient(90deg,#FFF3D6,#FFE7B8 50%,#FFF3D6)'};color:${teal ? '#fff' : '#3B2A20'}}
.tile{position:absolute;top:0;width:${T}px;height:${H}px;padding:84px 96px}
.top{display:flex;align-items:center;justify-content:space-between}
.brand{font-weight:900;font-size:40px;letter-spacing:2px;color:${teal ? '#fff' : '#2FA7B0'}}
.kick{font-weight:700;font-size:28px;background:#E5533D;color:#fff;padding:12px 26px;border-radius:40px;border:4px solid #3B2A20}
h1{font-weight:900;font-size:80px;line-height:1.05;margin-top:60px}
.body{font-weight:500;font-size:36px;line-height:1.42;margin-top:30px;color:${teal ? '#F2FFFE' : '#5B4A3E'}}
.its{margin-top:40px;display:flex;flex-direction:column;gap:18px}
.it{display:flex;align-items:center;gap:22px;background:#fff;color:#3B2A20;border:5px solid #3B2A20;border-radius:28px;padding:18px 26px;font-weight:700;font-size:33px}
.e{font-family:'Noto Color Emoji';font-size:46px}
#band{position:absolute;left:0;top:0}
#art{position:absolute;left:${T + (T - 860) / 2}px;bottom:70px}
</style></head><body><div id="p">
<svg id="band" width="${W}" height="${H}"><path d="${d}" fill="${teal ? '#FFF3D6' : '#46BCC0'}"/><g ${teal ? 'style="filter:brightness(.6) sepia(1)"' : ''}>${paws}</g></svg>
${s.tiles.map(tile).join('')}
<div id="art"><svg width="860" viewBox="170 360 640 370"><image href="${FG}" width="1024" height="1024"/></svg></div>
</div></body></html>`;
(async () => {
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'kpano-')), 'p.html');
  fs.writeFileSync(tmp, html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('file://' + tmp);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const r = await p.evaluate(() => ({
    t: [0, 1, 2].map(i => document.getElementById('t' + i).getBoundingClientRect().bottom),
    art: document.getElementById('art').getBoundingClientRect().top }));
  const lim = [1000, r.art - 10, 1000];
  const bad = r.t.map((y, i) => y > lim[i] ? `tile ${i + 1} text ends ${Math.round(y)} > ${Math.round(lim[i])}` : '').filter(Boolean);
  if (bad.length) { await b.close(); console.error('text overflow: ' + bad.join('; ')); process.exit(1); }
  for (let i = 0; i < 3; i++)
    await p.screenshot({ path: `${prefix}-${i + 1}.jpg`, type: 'jpeg', quality: 92, clip: { x: i * T, y: 0, width: T, height: H } });
  await b.close();
  console.log('ok', [1, 2, 3].map(i => `${prefix}-${i}.jpg`).join(' '));
})();
