"""Turn a real (landscape or square) video from Pak D into a 1080x1920 Reel for @qode.official.
Usage: python3 qode/tools/make_video_reel.py spec.json out.mp4 [--frames dir]
spec: {"video": path (relative to spec), "speed": 1.0, "trim": [start, end] (seconds in the source, optional),
       "bg": "light"|"dark", "accent": [r,g,b],
       "title": str (use \n), "subtitle": str,
       "captions": [{"start": s, "end": s, "kicker": str, "text": str}]  (times in the SOURCE video),
       "cta": "DM @qode.official"}
The source video sits full width in the middle; title on top, timed Indonesian captions below.
Source audio is dropped (silent AAC track; Pak D adds music in the app). No emoji (font has none).
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
INTER = "/usr/share/fonts/opentype/inter/"
MONO = "/usr/share/fonts/truetype/jetbrains-mono/"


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


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", path], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    return j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"]["duration"])


def main(spec_path, out, frames_dir=None):
    s = json.load(open(spec_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(spec_path))
    src = os.path.join(base, s["video"])
    vw, vh, dur = probe(src)
    t0, t1 = s.get("trim", [0, dur])
    speed = float(s.get("speed", 1.0))
    light = s.get("bg", "light") == "light"
    bg = (255, 255, 255) if light else (8, 12, 20)
    fg = (12, 16, 24) if light else (245, 247, 250)
    grey = (90, 98, 112) if light else (190, 198, 210)
    acc = tuple(s.get("accent", [37, 99, 235]))
    vid_h = round(W * vh / vw / 2) * 2
    vid_y = 520
    tmp = tempfile.mkdtemp()

    # base layer: header, title, subtitle, CTA
    base_img = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(base_img)
    d.text((72, 96), "</>", font=mono("JetBrainsMono-Bold.ttf", 42), fill=acc)
    d.text((168, 98), "qode.official", font=inter("Inter-SemiBold.otf", 38), fill=fg)
    tf = inter("InterDisplay-Bold.otf", 84)
    y = 200
    tl = wrap(d, s["title"], tf, W - 144)
    if len(tl) > 2: raise SystemExit("title overflow")
    for ln in tl:
        d.text((72, y), ln, font=tf, fill=fg); y += 96
    if s.get("subtitle"):
        sl = wrap(d, s["subtitle"], inter("Inter-Regular.otf", 40), W - 144)
        if len(sl) > 2 or y + 52 * len(sl) > vid_y - 20: raise SystemExit("subtitle overflow")
        for ln in sl:
            d.text((72, y + 8), ln, font=inter("Inter-Regular.otf", 40), fill=grey); y += 52
    d.line((72, vid_y - 24, W - 72, vid_y - 24), fill=(225, 229, 236) if light else (40, 48, 62), width=2)
    d.line((72, vid_y + vid_h + 24, W - 72, vid_y + vid_h + 24), fill=(225, 229, 236) if light else (40, 48, 62), width=2)
    if s.get("cta"):
        cf = mono("JetBrainsMono-Bold.ttf", 44); tw = d.textlength(s["cta"], font=cf)
        d.rounded_rectangle((72, H - 240, 72 + tw + 56, H - 160), radius=40, outline=acc, width=4)
        d.text((100, H - 226), s["cta"], font=cf, fill=acc)
    base_img.save(f"{tmp}/base.png")

    # caption layers
    caps = []
    cap_y = vid_y + vid_h + 70
    for i, c in enumerate(s.get("captions", [])):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        y = cap_y
        if c.get("kicker"):
            kf = inter("Inter-Bold.otf", 34); k = c["kicker"].upper(); tw = d.textlength(k, font=kf)
            d.rounded_rectangle((72, y, 72 + tw + 40, y + 52), radius=26, fill=acc)
            d.text((92, y + 7), k, font=kf, fill=(255, 255, 255)); y += 80
        hf = inter("InterDisplay-Bold.otf", 64)
        lines = wrap(d, c["text"], hf, W - 144)
        if y + len(lines) * 78 > H - 280: raise SystemExit(f"caption overflow: {c['text']}")
        for ln in lines:
            d.text((72, y), ln, font=hf, fill=fg); y += 78
        p = f"{tmp}/cap{i}.png"; lay.save(p)
        a = max(0.0, (c["start"] - t0) / speed); b = max(0.0, (c["end"] - t0) / speed)
        caps.append((p, a, b))

    inputs = ["-loop", "1", "-i", f"{tmp}/base.png", "-ss", str(t0), "-to", str(t1), "-i", src]
    for p, _, _ in caps: inputs += ["-loop", "1", "-i", p]
    out_len = (t1 - t0) / speed
    fc = [f"[1:v]setpts=(PTS-STARTPTS)/{speed},scale={W}:{vid_h},fps=30[v]",
          f"[0:v][v]overlay=0:{vid_y}:shortest=1[s0]"]
    last = "s0"
    for i, (p, a, b) in enumerate(caps):
        fc.append(f"[{last}][{i + 2}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[s{i + 1}]"); last = f"s{i + 1}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", f"{len(caps) + 2}:a",
                    "-t", f"{out_len:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", "30",
                    "-b:v", "6M", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    if frames_dir:
        os.makedirs(frames_dir, exist_ok=True)
        for i, (_, a, b) in enumerate(caps):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{(a + b) / 2:.2f}", "-i", out, "-frames:v", "1",
                            os.path.join(frames_dir, f"cap-{i + 1:02d}.jpg")], check=True)
    print(out, round(out_len, 1), "s")


if __name__ == "__main__":
    a = sys.argv[1:]
    fd = None
    if "--frames" in a:
        i = a.index("--frames"); fd = a[i + 1]; del a[i:i + 2]
    main(a[0], a[1], fd)
