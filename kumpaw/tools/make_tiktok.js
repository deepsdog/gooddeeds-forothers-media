// Render a vertical 1080x1920 MP4 (TikTok / Reels) for Kumpaw from a scene spec.
// Usage: node kumpaw/tools/make_tiktok.js spec.json out.mp4
// spec: {"style": "cream|teal",
//        "scenes": [{"kicker": "TIPS ANABUL", "headline": "Line one<br>line two", "body": "...",
//                    "emoji": "🐾" (optional big emoji instead of mascots), "seconds": 3.5}, ...],
//        "cta": "Follow @kumpaw.app" (optional; a closing scene with the logo is always added)}
// Text stays inside TikTok's safe zone (clear of the caption at the bottom and the buttons on the right).
// Exits 1 if text of a scene would run into the art; shorten and retry.
// Also writes out-cover.jpg (first scene) and out-scenes/ PNGs for a visual check.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const [specPath, out] = process.argv.slice(2);
if (!specPath || !out) { console.error('usage: make_tiktok.js spec.json out.mp4'); process.exit(2); }
const s = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const FG = 'file://' + path.resolve(__dirname, '../assets/fg.svg');
const F = '/usr/share/fonts/opentype/inter/';
const teal = s.style === 'teal';
const esc = (t) => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/&lt;br&gt;|\n/g, '<br>');
const art = (w) => `<svg width="${w}" viewBox="170 360 640 370"><image href="${FG}" width="1024" height="1024"/></svg>`;

const scenes = (s.scenes || []).map((x) => ({ ...x }));
scenes.push({ closing: true, headline: 'Rumah online<br>buat anabul', body: s.cta || 'Follow @kumpaw.app', seconds: 3 });

function page(sc, i) {
  const big = sc.closing;
  const visual = sc.emoji && !big ? `<div class="emo">${esc(sc.emoji)}</div>` : art(big ? 900 : 820);
  return `<html><head><meta charset="utf-8"><style>
@font-face{font-family:I;src:url(file://${F}Inter-Medium.otf);font-weight:500}
@font-face{font-family:I;src:url(file://${F}Inter-Bold.otf);font-weight:700}
@font-face{font-family:I;src:url(file://${F}Inter-Black.otf);font-weight:900}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:I,'Noto Color Emoji';width:1080px;height:1920px;overflow:hidden}
#p{width:1080px;height:1920px;position:relative;padding:230px 170px 0 84px;
  background:${teal ? 'linear-gradient(180deg,#5CD0CF,#2FA7B0)' : '#FFF3D6'};color:${teal ? '#fff' : '#3B2A20'}}
.top{display:flex;align-items:center;gap:24px;flex-wrap:wrap}
.brand{font-weight:900;font-size:44px;letter-spacing:3px;color:${teal ? '#fff' : '#2FA7B0'}}
.kick{font-weight:700;font-size:30px;background:#E5533D;color:#fff;padding:12px 26px;border-radius:40px;border:4px solid #3B2A20}
.num{position:absolute;top:120px;left:84px;font-weight:700;font-size:28px;opacity:.6}
h1{font-weight:900;font-size:${big ? 104 : 96}px;line-height:1.05;margin-top:60px}
.body{font-weight:700;font-size:44px;line-height:1.4;margin-top:40px;color:${teal ? '#F2FFFE' : '#5B4A3E'}}
.pill{display:inline-block;margin-top:44px;font-weight:700;font-size:44px;background:#fff;color:#3B2A20;border:5px solid #3B2A20;border-radius:50px;padding:18px 36px}
#art{position:absolute;left:0;right:0;bottom:430px;display:flex;justify-content:center}
.emo{font-family:'Noto Color Emoji';font-size:330px;line-height:1}
</style></head><body><div id="p">
${big ? '' : `<div class="num">${i + 1}/${scenes.length - 1}</div>`}
<div id="txt"><div class="top"><div class="brand">KUMPAW</div>${sc.kicker ? `<div class="kick">${esc(sc.kicker)}</div>` : ''}</div>
<h1>${esc(sc.headline)}</h1>${big ? `<div class="pill">${esc(sc.body)}</div>` : (sc.body ? `<div class="body">${esc(sc.body)}</div>` : '')}</div>
<div id="art">${visual}</div></div></body></html>`;
}

(async () => {
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'ktt-'));
  const sceneDir = out.replace(/\.mp4$/, '') + '-scenes';
  fs.mkdirSync(sceneDir, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const pngs = [];
  for (let i = 0; i < scenes.length; i++) {
    const f = path.join(work, `s${i}.html`);
    fs.writeFileSync(f, page(scenes[i], i));
    await p.goto('file://' + f);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(250);
    const [txtBottom, artTop] = await p.evaluate(() => [
      document.getElementById('txt').getBoundingClientRect().bottom,
      document.getElementById('art').getBoundingClientRect().top]);
    if (txtBottom > artTop - 20) {
      await b.close();
      console.error(`scene ${i + 1}: text overflow (text ends ${Math.round(txtBottom)}, art starts ${Math.round(artTop)})`);
      process.exit(1);
    }
    const png = path.join(sceneDir, `scene-${i + 1}.png`);
    await p.screenshot({ path: png });
    pngs.push(png);
  }
  await b.close();

  // ffmpeg: gentle zoom per scene, 0.4 s crossfades, silent stereo track (add music in the TikTok app if wanted).
  const fps = 30, xf = 0.4;
  const durs = scenes.map((x) => Number(x.seconds) || 3.5);
  const args = ['-y', '-loglevel', 'error'];
  pngs.forEach((f, i) => args.push('-framerate', String(fps), '-loop', '1', '-t', String(durs[i]), '-i', f));
  const total = durs.reduce((a, d) => a + d, 0) - xf * (durs.length - 1);
  args.push('-f', 'lavfi', '-t', total.toFixed(2), '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100');
  const fl = [];
  pngs.forEach((_, i) => {
    const n = Math.round(durs[i] * fps);
    fl.push(`[${i}:v]scale=2160:3840,zoompan=z='1+0.03*on/${n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=${fps},format=yuv420p,trim=duration=${durs[i]},setpts=PTS-STARTPTS[v${i}]`);
  });
  let last = 'v0', off = 0;
  for (let i = 1; i < pngs.length; i++) {
    off += durs[i - 1] - xf;
    fl.push(`[${last}][v${i}]xfade=transition=fade:duration=${xf}:offset=${off.toFixed(2)}[x${i}]`);
    last = `x${i}`;
  }
  args.push('-filter_complex', fl.join(';'), '-map', `[${last}]`, '-map', `${pngs.length}:a`,
    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-r', String(fps), '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out);
  execFileSync('ffmpeg', args, { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', pngs[0], '-q:v', '3', out.replace(/\.mp4$/, '-cover.jpg')]);
  console.log('ok', out, `${total.toFixed(1)}s`);
})();
