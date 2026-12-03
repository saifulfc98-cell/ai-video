#!/bin/bash
# Edit semula video Shell Café Christmas: buang salji + muzik, potongan laju, gred warna.
# Guna: tools/edit_shell_christmas.sh <video_asal.mp4> <output.mp4> <folder_kerja>
set -e
SRC="$1"; OUT="$2"; W="$3"; T="$(dirname "$0")"
mkdir -p "$W"
python3 "$T/desnow_video.py" "$SRC" "$W/clean.mp4" 29.6
ffmpeg -v error -y -ss 31 -i "$SRC" -frames:v 1 "$W/end.png"
python3 "$T/endcard_clean.py" "$W/end.png" "$W/end_clean.png"
G="eq=contrast=1.10:saturation=1.30:gamma=0.98,unsharp=5:5:0.8:5:5:0.0,colorbalance=rm=0.03:bh=0.02"
ffmpeg -v error -y -i "$W/clean.mp4" -filter_complex "
[0:v]trim=0:3.0,setpts=(PTS-STARTPTS)/1.25[a];
[0:v]trim=3.05:12.4,setpts=(PTS-STARTPTS)/1.8[b];
[0:v]trim=12.45:18.2,setpts=(PTS-STARTPTS)/1.7,crop=iw/1.07:ih/1.07,scale=1080:1920[c];
[0:v]trim=18.5:24.3,setpts=(PTS-STARTPTS)/1.1[d];
[0:v]trim=24.3:26.45,setpts=PTS-STARTPTS,crop=iw/1.08:ih/1.08:(iw-iw/1.08)/2:ih-ih/1.08,scale=1080:1920[d2];
[0:v]trim=26.65:29.3,setpts=PTS-STARTPTS,crop=iw/1.06:ih/1.06,scale=1080:1920[e];
[a][b][c][d][d2][e]concat=n=6,$G,fps=30,format=yuv420p,setsar=1[v]" \
  -map "[v]" -c:v libx264 -crf 21 -r 30 -video_track_timescale 15360 "$W/main.mp4"
ffmpeg -v error -y -loop 1 -framerate 30 -t 2.5 -i "$W/end_clean.png" -vf "format=yuv420p,setsar=1" \
  -c:v libx264 -crf 21 -r 30 -video_track_timescale 15360 "$W/end.mp4"
printf "file '%s'\nfile '%s'\n" "$W/main.mp4" "$W/end.mp4" > "$W/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -f lavfi -i anullsrc=r=48000:cl=stereo \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 64k -shortest -movflags +faststart "$OUT"
