# POV: Bila lama takde orang rakam2

TikTok edit (9:16, 21.5 s) dibuat dengan **HyperFrames**, ikut gaya video rujukan (teks "POV" pink + ayat putih ber-outline, warna terang, potongan laju ikut beat).

## Transkrip klip mentah (Whisper)

Klip hampir tiada dialog. Yang ada cuma suara krew di belakang kamera:

| Klip | Masa | Bunyi | Tindakan |
|---|---|---|---|
| 884ea205 | 0.0–1.0 s | "1, 2, 3" (kira mula) | dibuang |
| 884ea205 | 4.9–5.6 s | "...boleh?" (krew tanya) | dibuang |
| lain-lain | — | ambien kedai sahaja | bunyi asal semua klip dibuang |

## Senarai potongan (EDL)

Potongan diletak pada beat lagu rujukan (≈138 BPM).

| # | Masa filem | Klip @ mula | Babak | Sticker |
|---|---|---|---|---|
| 1 | 0.00–1.30 | 748a @1.8 | **HOOK**: dua staf senyum terus ke kamera, "POV" muncul besar | — |
| 2 | 1.30–3.47 | 884e @3.0 | susun rak | buat-buat sibuk 😌 |
| 3 | 3.47–4.78 | 884e @6.5 | perasan kamera, pusing & pose | EH... ADA ORANG RAKAM 👀 |
| 4 | 4.78–6.51 | 6446 @3.2 | ambil gambar rak (flash kamera) | aesthetic sikit 📸 |
| 5 | 6.51–9.12 | 6446 @9.6 | thumbs up dua tangan | POSE WAJIB 👍👍 |
| 6 | 9.12–10.42 | 673c @0.3 | close-up Hot Wheels (whip-in) | product placement 🏎️ |
| 7 | 10.42–11.29 | 673c @4.0 | muncul belakang kotak | CILUKBA! 😜 |
| 8 | 11.29–13.90 | 673c @7.5 | tayang coklat macam iklan | iklan percuma 🍫 |
| 9 | 13.90–14.77 | 59c8 @1.0 | naik dari belakang rak | — |
| 10 | 14.77–16.94 | 59c8 @4.0 | peace sign | peace no war ✌️ |
| 11 | 16.94–18.67 | c20c @0.8 | mengintai belakang roti | malu-malu kucing 🙈 |
| 12 | 18.67–19.98 | 748a @0.2 | senyum lebar | senyum 😁 |
| 13 | 19.98–21.50 | 748a @3.38 | menyorok, REC → ■ STOP (tepat pada hentakan lagu) | DAH, DAH... CUKUP 🤣 |

Dibuang sebab berulang / janggal: poster promosi di awal klip 884e, susun rak berulang (6446 5–9.5 s), bahagian intai yang sama (59c8 2–4 s), syot pan rak kosong di hujung klip 6446/673c.

## Motion graphics

- Bingkai kamera rakaman: penjuru, "● REC" berkelip, timecode berjalan, bertukar "■ STOP" di hujung dengan gegaran.
- Caption POV: masuk besar dalam hook, kemudian duduk di bawah (gaya rujukan).
- Zoom punch dan flash putih pada beat utama, sticker pop-in yang bergoyang.

## Audio

Muzik dan SFX diambil daripada video rujukan (`assets/ref-audio.wav`, dari 20.15 s). Bunyi asal klip mentah dibuang.

## Fail

- `hyperframes/index.html`: komposisi (edit di sini)
- `preview-draf.mp4`: preview draf 720p (bukan final)
- Klip yang sudah di-grade (`hyperframes/assets/clips/`), audio rujukan (`assets/ref-audio.wav`) dan fon emoji (`assets/fonts/`) tidak disimpan dalam git (saiz besar / audio milik orang lain).

Render final (selepas preview diluluskan):

```bash
cd pov-lama-tak-rakam/hyperframes && npx hyperframes render -q delivery -o renders/final.mp4
```

## Versi B (`hyperframes/versi-b.html`, 17.3 s)

Lebih bersih dan lebih dekat dengan video rujukan: hanya footage dan caption POV (tiada bingkai REC atau sticker). Caption huruf kecil, dua baris: "pov / bila rasa macam dah lama / takde orang rakam rakam" (saiz 100/60 px). Dari syot dua staf hingga hujung, caption naik ke atas kepala supaya tak tutup muka.

Lagu: bahagian chorus, mula pada lirik "Ternyata kejujuran salah dikasihkan" (audio rujukan dari 23.65 s) hingga hentakan akhir. Setiap potongan jatuh pada beat (0.434 s), dengan zoom kecil. Penutup: freeze-frame dua staf, dengan flash, gegaran dan warna pudar tepat pada hentakan (16.55 s).

Urutan: peace ke kamera (hook) → susun rak → pusing & pose → thumbs up → Hot Wheels → cilukba belakang kotak → tayang coklat → naik dari belakang rak → intai belakang roti → dua staf sengih → menyorok → freeze.

- `pov-rakam-rakam-final.mp4`: **video final** (1080×1920, 30 fps)
- `pov-rakam-rakam-final-tanpa-muzik.mp4`: video final yang sama, tanpa muzik (senyap; tambah lagu dalam TikTok)
- `preview-draf-b.mp4`: preview draf versi B
- Render final: `npx hyperframes render -c versi-b.html -q delivery -o renders/final-b.mp4`
