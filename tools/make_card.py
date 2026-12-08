"""Render a 1080x1350 JPEG post card for @gooddeeds_forothers.
Usage: python3 make_card.py spec.json out.jpg
spec: {"theme": "sunrise|sage|ocean|rose", "kicker": str, "headline": str, "body": str, "footer": str}
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
FD = "/usr/share/fonts/opentype/inter/"
THEMES = {
    "sunrise": ((255, 214, 165), (253, 160, 133), (60, 32, 20)),
    "sage":    ((214, 232, 208), (150, 190, 160), (25, 50, 35)),
    "ocean":   ((190, 225, 245), (110, 160, 210), (15, 35, 60)),
    "rose":    ((252, 220, 225), (235, 150, 170), (70, 20, 35)),
}

def font(name, size): return ImageFont.truetype(FD + name, size)

def wrap(draw, text, f, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=f) <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines

def main(spec_path, out):
    s = json.load(open(spec_path, encoding="utf-8"))
    c1, c2, ink = THEMES.get(s.get("theme", "sunrise"), THEMES["sunrise"])
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / H
        col = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
        for x in range(W): px[x, y] = col
    d = ImageDraw.Draw(img)
    m = 96
    # soft card
    d.rounded_rectangle((m - 30, 210, W - m + 30, H - 210), radius=48, fill=(255, 255, 255))


    d = ImageDraw.Draw(img)
    d.text((m, 110), "gooddeeds_forothers", font=font("Inter-SemiBold.otf", 34), fill=ink)
    d.ellipse((W - m - 26, 116, W - m, 142), fill=ink)
    y = 290
    if s.get("kicker"):
        d.text((m + 20, y), s["kicker"].upper(), font=font("Inter-Bold.otf", 30), fill=c2 if sum(c2) < 600 else ink)
        y += 80
    hf = font("InterDisplay-Bold.otf", 76)
    for ln in wrap(d, s["headline"], hf, W - 2 * m - 40):
        d.text((m + 20, y), ln, font=hf, fill=ink); y += 92
    y += 30
    bf = font("Inter-Medium.otf", 38)
    for ln in wrap(d, s.get("body", ""), bf, W - 2 * m - 40):
        d.text((m + 20, y), ln, font=bf, fill=(80, 80, 80)); y += 54
    if y > H - 260: raise SystemExit(f"text overflow: y={y}")
    if s.get("footer"):
        d.text((m, H - 150), s["footer"], font=font("Inter-SemiBold.otf", 32), fill=ink)
    img.save(out, "JPEG", quality=92)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
