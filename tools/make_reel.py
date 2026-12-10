"""Render a 1080x1920 MP4 Reel for @gooddeeds_forothers from a scene spec.
Usage: python3 tools/make_reel.py spec.json out.mp4
spec: {"theme": "sunrise|sage|ocean|rose",
       "scenes": [{"kicker": str, "headline": str, "body": str, "seconds": 3.5}, ...] (3-5),
       "outro": str (closing line, optional), "handle": "@gooddeeds_forothers"}
Scene 1 is the hook. A closing scene with the outro and handle is added automatically.
Text stays inside the Reels safe zone (clear of the caption at the bottom and the buttons on the right).
Exits 1 if a scene's text would overflow: shorten and retry. No emoji (Inter has none).
Also writes out-scenes/NN.png (one still per scene) for a visual check.
Output: H.264 30 fps yuv420p + silent AAC track (Reels-compatible).
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from make_card import THEMES, font, wrap

W, H, FPS = 1080, 1920, 30
X0, X1 = 90, W - 170          # right margin leaves room for the Reels buttons
Y_TOP, Y_MAX = 330, 1450      # bottom ~470 px is covered by the caption


def background(theme):
    c1, c2, ink = THEMES.get(theme, THEMES["sunrise"])
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3)))
    d.text((X0, 200), "gooddeeds_forothers", font=font("Inter-SemiBold.otf", 40), fill=ink)
    return img, c2, ink


def scene_img(base, c2, ink, sc, idx, total):
    img = base.copy(); d = ImageDraw.Draw(img)
    kf, bf = font("Inter-Bold.otf", 38), font("Inter-Medium.otf", 50)
    hf = font("InterDisplay-Bold.otf", 100 if sc.get("closing") else 90)
    maxw = X1 - X0 - 20
    blocks = []  # (lines, font, fill, line height, gap after)
    if sc.get("kicker"): blocks.append(([sc["kicker"].upper()], kf, ink, 50, 40))
    blocks.append((wrap(d, sc["headline"], hf, maxw), hf, ink, 108, 44))
    if sc.get("body"): blocks.append((wrap(d, sc["body"], bf, maxw), bf, (70, 70, 70), 70, 0))
    hgt = sum(len(b[0]) * b[3] + b[4] for b in blocks)
    if hgt > Y_MAX - Y_TOP: sys.exit(f"text overflow in scene {idx + 1}: {hgt}px > {Y_MAX - Y_TOP}; shorten it")
    y = Y_TOP + (Y_MAX - Y_TOP - hgt) // 2  # centre the block in the safe zone
    d.rounded_rectangle((X0 - 40, y - 70, X1 + 40, y + hgt + 60), radius=56, fill=(255, 255, 255))
    for lines, f, fill, lh, gap in blocks:
        for ln in lines:
            d.text((X0 + 10, y), ln, font=f, fill=fill); y += lh
        y += gap
    for k in range(total):  # progress dots
        cx = W // 2 - (total - 1) * 22 + k * 44
        d.ellipse((cx - 9, Y_MAX + 110 - 9, cx + 9, Y_MAX + 110 + 9), fill=ink if k == idx else (255, 255, 255))
    return img


def main(spec_path, out):
    s = json.load(open(spec_path, encoding="utf-8"))
    base, c2, ink = background(s.get("theme", "sunrise"))
    scenes = list(s["scenes"])
    scenes.append({"closing": True, "kicker": "", "headline": s.get("outro") or "Kebaikan kecil, kepercayaan besar.",
                   "body": "Follow " + s.get("handle", "@gooddeeds_forothers"), "seconds": 3.0})
    stills = [scene_img(base, c2, ink, sc, i, len(scenes)) for i, sc in enumerate(scenes)]
    sd = out[:-4] + "-scenes"; os.makedirs(sd, exist_ok=True)
    for i, im in enumerate(stills): im.save(f"{sd}/{i + 1:02d}.png")
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "64k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    fade = int(0.4 * FPS); n = 0
    for i, (sc, im) in enumerate(zip(scenes, stills)):
        frames = int(float(sc.get("seconds", 3.5)) * FPS)
        for k in range(frames):
            if i > 0 and k < fade:  # crossfade from the previous scene
                ff.stdin.write(Image.blend(stills[i - 1], im, (k + 1) / fade).tobytes())
            else:
                ff.stdin.write(im.tobytes())
            n += 1
    ff.stdin.close()
    if ff.wait() != 0: sys.exit("ffmpeg failed")
    print(out, f"{n / FPS:.1f}s", "scenes:", sd)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
