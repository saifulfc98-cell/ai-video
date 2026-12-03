# Shell Café – Menu Baru Edisi Christmas (Edit v2)

[`output/shell-cafe-christmas-v2.mp4`](output/shell-cafe-christmas-v2.mp4): 23.5 s, 1080×1920, 30 fps.

Perubahan daripada video asal (32.6 s):
- **Efek salji dibuang** (setiap frame), dan kilauan emas pada kad penutup juga dibuang. Teks dan sari kata dikekalkan.
- **Tiada muzik**: trek audio senyap.
- Potongan lebih laju: babak persediaan 1.8×, kocak 1.7×, tuang 1.1×.
- Zoom potong (punch-in) pada babak kocak, cawan dan "Jom cuba". Tiada transisi.
- Gred warna: kontras, saturasi dan ketajaman ditingkatkan.

Jana semula:
```
tools/edit_shell_christmas.sh <video_asal.mp4> shell-cafe-christmas/output/shell-cafe-christmas-v2.mp4 /tmp/kerja
```
Perlu `pip install opencv-python-headless`.

## Versi BERSIH (tanpa salji, teks & muzik)

[`output/shell-cafe-christmas-bersih.mp4`](output/shell-cafe-christmas-bersih.mp4): 18.6 s, 1080×1920, senyap.

- Semua teks dibuang: sari kata, "MENU BARU!", "Jom cuba sekarang!" dan kad Merry Christmas.
  Teks asal berada di bawah y≈1500, jadi bingkai di-crop (0–1480) lalu dibesarkan semula ke 1080×1920.
- Babak intro "MENU BARU!" dan kad penutup dibuang, sebab teksnya menutup sebahagian besar bingkai.
- Salji dibuang dengan mod agresif (`tools/desnow2.py`), termasuk titik besar dan malap. Huruf putih pada logo Shell Café dilindungi.

```
tools/edit_shell_christmas_bersih.sh <video_asal.mp4> shell-cafe-christmas/output/shell-cafe-christmas-bersih.mp4 /tmp/kerja
```
