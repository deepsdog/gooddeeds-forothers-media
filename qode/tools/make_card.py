"""Render a 1080x1350 JPEG post card for @qode.official (technology theme).
Usage: python3 make_card.py spec.json out.jpg
spec: {"theme": "midnight|terminal|cobalt|violet", "kicker": str, "headline": str,
       "body": str, "code": str (optional, short snippet, max ~6 lines), "footer": str}
Exits with "text overflow" if content does not fit: shorten and retry.
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
INTER = "/usr/share/fonts/opentype/inter/"
MONO = "/usr/share/fonts/truetype/jetbrains-mono/"
# bg_top, bg_bottom, accent
THEMES = {
    "midnight": ((13, 17, 28), (24, 32, 54), (94, 234, 212)),
    "terminal": ((10, 16, 12), (18, 36, 26), (74, 222, 128)),
    "cobalt":   ((10, 22, 48), (22, 52, 110), (96, 165, 250)),
    "violet":   ((22, 14, 40), (52, 28, 88), (196, 160, 255)),
}
WHITE, GREY = (240, 244, 250), (170, 180, 198)

def inter(n, s): return ImageFont.truetype(INTER + n, s)
def mono(n, s): return ImageFont.truetype(MONO + n, s)

def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out

def main(spec_path, out, _dy=None):
    s = json.load(open(spec_path, encoding="utf-8"))
    top, bot, acc = THEMES.get(s.get("theme", "midnight"), THEMES["midnight"])
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)))
    # subtle dot grid
    for gy in range(40, H, 54):
        for gx in range(40, W, 54):
            d.point((gx, gy), fill=tuple(min(255, c + 28) for c in top))
    m = 84
    # header: brand + prompt
    d.text((m, 84), "</>", font=mono("JetBrainsMono-Bold.ttf", 40), fill=acc)
    d.text((m + 90, 86), "qode.official", font=inter("Inter-SemiBold.otf", 36), fill=WHITE)
    # window panel
    px0, py0, px1, py1 = m - 20, 190, W - m + 20, H - 190
    d.rounded_rectangle((px0, py0, px1, py1), radius=28, fill=tuple(min(255, c + 8) for c in top), outline=tuple(min(255, c + 50) for c in bot), width=3)
    d.rounded_rectangle((px0 + 2, py0 + 2, px1 - 2, py0 + 64), radius=26, fill=tuple(min(255, c + 18) for c in bot))
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((px0 + 30 + i * 40, py0 + 22, px0 + 52 + i * 40, py0 + 44), fill=col)
    tx, maxw = px0 + 50, (px1 - px0) - 100
    y = py0 + 110 + (_dy or 0)
    y_start = y
    if s.get("kicker"):
        d.text((tx, y), "> " + s["kicker"].upper(), font=mono("JetBrainsMono-Bold.ttf", 32), fill=acc); y += 76
    hf = inter("InterDisplay-Bold.otf", 70)
    for ln in wrap(d, s["headline"], hf, maxw):
        d.text((tx, y), ln, font=hf, fill=WHITE); y += 84
    y += 24
    bf = inter("Inter-Regular.otf", 36)
    for ln in wrap(d, s.get("body", ""), bf, maxw):
        d.text((tx, y), ln, font=bf, fill=GREY); y += 52
    if s.get("code"):
        y += 20
        cf = mono("JetBrainsMono-Regular.ttf", 30)
        lines = s["code"].split("\n")
        if any(d.textlength(l, font=cf) > maxw - 40 for l in lines): raise SystemExit("text overflow: code line too long")
        h = len(lines) * 44 + 40
        d.rounded_rectangle((tx - 10, y, px1 - 40, y + h), radius=14, fill=(0, 0, 0))
        cy = y + 20
        for l in lines:
            d.text((tx + 14, cy), l, font=cf, fill=acc if l.lstrip().startswith(("#", "//")) else WHITE); cy += 44
        y += h
    if y > py1 - 40: raise SystemExit(f"text overflow: y={y}")
    if _dy is None:
        return main(spec_path, out, max(0, ((py1 - 40) - y) // 2 - 20))
    if s.get("footer"):
        d.text((m, H - 130), s["footer"], font=mono("JetBrainsMono-Medium.ttf", 30), fill=acc)
    img.save(out, "JPEG", quality=92)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
