# Setup YouTube Shorts: gooddeeds, Qode, Kumpaw

Sekali setup, sekitar 20-30 menit. Setelah itu Shorts terunggah otomatis:

| Brand | Kapan | Isi Short |
|---|---|---|
| Qode | pagi, setelah Reel IG terbit | Reel yang sama |
| Gooddeeds | malam (18:00 WIB), setelah panorama lengkap | video 18 detik dari 3 tile panorama hari itu |
| Kumpaw | malam (18:00 WIB), setelah panorama lengkap | video 18 detik dari 3 tile panorama hari itu |

Selama langkah 5 belum selesai, run terjadwal hanya mencatat "YOUTUBE SKIPPED" dan Instagram tetap jalan normal.

## 1. Buat 3 channel YouTube (satu akun Google cukup)
1. Buka https://www.youtube.com/channel_switcher (login dengan akun Google Pak D).
2. Klik **Buat channel**, isi nama: `gooddeeds_forothers`. Ulangi untuk `Qode` dan `Kumpaw`.
   Ini membuat "brand account", jadi ketiganya bisa dikelola satu akun.
3. Opsional: foto profil (logo Kumpaw ada di project files `kumpaw/assets/logo/`), handle
   (mis. @gooddeeds_forothers, @qode.official, @kumpaw.app jika tersedia), dan deskripsi channel.

## 2. Buat project Google Cloud dan aktifkan API
1. https://console.cloud.google.com/projectcreate , nama `Social Media Agent`, **Create**. Gratis, tidak perlu billing.
2. https://console.cloud.google.com/apis/library/youtube.googleapis.com , pastikan project tadi terpilih, **Enable**.

## 3. Layar izin OAuth
1. https://console.cloud.google.com/auth/overview , **Get started**.
   App name `Social Media Agent`, support email = email Pak D, Audience **External**, contact email = email Pak D, setujui, **Create**.
2. Menu **Audience**, klik **Publish app**, konfirmasi. Status harus **In production**.
   Penting: jika dibiarkan "Testing", Google mematikan token setiap 7 hari.
   Verifikasi Google tidak diperlukan untuk dipakai sendiri; nanti hanya muncul peringatan "Google hasn't verified this app".

## 4. Buat OAuth client
1. Menu **Clients**, **Create client**, Application type **Web application**, nama `yt-uploader`.
2. Di **Authorized redirect URIs** klik **Add URI**, isi persis: `https://developers.google.com/oauthplayground`
3. **Create**. Salin **Client ID** dan **Client secret** (simpan sementara di Notepad, jangan dikirim ke chat).

## 5. Ambil refresh token per channel (ulangi 3x: gooddeeds, Qode, Kumpaw)
1. Buka https://developers.google.com/oauthplayground
2. Klik ikon gear (kanan atas), centang **Use your own OAuth credentials**, isi Client ID dan Client secret.
3. Di kotak "Input your own scopes" (kiri bawah Step 1) tempel:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly`
   lalu **Authorize APIs**.
4. Pilih akun Google, lalu pada "Choose an account or brand account" pilih **channel brand yang sesuai**.
   Pada peringatan "Google hasn't verified this app" klik **Advanced**, **Go to Social Media Agent**, **Continue/Allow**.
5. Kembali di Playground, Step 2: **Exchange authorization code for tokens**. Salin **Refresh token** (diawali `1//`).
6. Ulangi dari langkah 3 untuk channel berikutnya (pilih brand account lain di langkah 4).

## 6. Simpan di environment (bukan di chat)
Buka Project settings, Cloud environment, gear di environment **Default**, bagian environment variables, tambahkan:

```
YT_CLIENT_ID=<client id>
YT_CLIENT_SECRET=<client secret>
YT_REFRESH_TOKEN_GOODDEEDS=<refresh token channel gooddeeds>
YT_REFRESH_TOKEN_QODE=<refresh token channel Qode>
YT_REFRESH_TOKEN_KUMPAW=<refresh token channel Kumpaw>
```

Simpan. Setelah menyimpan, cek bahwa allowed hosts masih berisi `graph.facebook.com` dan `graph.instagram.com`
(pernah terhapus saat menyimpan setting). Lalu kabari Claude: Claude akan menjalankan
`python3 tools/yt_upload.py --check --account <brand>` untuk memastikan tiap token mengarah ke channel yang benar.

## Ganti channel sebuah brand (contoh: Qode ke @qodeofficial5477, 2026-12-11)
Channel ditentukan oleh refresh token, dan `youtube.channel_id` di config.json brand menjaga agar video
tidak pernah ter-upload ke channel lain (kalau token salah channel: "YOUTUBE SKIPPED", Instagram tetap jalan).
1. Login YouTube di browser dengan akun Google yang memegang channel tujuan (pemilik atau Manager channel).
2. Ulangi langkah 5 di atas (OAuth Playground, client `yt-uploader` yang sama). Di "Choose an account or
   brand account" pilih channel tujuan (untuk Qode: **Qode Official**, @qodeofficial5477).
3. Ganti nilai env var brand itu di environment Default (untuk Qode: `YT_REFRESH_TOKEN_QODE`) dengan token baru.
4. Kabari Claude; `python3 tools/yt_upload.py --check --account qode` harus menulis `OK`.

Channel saat ini: gooddeeds UCD2s6ZT9SfdaRXdpQA1s8KQ, Qode UCt32FeZxsr3tnUulFcYEZeg (@qodeofficial5477,
sebelumnya UCD8dnGuBkk0jPVGxOdGo47g @qode.official), Kumpaw UCkaKOCyXh_0B8Qi8Wv1LQkw.

## Catatan teknis
- Kuota: upload punya jatah sendiri, 100 upload/hari per project Google Cloud; kita pakai 3/hari.
- Shorts = video vertikal, maksimal 3 menit. Semua video kita 1080x1920, 17-18 detik.
- Tools: `tools/make_short.py` (panorama ke video), `tools/yt_upload.py` (upload + log anti-dobel
  `youtube-uploads.json`), `tools/yt_auth.py` (alternatif langkah 5 lewat command line, butuh client tipe Desktop app).
- Token dicabut / error `invalid_grant`: ulangi langkah 5 untuk channel itu dan ganti env var-nya.
