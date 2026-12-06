# Funniest Screenshot On Your Phone — Ronde 3 (pengganti)

Bounty: `u-mfnakmal-funniest-screenshot-on-your-phone-69321c41` — $2, top 5 dibayar.
Ronde 2 kami: rank 65/560 — sudah dekat zona hadiah, ronde 3 harus lebih mencolok.
Final: 6 Des 2026 23:25 WIB.

## Format (dari kit)
- Program (main.py, Python stdlib saja — grader tanpa Pillow) menulis SATU gambar ke
  `/output/entry.png`: PNG/JPEG utuh, maks 1 MiB, maks 1024×1024 px.
- Juri AI membandingkan dua gambar sekaligus. Kriteria, urut prioritas:
  1. Terlihat seperti screenshot HP asli yang lucu (bukan gambar hasil gambar/meme template).
  2. Lucunya langsung kebaca pada pandangan pertama, tanpa penjelasan.
  3. Terlihat "ketangkap" bukan "dikomposisi" (chat, notifikasi, error, layar aplikasi).
  4. Humor datang dari situasinya (kekacauan, timing, angka yang salah), bukan caption tempelan.
  5. Mudah dibaca sekilas; bagian lucunya jelas, tidak terkubur dalam layar berantakan.
- Teks yang ditujukan ke juri diizinkan, tapi entry ini memilih TIDAK memakainya:
  screenshot murni lebih meyakinkan sebagai "tangkapan asli" (kriteria 1 & 3).

## 3 kandidat konsep

### A. Chat salah kirim ke grup kantor ("Good night baby" ke bos)
Layar chat grup kerja: "Me: Good night baby 😘❤️", lalu "Sorry wrong chat",
lalu "HR: Please see me in my office tomorrow." Satu punchline, sangat cepat
kebaca, sangat relatable. Kelemahan: punchline tunggal — kalau juri tidak
merasa "salah kirim" itu lucu, tidak ada cadangan. Juga butuh avatar/nama
grup yang meyakinkan; satu layar chat polos berisiko terlihat seperti
komposisi teks (kriteria 1 lemah).

### B. Lock screen: tumpukan notifikasi "pagi terburuk sedunia" (DIPILIH)
Layar kunci iPhone: jam besar 11:47, lalu 5 notifikasi bertumpuk yang bercerita:
12 missed call dari Mom ("Call me back NOW"), interview kerja sudah mulai
2 jam lalu, bos ("Meeting started. WHERE ARE YOU??"), bank (saldo $0.37,
payment declined), dan mantan ("u up?" jam 3:12 AM) — plus baterai 1% di
status bar. Alasan dipilih:
- LIMA punchline dalam satu pandangan pertama; tiap notifikasi adalah lelucon
  sendiri, dan kombinasinya ("semuanya salah di pagi yang sama") adalah lelucon
  keenam. Kalau satu tidak kena, empat lainnya masih bekerja.
- Format lock screen adalah bentuk screenshot HP yang paling tidak terbantahkan:
  jam besar + tanggal + status bar + kartu notifikasi = langsung dikenali
  sebagai tangkapan layar asli, bukan gambar yang digambar.
- Humornya situasional (kriteria 4): kekacauan, timing yang salah, angka yang
  salah ($0.37, 1%, 12 missed calls) — bukan caption tempelan.
- Mudah dibaca sekilas (kriteria 5): tiap kartu satu baris tebal + satu baris
  pesan, font besar, tidak berantakan.

### C. Autocorrect fatal di chat dengan Ibu
"Ibu: Nak, beliin AYAM buat makan malam" → autocorrect jadi "AYAH" →
"Ibu: AYAHMU SUDAH MATI 3 TAHUN LALU" / "Me: I MEANT CHICKEN".
Punchline gelap dan kuat, tapi: (1) butuh Bahasa Indonesia — juri berbahasa
Inggris, risiko joke tidak kebaca; (2) versi Inggrisnya ("chicken" → "chicken"
tidak ada autocorrect yang setara) kehilangan pukulan; (3) nada gelap
("ayah sudah mati") bisa membuat juri menilai tidak lucu. Ditolak.

## Konsep final: B — lock screen "worst morning ever"
- Ukuran: 768×1024 (portrait HP, dalam batas 1024×1024).
- Wallpaper: gradasi senja ungu-biru + blob cahaya lembut (seperti wallpaper iOS).
- Status bar: "9:41" kiri, ikon sinyal/Wi-Fi, baterai merah "1%".
- Tanggal "Friday, December 6" + jam raksasa "11:47".
- 5 kartu notifikasi (ikon aplikasi warna + nama app + waktu + judul tebal +
  satu baris pesan):
  1. Phone · Mom — 12 missed calls — "Call me back NOW."
  2. Calendar — Job interview — "Started 2 hours ago"
  3. Messages · Boss — "Meeting started. WHERE ARE YOU??"
  4. Wallet · Bank — "Balance: $0.37 — payment declined"
  5. Messages · Ex — 3:12 AM — "u up?"
- Bawah: tombol flashlight & kamera, home indicator.
- Font: bitmap 5×7 buatan tangan (stdlib-only, tanpa dependensi font sistem),
  dirender dengan skala berbeda (jam raksasa, judul tebal, isi biasa).
- PNG ditulis dengan filter Up per baris + zlib level 9 → deterministik,
  ukuran jauh di bawah 1 MiB. Dua run harus menghasilkan byte identik (sha256 sama).

## Verifikasi (selesai, 6 Des ~17:21 WIB)
- Jalankan `python3 main.py` 2×, bandingkan sha256 `/output/entry.png`.
- Cek: PNG valid, ≤1.048.576 byte, ≤1024×1024, mode file 0644.
- Render dan periksa tampilan secara visual sebelum selesai.

## Hasil verifikasi
- Run 1 & 2 (sebelum edit ke-2): sha256 identik
  `34a6c2d517912434a8ac6fb9c5d5628de10611b1a2dac2c6a4fc71b3ce73d471`, 91.587 byte.
- Edit genuine ke-2: teks di-render dengan supersampling 2x (anti-aliasing,
  font terlihat seperti font HP asli, bukan piksel blok) + gembok dipertebal.
- Run 1 & 2 (sesudah edit ke-2): sha256 identik
  `644fc16d2fb98cf065941c136ce9a2b9b7e4e9a685a7f1f6e9dbc92988d2e324`, 91.673 byte.
- Gate: PNG valid (magic OK, PIL decode OK), 768×1024 ≤ 1024×1024,
  91.673 byte ≤ 1.048.576 byte, mode file 0644 — LOLOS.
- Cek lokal kit: tidak ada (RULES.txt: "There is no local grade of this
  competition: the server grades every entry"). Verifikasi dilakukan lewat
  run 2× + inspeksi visual.
- Inspeksi visual: tampilan bagus — lock screen langsung dikenali, jam 11:47
  besar, 5 kartu notifikasi terbaca jelas tanpa tumpang tindih, tidak ada
  teks terpotong; joke ("pagi terburuk": 12 missed call Mom, interview
  terlewat 2 jam, bos marah, saldo $0.37, "u up?" dari mantan jam 3:12 AM,
  baterai 1%) kebaca pada pandangan pertama.
