"""Render a 3-post seamless panorama for the @gooddeeds_forothers profile grid.
Usage: python3 tools/make_panorama.py spec.json posts/panorama/YYYY-MM-DD
Writes <prefix>-1.jpg (left), -2 (middle), -3 (right), each 1080x1350 (4:5), plus <prefix>-preview.jpg
(how the grid row looks, tiles cropped to 3:4). Publish order: -3, then -2, then -1, so the row reads
left to right once all three are up. Text stays 130px+ from tile edges (grid crops ~34px per side).
spec: {"theme": "sunrise|sage|ocean|rose", "tiles": [{"kicker","headline","body"} x3], "footer": str}
Tile 1 = the hook, tile 2 = the explanation, tile 3 = the invitation/action.
"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont

TW, H = 1080, 1350
W = TW * 3
FD = "/usr/share/fonts/opentype/inter/"
THEMES = {  # left colour, right colour, ink, accent
    "sunrise": ((255, 222, 178), (250, 150, 130), (60, 32, 20), (232, 110, 70)),
    "sage":    ((226, 240, 214), (140, 186, 156), (25, 50, 35), (70, 140, 95)),
    "ocean":   ((206, 233, 250), (100, 150, 210), (15, 35, 60), (50, 110, 190)),
    "rose":    ((254, 228, 232), (228, 140, 165), (70, 20, 35), (200, 80, 115)),
}
def font(n, s): return ImageFont.truetype(FD + n, s)
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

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

def main(spec_path, prefix):
    s = json.load(open(spec_path, encoding="utf-8"))
    c1, c2, ink, acc = THEMES.get(s.get("theme", "sunrise"), THEMES["sunrise"])
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for x in range(W): d.line([(x, 0), (x, H)], fill=lerp(c1, c2, x / W))
    # continuous elements crossing the seams: a soft sun, a wave ribbon, floating dots
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for r in range(520, 0, -8):
        g.ellipse((TW - r, 260 - r, TW + r, 260 + r), fill=(255, 255, 255, int(5 + 60 * (1 - r / 520) ** 2)))
    img.paste(glow, (0, 0), glow); d = ImageDraw.Draw(img)
    for band, (yb, amp, thick, alpha) in enumerate([(1110, 60, 70, 150), (1205, 45, 36, 95)]):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        top = [(x, yb + amp * math.sin(x / W * 2 * math.pi * 1.5 + band)) for x in range(0, W + 1, 4)]
        ld.polygon(top + [(x, y + thick) for x, y in reversed(top)], fill=(*acc, alpha))
        img.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(img)
    for i in range(46):
        x = (i * 977) % W; y = 120 + (i * 613) % 860; r = 6 + (i * 7) % 14
        d.ellipse((x - r, y - r, x + r, y + r), fill=lerp((255, 255, 255), acc, 0.25 + 0.5 * ((i * 37) % 10) / 10))
    # per-tile text in a white card, kept inside the safe area
    tiles = s["tiles"]; assert len(tiles) == 3
    for i, t in enumerate(tiles):
        x0 = i * TW + 130; x1 = (i + 1) * TW - 130; maxw = x1 - x0 - 60
        kf, hf, bf = font("Inter-Bold.otf", 30), font("InterDisplay-Bold.otf", 70), font("Inter-Medium.otf", 36)
        lines_h = wrap(d, t["headline"], hf, maxw); lines_b = wrap(d, t.get("body", ""), bf, maxw)
        h = 60 + (70 if t.get("kicker") else 0) + 86 * len(lines_h) + 28 + 50 * len(lines_b) + 50
        top = 300; bottom = top + h
        if bottom > 1040: sys.exit(f"tile {i+1} text too long ({bottom}px); shorten it")
        d.rounded_rectangle((x0, top, x1, bottom), radius=44, fill=(255, 255, 255))
        y = top + 55
        if t.get("kicker"):
            d.text((x0 + 30, y), t["kicker"].upper(), font=kf, fill=acc); y += 70
        for ln in lines_h: d.text((x0 + 30, y), ln, font=hf, fill=ink); y += 86
        y += 28
        for ln in lines_b: d.text((x0 + 30, y), ln, font=bf, fill=(85, 85, 85)); y += 50
        d.text((x0, 150), f"{i + 1}/3", font=font("Inter-SemiBold.otf", 30), fill=ink)
    d.text((130, 95), "gooddeeds_forothers", font=font("Inter-SemiBold.otf", 34), fill=ink)
    if s.get("footer"):
        f = font("Inter-SemiBold.otf", 34); tw = d.textlength(s["footer"], font=f)
        d.text((W - 130 - tw, H - 120), s["footer"], font=f, fill=ink)
    for i in range(3):
        img.crop((i * TW, 0, (i + 1) * TW, H)).save(f"{prefix}-{i + 1}.jpg", "JPEG", quality=92)
    # grid preview: 3:4 crops with 6px gaps
    cw = int(H * 3 / 4); off = (TW - cw) // 2
    prev = Image.new("RGB", (cw * 3 + 12, H), (255, 255, 255))
    for i in range(3):
        prev.paste(img.crop((i * TW + off, 0, i * TW + off + cw, H)), (i * (cw + 6), 0))
    prev.resize((prev.width // 2, H // 2)).save(f"{prefix}-preview.jpg", "JPEG", quality=85)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
