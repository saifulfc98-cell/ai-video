# Snek Rak Kedai – "Jangan singgah rak ni kalau tengah DIET!" (HyperFrames)

9:16 · 1080×1920 · 30 fps · **31.7 s** · status: **FINAL**

Final: [`output/snek-rak-kedai-final-web.mp4`](output/snek-rak-kedai-final-web.mp4) (1080×1920, x264 CRF 20). Master bitrate penuh (~25 Mbps, 102 MB) tidak di-commit; render semula dengan arahan di bawah.
Preview draf: [`preview/PREVIEW-draf-v1.mp4`](preview/PREVIEW-draf-v1.mp4)
Caption & hashtag: [`caption-tiktok.md`](caption-tiktok.md)

## 1. Transcript audio asal (klip 1000034888, satu-satunya klip bersuara)

Suara perlahan dari belakang kamera (≈ −30 dBFS), banyak senyap/bunyi kedai.

| Masa (s) | Ucapan | Keputusan |
|---|---|---|
| 1.38 – 3.62 | "Sedap gini. Tengok yang kecil" | **SIMPAN** (cookie kecil) |
| 3.62 – 5.66 | "Yang ……(jeda 0.9 s)…… besar lah" | **SIMPAN, jeda dibuang** → "Yang besar lah!" atas kotak XXL |
| 5.7 – 8.0 | (senyap, tangan capai rak) | BUANG – awkward pause |
| 8.06 / 9.22 – 11.78 | "Sedap" … "Ini sedap" | Ulang "sedap" → simpan satu sahaja ("Sedap!") |
| 13.10 – 14.42 | "Okey, letak" | BUANG – letak balik barang |
| 14.45 – 18.11 | "Tengok yang balang. Ini apa lagi?" | BUANG – tangan capai, kamera goyang |
| 18.49 – 19.15 | "Ini apa nama?" | **SIMPAN** |
| 19.2 – 21.9 | (senyap) | BUANG – awkward pause |
| 21.94 – 23.92 | "Simpul. Pusing-pusing" | **SIMPAN "Simpul!"** |
| 24 – 40 | gumam / senyap, kepala orang masuk frame | BUANG |

## 2. Hook

Frame 0 = botol popcorn gergasi (visual paling "thumb-stopping") + teks
**"Jangan singgah rak ni… KALAU TENGAH DIET!"** + chip "10 snek bahaya ni ↓" — format listicle
supaya penonton tunggu sampai #10. End card "MANA SATU KORANG NAK TRY? Komen nombor dia ↓"
untuk komen.

## 3. Susunan (EDL – sumber sebenar dalam `build.py`)

| Film | Shot | Label |
|---|---|---|
| 0.0–2.4 | Popcorn caramel botol gergasi | HOOK |
| 2.4–4.2 | Popcorn coklat | 01 Big Bottle Popcorn |
| 4.2–11.0 | Cookie kecil → XXL (punch-in pada "BESAR") → close-up | 02 Dubai Chewy Cookie |
| 11.0–13.5 | Balang popiah (punch-in pada "SIMPUL") | 03 Popiah Simpul |
| 13.5–15.5 | Banana chips salted egg | 04 |
| 15.5–17.1 | Banana chips salted caramel | 05 |
| 17.1–18.9 | Seaweed chips | 06 |
| 18.9–20.7 | Tempe chips | 07 |
| 20.7–22.5 | Kerepek pisang tanduk | 08 |
| 22.5–24.3 | Rempeyek | 09 |
| 24.3–26.1 | Popia Nestum Horlicks | 10 |
| 26.1–28.1 | Sambal Padang | BONUS |
| 28.1–31.7 | Popcorn coklat + end card | CTA |

Dibuang sebagai ulangan: klip `cookie-rak` (sama dengan klip 1 + kepala orang tutup frame),
belakang label popcorn, tart dalam klip 1 (label tak jelas), Sambal Penyet (dah ada sambal).

## 4. Bunyi

- Suara asli: dipotong per frasa, highpass + denoise + compress + loudnorm (`assets/voice/`).
- Muzik: dijana lokal dengan MusicGen (upbeat funky pop ~120 bpm), bahagian akhir yang rosak
  disambung semula, di-duck di bawah suara (4–13 s), fade akhir.
- SFX (bundled HyperFrames): impact pada hook / "BESAR" / end card, whoosh selang-seli pada
  potongan, pop pada setiap lencana nombor, riser ke end card, sparkle pada CTA.
- Diukur (bukan didengar): −15.7 LUFS, true peak −1.0 dB.

## Ubah & render

```bash
python3 build.py                     # jana semula index.html + compositions/ dari EDL
npx hyperframes check                # lint + layout + audio
npx hyperframes preview --background # Studio
npx hyperframes render -q delivery -o output/snek-rak-kedai.mp4   # FINAL (tunggu kelulusan)
```

Footage (`assets/footage/`, 275 MB) tidak di-commit: jana semula dari 13 klip asal dengan
`scale=1080:1920` (lihat nama fail dalam `build.py`).
