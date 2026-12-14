# Draft Reel: Qscale versi web (belum dijadwalkan)
Source: Drive daunmint, Google Doc "Dokumentasi ... Smart Scale" (2025, integration guide). Facts used: runs in
Chromium browsers (Chrome/Edge/Opera), USB-to-serial connection, camera permission, weight returned when stable,
camera photo (takePicture). The two browser-permission screenshots come from that doc; the device list is blurred
(no component brand). Class name in scene 6 is shown as "Qscale" (the real class name contains the client: never show it).
Never name the bank/client. PUBLISHED 2026-12-14 21:37 WIB (Reels tab only), see published.json.
Render: python3 make-scenes.py <outdir> <dir with image1.png,image2.jpg>; then
python3 qode/tools/make_photo_reel.py reel-spec.json reel.mp4 --frames frames
