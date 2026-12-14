"""Render a 1080x1920 MP4 Reel for @qode.official from a sequence of photos (slow zoom + captions).
Usage: python3 qode/tools/make_photo_reel.py spec.json out.mp4 [--frames dir]
spec: {"accent": [r,g,b] (optional), "scenes": [{"image": path (relative to spec), "kicker": str,
       "headline": str, "body": str (optional), "seconds": float, "zoom": "in"|"out"}],
       "cta": str (shown on the last scene, optional)}
Images should be 1080x1920 (9:16). No emoji (the font has none). Exits on text overflow.
--frames dir: also save one still per scene (for review).
Output: H.264 30fps + silent AAC track (Reels-compatible).
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
INTER = "/usr/share/fonts/opentype/inter/"
MONO = "/usr/share/fonts/truetype/jetbrains-mono/"
WHITE, GREY = (245, 247, 250), (205, 212, 224)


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


def gradient():
    g = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y - H * 0.45) / (H * 0.55))
        top = max(0.0, (H * 0.16 - y) / (H * 0.16))
        g.putpixel((0, y), int(255 * min(1, 0.92 * t ** 1.3 + 0.55 * top)))
    return g.resize((W, H))


def text_layer(sc, acc, cta, idx, total):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((72, 96), "</>", font=mono("JetBrainsMono-Bold.ttf", 42), fill=acc)
    d.text((168, 98), "qode.official", font=inter("Inter-SemiBold.otf", 38), fill=WHITE)
    # progress dots
    for i in range(total):
        x = W - 72 - (total - i) * 34
        d.rounded_rectangle((x, 116, x + 24, 124), radius=4, fill=acc if i <= idx else (255, 255, 255, 90))
    kf, hf, bf = inter("Inter-Bold.otf", 34), inter("InterDisplay-Bold.otf", 84), inter("Inter-Regular.otf", 42)
    hl = wrap(d, sc["headline"], hf, W - 144)
    bl = wrap(d, sc.get("body", ""), bf, W - 144) if sc.get("body") else []
    if len(hl) > 4 or len(bl) > 3: raise SystemExit(f"text overflow: {sc['headline']}")
    block = 60 + len(hl) * 98 + (30 + len(bl) * 56 if bl else 0) + (110 if cta else 0)
    y = H - 170 - block
    kick = sc.get("kicker", "").upper()
    if kick:
        tw = d.textlength(kick, font=kf)
        d.rounded_rectangle((72, y, 72 + tw + 40, y + 52), radius=26, fill=acc)
        d.text((92, y + 7), kick, font=kf, fill=(10, 18, 30))
    y += 80
    for ln in hl:
        d.text((72, y), ln, font=hf, fill=WHITE); y += 98
    if bl:
        y += 18
        for ln in bl:
            d.text((72, y), ln, font=bf, fill=GREY); y += 56
    if cta:
        y += 40
        cf = mono("JetBrainsMono-Bold.ttf", 44)
        tw = d.textlength(cta, font=cf)
        d.rounded_rectangle((72, y, 72 + tw + 56, y + 80), radius=40, outline=acc, width=4)
        d.text((100, y + 14), cta, font=cf, fill=acc)
    return lay


def main(spec_path, out, frames_dir=None):
    s = json.load(open(spec_path, encoding="utf-8"))
    base_dir = os.path.dirname(os.path.abspath(spec_path))
    acc = tuple(s.get("accent", [94, 234, 212]))
    grad = gradient()
    tmp = tempfile.mkdtemp(); n = 0
    scenes = s["scenes"]
    if frames_dir: os.makedirs(frames_dir, exist_ok=True)
    for i, sc in enumerate(scenes):
        img = Image.open(os.path.join(base_dir, sc["image"])).convert("RGB")
        if img.size != (W, H):
            r = max(W / img.width, H / img.height)
            img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
            l, t = (img.width - W) // 2, (img.height - H) // 2
            img = img.crop((l, t, l + W, t + H))
        dark = Image.new("RGB", (W, H), (6, 10, 18))
        lay = text_layer(sc, acc, s.get("cta") if i == len(scenes) - 1 else None, i, len(scenes))
        frames = int(sc.get("seconds", 3.2) * FPS)
        for k in range(frames):
            p = k / max(1, frames - 1)
            z = 1.0 + 0.08 * (p if sc.get("zoom", "in") == "in" else 1 - p)
            cw, ch = W / z, H / z
            fr = img.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((W, H), Image.BILINEAR)
            fr = Image.composite(dark, fr, grad)
            a = min(1.0, k / 10)
            if a < 1:
                l2 = lay.copy(); l2.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); fr.paste(l2, (0, 0), l2)
            else:
                fr.paste(lay, (0, 0), lay)
            if i > 0 and k < 8:  # short crossfade from black
                fr = Image.blend(Image.new("RGB", (W, H)), fr, 0.35 + 0.65 * k / 8)
            fr.save(f"{tmp}/f{n:05d}.png", compress_level=1); n += 1
            if frames_dir and k == frames - 1:
                fr.save(os.path.join(frames_dir, f"scene-{i + 1:02d}.jpg"), quality=88)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.png",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(FPS), "-b:v", "6M",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    print(out, round(n / FPS, 1), "s")


if __name__ == "__main__":
    fd = sys.argv[sys.argv.index("--frames") + 1] if "--frames" in sys.argv else None
    main(sys.argv[1], sys.argv[2], fd)
