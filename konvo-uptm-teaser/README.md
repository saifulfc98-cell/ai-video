# Teaser dramatik: Majlis Konvokesyen Ke-04 UPTM (60 s, 9:16)

Bahan: 20 klip telefon (persiapan jubah, majlis di dewan, ucapan, temubual graduan PhD).
Gaya ikut video rujukan (template "Dramatic"), warna asal kamera (grade gelap teal/oren masih ada: `LOOK=dramatik`),
tajuk typewriter, braam pada potongan besar dan fade ke hitam. **Tiada** kad "PRESENTS / COMING SOON".

* Preview: `output/teaser-preview.mp4` (540x960, tanda air PREVIEW)
* Render final (selepas lulus): `python3 tools/make_teaser.py final` → `output/teaser-final-1080x1920.mp4`

## Struktur

| Masa | Babak | Audio (dialog asal) | Visual |
|---|---|---|---|
| 0:00–0:03 | **HOOK** | "Tidak pernah saya bayangkan sama sekali." | Graduan, temubual |
| 0:03–0:07 | Tajuk | Muzik + braam, typewriter *SEBUAH PERJALANAN ILMU* | Dewan dari atas (slow-mo), persiapan jubah |
| 0:07–0:15 | Kenapa PhD | "Melanjutkan pelajaran ke peringkat PhD… untuk kembali memberi perubahan kepada masyarakat." | Temubual + perarakan graduan |
| 0:15–0:27 | Cabaran | "Pemilihan ke UPTM… tentang faktor kewangan." / "Saya tidak mempunyai kewangan yang baik." | Close-up (zoom berselang), bunyi degupan jantung |
| 0:27–0:28 | Senyap | Riser, skrin hitam | — |
| 0:28–0:32 | **KLIMAKS** | "Beliau telah berjaya menamatkan pengajian Doktor Falsafah." | Pentas, graduan di skrin besar |
| 0:32–0:56 | **Nasihat** (ucapan) | "Namun ingatlah para graduan sekalian, setinggi mana pun kita terbang di langit yang biru, jangan sekali-kali kita lupa rumput menghijau tempat kita mula berpijak." + "Kekal rasa rendah diri, bahawa kita ini semua adalah generasi yang sedang didambakan oleh masyarakat." | Penceramah, dewan, graduan, sidang media, sesi bergambar |
| 0:56–1:00 | Penutup | Braam + tepukan | Graduan (slow-mo), *MAJLIS KONVOKESYEN KE-04 · UPTM*, fade hitam |

## Apa yang dibuang
* Pause panjang dalam temubual dan ucapan (dikesan dengan VAD, dipendekkan ke ~0.15 s).
* Ayat tersangkut: "yang saya cuba **garang dan** gabungkan", "yang kini makin membiru" (ulang "biru").
* Bahagian berulang/panjang: senarai VIP & protokol, senarai ijazah, persembahan, lagu, pengumuman nama.
* Babak "pengalaman industri → akademik" dibuang untuk beri ruang kepada ucapan nasihat.

Muzik disintesis sendiri (drone, braam, tik jam, degupan jantung, riser, pad + piano Am–F–C–G), jadi bebas hak cipta.
Fail: `tools/teaser_dialog.py` (julat dialog) dan `tools/make_teaser.py` (shot, muzik, kapsyen, mix).

## Versi 2: montaj muzik (gaya rujukan ke-2, tanpa teks/kapsyen)

* `output/montage-60s-preview.mp4`: 60 s. Lagu dipanjangkan ikut tempo (ulang 24 beat 0:30–0:43 dan buang 2 beat intro senyap; titik sambung dipilih ikut keserupaan bunyi).
* `output/montage-48s-preview.mp4`: ikut panjang asal lagu (48 s).
* **FINAL:** `output/montage-48s-final-1080x1920.mp4` (48.4 s, 1080x1920, 30 fps, -16.7 LUFS).
* **FINAL tanpa lagu:** `output/montage-48s-final-1080x1920-tanpa-lagu.mp4`: potongan sama, cuma bunyi asal anugerah (0:23.9–0:33.5); senyap di tempat lain, untuk tambah lagu dalam TikTok/IG.
* Struktur: cut berkelip → persiapan & jurukamera (hitam-putih) → dewan & persembahan (warna, cut setiap 2 beat) → graduan di skrin besar tepat pada drop → ucapan, pentas, PhD → temubual, sidang media, bergambar → close-up senyum (slow-mo) → cut berkelip → hitam.
* **Detik anugerah Ts. Sazwan (bunyi asal):** muzik diperlahankan jadi latar sayup, suara dewan jelas: "Penerima kedua ialah Ts. Sazwan bin Othman…" (pentas) → "Beliau telah berjaya menamatkan pengajian Doktor Falsafah" (skrin besar, skrol diserahkan) → sorakan → muzik naik semula tepat pada beat. 60s: 0:28.7–0:38.2, 48s: 0:23.9–0:33.5.
* Lagu diambil daripada video rujukan yang diberi.
* Render final: `python3 tools/make_montage.py final 60` (atau `48`).
