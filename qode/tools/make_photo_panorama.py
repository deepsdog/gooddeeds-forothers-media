"""Render a 3-post PHOTO panorama for @qode.official from Pak D's own photos/video stills.
Usage: python3 qode/tools/make_photo_panorama.py spec.json outdir/prefix
spec: {"tiles": [{"image": path, "focus_x"/"focus_y": 0..1 (default .5), "zoom": >=1, "kicker", "headline", "body"} x3],
       "top_right": str, "cta": str}
Writes prefix-1.jpg (left), -2, -3 (right), each 1080x1350, plus prefix-preview.jpg (3:4 grid crop).
A dark band and a glowing line run across all three tiles so the row reads as one picture.
Publish order: 3, 2, 1. Keep text 120px+ from tile edges (grid crops ~34px each side).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from make_card import inter, mono, wrap, WHITE

TW, H = 1080, 1350
W = TW * 3
ACC = [(94, 234, 212), (96, 165, 250), (196, 160, 255)]

def cover(path, fx, fy=0.5, zoom=1.0):
    im = Image.open(path).convert("RGB")
    s = max(TW / im.width, H / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - TW) * fx)
    y = int((im.height - H) * fy)
    return im.crop((x, y, x + TW, y + H))

def main(spec_path, prefix):
    s = json.load(open(spec_path, encoding="utf-8"))
    img = Image.new("RGB", (W, H))
    for i, t in enumerate(s["tiles"]):
        img.paste(cover(t["image"], t.get("focus_x", 0.5), t.get("focus_y", 0.5), t.get("zoom", 1.0)), (TW * i, 0))
    # darken: top strip + bottom band, continuous across tiles
    shade = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(shade)
    for y in range(H):
        top = max(0, 1 - y / 260) * 170
        bot = min(1, max(0, (y - 620) / 330)) * 235
        sd.line([(0, y), (W, y)], fill=int(max(top, bot)))
    img = Image.composite(Image.new("RGB", (W, H), (8, 12, 26)), img, shade)
    # glowing line across the row
    yb = 760
    glow = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    for i in range(3):
        gd.line([(TW * i, yb), (TW * (i + 1), yb)], fill=ACC[i], width=12)
        cx = TW * i + 150; gd.ellipse((cx - 22, yb - 22, cx + 22, yb + 22), fill=ACC[i])
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    img = Image.composite(glow, img, glow.convert("L").point(lambda v: min(255, v * 2)))
    d = ImageDraw.Draw(img)
    for i in range(3):
        d.line([(TW * i, yb), (TW * (i + 1), yb)], fill=ACC[i], width=4)
        cx = TW * i + 150; d.ellipse((cx - 11, yb - 11, cx + 11, yb + 11), fill=ACC[i])
    # header
    d.text((130, 70), "</>", font=mono("JetBrainsMono-Bold.ttf", 38), fill=ACC[0])
    d.text((215, 72), "qode.official", font=inter("Inter-SemiBold.otf", 34), fill=WHITE)
    if s.get("top_right"):
        f = inter("Inter-SemiBold.otf", 32); tw = d.textlength(s["top_right"], font=f)
        d.text((W - 130 - tw, 74), s["top_right"], font=f, fill=WHITE)
    hf, bf, kf = inter("InterDisplay-Bold.otf", 64), inter("Inter-Regular.otf", 34), mono("JetBrainsMono-Bold.ttf", 30)
    for i, t in enumerate(s["tiles"]):
        x0, mw = TW * i + 130, TW - 260
        y = 820
        d.text((x0, y), "> " + t["kicker"].upper(), font=kf, fill=ACC[i]); y += 62
        for line in wrap(d, t["headline"], hf, mw):
            d.text((x0, y), line, font=hf, fill=WHITE); y += 76
        y += 14
        for line in wrap(d, t.get("body", ""), bf, mw):
            d.text((x0, y), line, font=bf, fill=(210, 218, 235)); y += 46
        if y > H - 120: sys.exit(f"tile {i+1}: text too long")
    if s.get("cta"):
        f = inter("Inter-SemiBold.otf", 34); tw = d.textlength(s["cta"], font=f)
        d.text((W - 130 - tw, H - 110), s["cta"], font=f, fill=ACC[2])
    os.makedirs(os.path.dirname(prefix) or ".", exist_ok=True)
    for i in range(3):
        img.crop((TW * i, 0, TW * (i + 1), H)).save(f"{prefix}-{i+1}.jpg", quality=92)
    pv = Image.new("RGB", (3 * 1012 + 8, 1350), (255, 255, 255))
    for i in range(3):
        pv.paste(img.crop((TW * i + 34, 0, TW * (i + 1) - 34, H)), (i * 1016, 0))
    pv.resize((pv.width // 2, pv.height // 2)).save(f"{prefix}-preview.jpg", quality=85)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
