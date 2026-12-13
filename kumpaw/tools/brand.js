// Kumpaw brand kit (new identity from Canva "Kumpaw brand logo sheet", 2026-12-11; Pak D 2026-12-13):
// yellow K app icon + "kumpaw" wordmark, orange cat + cream dog mascot hugging a heart, tagline "Kumpul bareng anabul".
// Palette: Sunny Yellow #FFC93C, Dark Brown #4A2C1A, Warm Orange #F28C38, Cream #FFF6E5. Fonts: Fredoka (headings), Nunito (body).
// Styles: "cream" (cream background) and "sunny" (yellow background). The old name "teal" is accepted as "sunny".
const path = require('path');
const A = path.resolve(__dirname, '../assets');
const url = (f) => 'file://' + path.join(A, f);
const INK = '#4A2C1A', YELLOW = '#FFC93C', ORANGE = '#F28C38', CREAM = '#FFF6E5';
function style(name) {
  const sunny = ['sunny', 'teal', 'yellow'].includes(name);
  return sunny
    ? { sunny, name: 'sunny', bgV: 'linear-gradient(180deg,#FFD660,#FFC93C 55%,#FFBA2E)', bgH: 'linear-gradient(90deg,#FFD660,#FFC23A 50%,#FFD660)',
        ink: INK, body: '#5A3A22', band: CREAM, paw: ORANGE, kickBg: INK, kickFg: YELLOW, pill: CREAM, accent: ORANGE }
    : { sunny, name: 'cream', bgV: 'linear-gradient(180deg,#FFF6E5,#FFEACB)', bgH: 'linear-gradient(90deg,#FFF6E5,#FFE6BC 50%,#FFF6E5)',
        ink: INK, body: '#6B4A33', band: YELLOW, paw: CREAM, kickBg: ORANGE, kickFg: '#FFFFFF', pill: '#FFFFFF', accent: ORANGE };
}
const fontCss = `@font-face{font-family:Fd;src:url(${url('fonts/Fredoka.ttf')});font-weight:300 700}
@font-face{font-family:Nu;src:url(${url('fonts/Nunito.ttf')});font-weight:200 1000}`;
// Horizontal logo; on the yellow style it sits on a cream pill so the yellow K icon stays visible.
const logo = (h, st) => st && st.sunny
  ? `<div style="display:inline-block;background:${CREAM};border-radius:${h}px;padding:${Math.round(h * 0.16)}px ${Math.round(h * 0.4)}px ${Math.round(h * 0.16)}px ${Math.round(h * 0.18)}px"><img src="${url('logo-horizontal.png')}" style="height:${h}px;display:block"></div>`
  : `<img src="${url('logo-horizontal.png')}" style="height:${h}px;display:block">`;
const mascot = (h) => `<img src="${url('mascot.png')}" style="height:${h}px;display:block">`;
const icon = (h) => `<img src="${url('icon-k.png')}" style="height:${h}px;display:block">`;
const TAGLINE = 'Kumpul bareng anabul';
module.exports = { style, fontCss, logo, mascot, icon, url, INK, YELLOW, ORANGE, CREAM, TAGLINE };
