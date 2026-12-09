"""Render a 3-post seamless panorama for the @qode.official profile grid.
Usage: python3 qode/tools/make_panorama.py spec.json outdir/prefix
Writes prefix-1.jpg (left), -2 (middle), -3 (right), each 1080x1350 (4:5), plus prefix-preview.jpg.
Publish order: 3, then 2, then 1, so they read left-to-right as the newest row of the grid.
The grid shows tiles cropped to 3:4 (about 34px off each side), so keep text 120px+ from tile edges.
spec: {"tiles": [{"kicker","headline","body"} x3], "top_right": str, "cta": str}
"""
import json, os, sys, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from make_card import inter, mono, wrap, WHITE, GREY

TW, H = 1080, 1350
W = TW * 3
STOPS = [(0, (12, 16, 30)), (0.5, (16, 34, 78)), (1, (44, 22, 78))]
ACC = [(94, 234, 212), (96, 165, 250), (196, 160, 255)]

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def grad(x):
    t = x / W
    for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:]):
        if t <= t1: return lerp(c0, c1, (t - t0) / (t1 - t0))
    return STOPS[-1][1]

def main(spec_path, prefix):
    s = json.load(open(spec_path, encoding="utf-8"))
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for x in range(W):
        d.line([(x, 0), (x, H)], fill=grad(x))
    # vignette top/bottom
    shade = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(shade)
    for y in range(H):
        v = int(70 * max(0, (abs(y - H / 2) / (H / 2)) ** 2)); sd.line([(0, y), (W, y)], fill=v)
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, shade); d = ImageDraw.Draw(img)
    for gy in range(36, H, 54):
        for gx in range(36, W, 54):
            c = grad(gx); d.point((gx, gy), fill=tuple(min(255, v + 34) for v in c))
    # giant faint wordmark across all tiles
    big = Image.new("L", (W, H), 0); bd = ImageDraw.Draw(big)
    f = inter("InterDisplay-Black.otf", 760)
    tw = bd.textlength("QODE", font=f); bd.text(((W - tw) / 2, 330), "QODE", font=f, fill=255)
    img = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), img, big.point(lambda v: v * 12 // 255))
    # glowing circuit trace across the three tiles
    yb = 1090
    pts = [(0, yb + 60), (300, yb + 60), (380, yb)]
    for i in range(3):
        cx = TW * i + TW // 2
        pts += [(cx - 140, yb), (cx, yb)]
        if i < 2: pts += [(cx + 160, yb), (cx + 240, yb - 70), (TW * (i + 1) + 300, yb - 70), (TW * (i + 1) + 380, yb)]
    pts += [(W - 300, yb), (W - 220, yb + 60), (W, yb + 60)]
    glow = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    for k in range(len(pts) - 1):
        col = ACC[min(2, int(pts[k][0] // TW))]
        gd.line([pts[k], pts[k + 1]], fill=col, width=14)
    for i in range(3):
        cx = TW * i + TW // 2; gd.ellipse((cx - 34, yb - 34, cx + 34, yb + 34), fill=ACC[i])
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img = Image.blend(img, Image.composite(glow, img, glow.convert("L").point(lambda v: min(255, v * 2))), 0.55)
    d = ImageDraw.Draw(img)
    for k in range(len(pts) - 1):
        col = ACC[min(2, int(pts[k][0] // TW))]
        d.line([pts[k], pts[k + 1]], fill=col, width=5)
    for i in range(3):
        cx = TW * i + TW // 2
        d.ellipse((cx - 22, yb - 22, cx + 22, yb + 22), fill=(10, 14, 26), outline=ACC[i], width=6)
        d.ellipse((cx - 8, yb - 8, cx + 8, yb + 8), fill=ACC[i])
    # header + top right
    d.text((130, 110), "</>", font=mono("JetBrainsMono-Bold.ttf", 44), fill=ACC[0])
    d.text((228, 112), "qode.official", font=inter("Inter-SemiBold.otf", 40), fill=WHITE)
    tr = s.get("top_right", "")
    if tr:
        ft = mono("JetBrainsMono-Medium.ttf", 32)
        d.text((W - 130 - d.textlength(tr, font=ft), 118), tr, font=ft, fill=ACC[2])
    # tile content
    hf, bf, kf = inter("InterDisplay-Bold.otf", 96), inter("Inter-Regular.otf", 40), mono("JetBrainsMono-Bold.ttf", 34)
    for i, t in enumerate(s["tiles"]):
        x0 = TW * i + 130; maxw = TW - 260; y = 400
        d.text((x0, y), t["kicker"], font=kf, fill=ACC[i]); y += 80
        for ln in wrap(d, t["headline"], hf, maxw):
            d.text((x0, y), ln, font=hf, fill=WHITE); y += 110
        y += 26
        for ln in wrap(d, t["body"], bf, maxw):
            d.text((x0, y), ln, font=bf, fill=GREY); y += 58
        if y > yb - 70: raise SystemExit(f"text overflow in tile {i + 1}: y={y}")
    sf = mono("JetBrainsMono-Medium.ttf", 30)
    for i in range(3):
        d.text((TW * i + 130, H - 130), f"{i + 1}/3", font=sf, fill=GREY)
    cta = s.get("cta", "")
    if cta:
        cf = mono("JetBrainsMono-Bold.ttf", 34)
        d.text((W - 130 - d.textlength(cta, font=cf), H - 132), cta, font=cf, fill=ACC[2])
    for i in range(3):
        img.crop((TW * i, 0, TW * (i + 1), H)).save(f"{prefix}-{i + 1}.jpg", "JPEG", quality=92)
    prev = Image.new("RGB", (W + 2 * 8, H), (255, 255, 255))
    for i in range(3):
        prev.paste(img.crop((TW * i + 34, 0, TW * (i + 1) - 34, H)), (i * (TW + 8) + 34, 0))
    prev.resize((prev.width // 3, prev.height // 3)).save(f"{prefix}-preview.jpg", quality=85)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
