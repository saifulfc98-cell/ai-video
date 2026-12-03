#!/bin/bash
# Versi BERSIH: tanpa salji, tanpa muzik, tanpa teks/sari kata, tanpa kad penutup.
# Teks asal berada di bawah y=1500, jadi bingkai di-crop 0..1480 lalu dibesarkan ke 1080x1920.
# Guna: tools/edit_shell_christmas_bersih.sh <video_asal.mp4> <output.mp4> <folder_kerja>
set -e
SRC="$1"; OUT="$2"; W="$3"; T="$(dirname "$0")"
mkdir -p "$W"
python3 "$T/desnow_video.py" "$SRC" "$W/clean2.mp4" 29.6 agresif
C="crop=832:1480:124:0,scale=1080:1920:flags=lanczos"
G="eq=contrast=1.10:saturation=1.30:gamma=0.98,unsharp=5:5:1.0:5:5:0.0,colorbalance=rm=0.03:bh=0.02"
ffmpeg -v error -y -i "$W/clean2.mp4" -f lavfi -i anullsrc=r=48000:cl=stereo -filter_complex "
[0:v]trim=3.05:12.4,setpts=(PTS-STARTPTS)/1.8,$C[b];
[0:v]trim=12.45:18.2,setpts=(PTS-STARTPTS)/1.7,crop=780:1387:150:20,scale=1080:1920:flags=lanczos[c];
[0:v]trim=18.5:24.3,setpts=(PTS-STARTPTS)/1.1,$C[d];
[0:v]trim=24.3:26.45,setpts=PTS-STARTPTS,crop=780:1387:150:93,scale=1080:1920:flags=lanczos[d2];
[0:v]trim=26.65:29.3,setpts=PTS-STARTPTS,$C[e];
[b][c][d][d2][e]concat=n=5,$G,fps=30,format=yuv420p,setsar=1[v]" \
  -map "[v]" -map 1:a -shortest -c:v libx264 -crf 20 -preset medium -c:a aac -b:a 64k -movflags +faststart "$OUT"
