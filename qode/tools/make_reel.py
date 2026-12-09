"""Render a 1080x1920 MP4 Reel for @qode.official: animated terminal tips.
Usage: python3 qode/tools/make_reel.py spec.json out.mp4
spec: {"theme": "midnight|terminal|cobalt|violet", "title": str, "subtitle": str,
       "steps": [{"cmd": str, "desc": str}, ...] (2-4), "outro": str, "cta": str,
       "prompt": "$" (line prefix; use ">" for non-command steps)}
Needs ffmpeg (libx264 + aac). Output: H.264 30fps + silent AAC track (Reels-compatible).
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from make_card import THEMES, inter, mono, wrap, WHITE, GREY

W, H, FPS = 1080, 1920, 30

def bg(theme):
    top, bot, acc = THEMES[theme]
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)))
    for gy in range(40, H, 54):
        for gx in range(40, W, 54):
            d.point((gx, gy), fill=tuple(min(255, c + 28) for c in top))
    d.text((80, 120), "</>", font=mono("JetBrainsMono-Bold.ttf", 44), fill=acc)
    d.text((180, 122), "qode.official", font=inter("Inter-SemiBold.otf", 40), fill=WHITE)
    return img, acc, bot

def centered(d, lines, f, y, fill, lh):
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=fill); y += lh
    return y

def main(spec_path, out):
    s = json.load(open(spec_path, encoding="utf-8"))
    base, acc, bot = bg(s.get("theme", "midnight"))
    tmp = tempfile.mkdtemp(); n = 0
    def emit(img, frames):
        nonlocal n
        for _ in range(frames):
            img.save(f"{tmp}/f{n:05d}.png", compress_level=1); n += 1
    hf, sf = inter("InterDisplay-Bold.otf", 92), inter("Inter-Regular.otf", 44)
    cf, df = mono("JetBrainsMono-Bold.ttf", 46), inter("Inter-Regular.otf", 40)
    # intro
    for k in range(int(2.8 * FPS)):
        img = base.copy(); d = ImageDraw.Draw(img)
        a = min(1, k / 12)
        col = tuple(int(c * a) for c in WHITE)
        y = centered(d, wrap(d, s["title"], hf, W - 160), hf, 800, col, 110)
        centered(d, wrap(d, s.get("subtitle", ""), sf, W - 200), sf, y + 40, tuple(int(c * a) for c in GREY), 60)
        emit(img, 1)
    # terminal steps
    steps = s["steps"]
    px0, py0, px1 = 60, 520, W - 60
    for i, st in enumerate(steps):
        pr = s.get("prompt", "$") + " "
        cmd = pr + st["cmd"]
        if d.textlength(cmd, font=cf) > px1 - px0 - 100: raise SystemExit(f"cmd too long: {cmd}")
        typing = len(cmd) * 2; hold = int(2.4 * FPS)
        for k in range(typing + hold):
            img = base.copy(); d = ImageDraw.Draw(img)
            d.text((80, 440), f"{i + 1}/{len(steps)}", font=mono("JetBrainsMono-Medium.ttf", 36), fill=acc)
            # window
            py1 = 1420
            d.rounded_rectangle((px0, py0, px1, py1), radius=30, fill=tuple(min(255, c + 8) for c in base.getpixel((5, 5))), outline=tuple(min(255, c + 50) for c in bot), width=3)
            d.rounded_rectangle((px0 + 2, py0 + 2, px1 - 2, py0 + 70), radius=28, fill=tuple(min(255, c + 18) for c in bot))
            for j, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
                d.ellipse((px0 + 32 + j * 42, py0 + 24, px0 + 56 + j * 42, py0 + 48), fill=c)
            y = py0 + 130
            for prev in steps[:i]:
                d.text((px0 + 50, y), pr + prev["cmd"], font=cf, fill=GREY); y += 90
            shown = cmd[:min(len(cmd), k // 2 + 1)]
            d.text((px0 + 50, y), shown, font=cf, fill=WHITE)
            if (k // 15) % 2 == 0:
                cx = px0 + 50 + d.textlength(shown, font=cf) + 6
                d.rectangle((cx, y + 6, cx + 24, y + 56), fill=acc)
            if k >= typing:
                a = min(1, (k - typing) / 10)
                dy = y + 110
                for ln in wrap(d, "# " + st["desc"], df, px1 - px0 - 110):
                    d.text((px0 + 50, dy), ln, font=df, fill=tuple(int(acc[c] * a + 20 * (1 - a)) for c in range(3))); dy += 58
            emit(img, 1)
    # outro
    for k in range(int(3.2 * FPS)):
        img = base.copy(); d = ImageDraw.Draw(img)
        a = min(1, k / 12)
        y = centered(d, wrap(d, s["outro"], hf, W - 160), hf, 840, tuple(int(c * a) for c in WHITE), 110)
        centered(d, [s.get("cta", "")], mono("JetBrainsMono-Bold.ttf", 44), y + 50, tuple(int(c * a) for c in acc), 60)
        emit(img, 1)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.png",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(FPS), "-b:v", "5M",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    print(out, n / FPS, "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
