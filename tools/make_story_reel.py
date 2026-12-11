"""Turn a story carousel's slides into a silent 1080x1920 Reel slideshow (music is attached at publish time
via the Instagram Audio API: publish.py --audio-id ID).
Usage: python3 tools/make_story_reel.py posts/stories/YYYY-MM-DD-topic [--seconds 4.5]
  reads <prefix>-01.jpg ... (from tools/make_story.js), writes <prefix>-reel.mp4.
Each 1080x1350 slide sits centred on a blurred, darkened copy of itself, with slide-left transitions.
"""
import glob, subprocess, sys

prefix = sys.argv[1]
sec = float(sys.argv[sys.argv.index("--seconds") + 1]) if "--seconds" in sys.argv else 4.5
slides = sorted(glob.glob(prefix + "-[0-9][0-9].jpg"))
assert len(slides) >= 2, "no slides found for " + prefix
X = 0.5  # crossfade seconds
fps = 30
inputs, filters = [], []
for i, f in enumerate(slides):
    d = sec + (X if i < len(slides) - 1 else 0) + (1.0 if i == len(slides) - 1 else 0)
    inputs += ["-loop", "1", "-t", f"{d:.2f}", "-i", f]
    filters.append(
        f"[{i}:v]split[a{i}][b{i}];"
        f"[a{i}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.12[bg{i}];"
        f"[b{i}]scale=1080:1350[fg{i}];"
        f"[bg{i}][fg{i}]overlay=0:285,format=yuv420p,setsar=1,fps={fps}[v{i}]")
chain, last, off = [], "v0", 0.0
for i in range(1, len(slides)):
    off += sec
    chain.append(f"[{last}][v{i}]xfade=transition=slideleft:duration={X}:offset={off:.2f}[x{i}]")
    last = f"x{i}"
fc = ";".join(filters + chain)
out = prefix + "-reel.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-filter_complex", fc, "-map", f"[{last}]", "-map", f"{len(slides)}:a", "-shortest",
                "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(fps),
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
print("ok", out)
