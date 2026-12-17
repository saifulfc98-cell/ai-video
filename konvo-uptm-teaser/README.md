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
