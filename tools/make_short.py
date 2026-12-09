"""Turn a 3-tile panorama (the day's IG grid row) into a 1080x1920 YouTube Short / vertical video.
Usage: python3 tools/make_short.py <prefix> out.mp4 [--hold 4.0] [--handle @account]
<prefix> = path without the -1/-2/-3 suffix, e.g. kumpaw/posts/2026-12-10 or posts/panorama/2026-12-10.
Reads <prefix>-1.jpg (left), -2.jpg, -3.jpg (each 1080x1350), stitches them, and films a camera move:
hold on tile 1, slide to tile 2, slide to tile 3, then zoom out to the whole panorama. The background is
the panorama blurred and darkened. Output: H.264 30 fps yuv420p + silent AAC track, about 17 s (under the
3-minute Shorts limit). Needs ffmpeg and Pillow.
"""
import subprocess, sys
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
TW, TH = 1080, 1350

def ease(t): return t * t * (3 - 2 * t)

def main(prefix, out, hold=4.0, handle=""):
    tiles = [Image.open(f"{prefix}-{i}.jpg").convert("RGB").resize((TW, TH)) for i in (1, 2, 3)]
    pano = Image.new("RGB", (TW * 3, TH))
    for i, t in enumerate(tiles): pano.paste(t, (i * TW, 0))
    # background: panorama scaled to cover 1080x1920, blurred, darkened
    bg = pano.resize((int(TW * 3 * H / TH), H))
    bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    if handle:  # brand handle in the empty top band
        d = ImageDraw.Draw(bg)
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 46)
        d.text(((W - d.textlength(handle, font=f)) / 2, 170), handle, font=f, fill=(255, 255, 255))

    # camera keyframes: (centre x in panorama px, visible width in panorama px)
    shots = []
    hold_f, move_f = int(hold * FPS), int(0.8 * FPS)
    centres = [TW / 2, TW * 1.5, TW * 2.5]
    for i, cx in enumerate(centres):
        shots += [(cx, TW)] * hold_f
        if i < 2:
            nx = centres[i + 1]
            shots += [(cx + (nx - cx) * ease(k / move_f), TW) for k in range(1, move_f + 1)]
    zoom_f = int(1.4 * FPS)
    cx0, cx1 = centres[2], TW * 1.5
    shots += [(cx0 + (cx1 - cx0) * ease(k / zoom_f), TW + (TW * 3 - TW) * ease(k / zoom_f))
              for k in range(1, zoom_f + 1)]
    shots += [(cx1, TW * 3)] * int(3.0 * FPS)

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "64k", "-shortest", "-movflags", "+faststart", out],
        stdin=subprocess.PIPE)
    last, last_key = None, None
    for cx, vw in shots:
        key = (round(cx, 1), round(vw, 1))
        if key != last_key:
            left = cx - vw / 2
            region = pano.crop((int(left), 0, int(left + vw), TH))
            sc = W / vw
            region = region.resize((W, max(1, int(TH * sc))), Image.LANCZOS)
            frame = bg.copy()
            frame.paste(region, (0, (H - region.height) // 2))
            last, last_key = frame.tobytes(), key
        ff.stdin.write(last)
    ff.stdin.close()
    if ff.wait() != 0: sys.exit("ffmpeg failed")
    print(out, f"{len(shots) / FPS:.1f}s")

if __name__ == "__main__":
    a = sys.argv[1:]
    hold = float(a[a.index("--hold") + 1]) if "--hold" in a else 4.0
    handle = a[a.index("--handle") + 1] if "--handle" in a else ""
    main(a[0], a[1], hold, handle)
