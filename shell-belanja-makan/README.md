# Staff Shell Belanja Makan – Montaj TikTok (43.5 s)

Gaya ikut video rujukan ("Abam Lori Bekas Model"): 9:16, potongan keras ±3 s, tajuk putih di atas untuk 3 s pertama, muzik latar dengan bunyi asal direndahkan.

| Fail | Guna |
|---|---|
| [`output/shell-belanja-makan.mp4`](output/shell-belanja-makan.mp4) | Video siap, 1080×1920, 30 fps, ada audio |

Muzik ialah trek sintetik (bebas hak cipta). Untuk ikut rujukan sepenuhnya, tukar ke lagu trending di TikTok/CapCut semasa muat naik.

Jana semula (klip asal telefon tidak disimpan dalam repo; letak dalam satu folder):

```
pip install espeakng-loader numpy pillow
python3 tools/make_montage.py <folder-klip> shell-belanja-makan/output/shell-belanja-makan.mp4 "Staff Shell Belanja Makan"
```

Susunan shot, masa mula dan durasi: senarai `SHOTS` dalam `tools/make_montage.py`.

## Versi HyperFrames (25 s) — PREVIEW, belum final

Projek: [`hyperframes/`](hyperframes/) · Preview draf 540×960: [`output/preview-hyperframes.mp4`](output/preview-hyperframes.mp4)

**Transkrip:** hanya 3 klip ada percakapan sebenar ("Cepatlah… baik… sudah", "Jangan tunjuk rokok lah, kena marah nanti, 1, 2, 3", "3, 1, 2, 3"); selebihnya bunyi ambien stesen.

**Dibuang:** kiraan 1-2-3 dan sebutan rokok (`6c8e`), kiraan (`e3b2`), arahan luar kamera (`0997`), staff Tealive main telefon (`cfe9`), shot berulang (`00bc`, `ca41`), hujung goyang ke lantai (`0692`).

| Masa | Shot | Grafik | SFX |
|---|---|---|---|
| 0–2 | Staff senyum bawa nasi (hook) | "Isi minyak kat Shell, balik bawa **NASI? 🍱**" | pop |
| 2–4.5 | Jalan gaya model | chip "Staff Shell 😎 / mode: model runway", punch-in | whoosh, klik |
| 4.5–6.5 | Belakang, logo Shell | "Misi hari ni 🎯" | pop |
| 6.5–9 | Di pam, beri rider | "Hantar terus ke pam ⛽", whip-zoom | whoosh, klik |
| 9–10.5 | Pelanggan pegang nasi | "Sampai tangan 🙌" | pop, riser |
| 10.5–12.5 | Meja penuh, thumbs up | flash + "SATU MEJA PENUH 🍱", punch-in | impak bass |
| 12.5–17.5 | Rider & pelanggan ambil | "Rider pun dapat 🛵", "Semua orang dapat 😄" | klik, pop |
| 17.5–19.5 | Serah di tiang | whip-zoom | whoosh |
| 19.5–22 | Staff bersandar di meja | "Staff happy, customer pun happy ❤️" | klik |
| 22–25 | Penutup | "Kongsi rezeki, kongsi senyuman ❤️" | sparkle |

Muzik `assets/music-placeholder.wav` ialah trek sementara; ganti dengan lagu trending.
