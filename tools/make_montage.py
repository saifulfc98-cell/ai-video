"""Cut phone clips into a 9:16 montage in the style of the reference TikTok:
hard cuts of ~3 s, a plain white title at the top for the first shot, a music bed
with the original sound kept low underneath.

Usage: python3 tools/make_montage.py <clips_dir> <out.mp4> ["Title"]

Shots are listed in SHOTS: (file prefix, start s, duration s). Cut lengths are
multiples of 0.5 s so every cut lands on a beat of the 120 bpm music bed.
"""
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from make_audio import music, write_wav  # noqa: E402

W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
SHOTS = [
    ("0997a972", 0.0, 3.0),   # abang Shell berjalan ke kamera
    ("00bc0db7", 0.5, 3.0),   # pegang bekas makanan
    ("e795cdf4", 0.5, 3.0),   # senyum dengan makanan
    ("cfe91fed", 1.5, 3.0),   # meja penuh bekas makanan
    ("bff893d8", 1.0, 3.0),   # thumbs up di meja
    ("6c8edb68", 1.0, 3.0),   # orang ramai beratur
    ("efc07063", 0.5, 3.0),   # penunggang motosikal di ATM
    ("ca41277d", 1.0, 3.0),   # serah kepada penunggang
    ("05372f0e", 0.5, 2.5),   # logo Shell di belakang baju
    ("0692d069", 0.3, 3.0),   # di pam minyak
    ("add04ca9", 0.5, 3.0),   # pelanggan terima makanan
    ("e3b2f9c7", 0.3, 2.5),   # close-up bekas makanan
    ("e795cdf4", 7.0, 2.5),   # bergaya dengan makanan
    ("7ba6dacb", 2.0, 3.0),   # krew di meja
    ("707ed2c9", 0.0, 3.0),   # penutup
]
TITLE_SECS = 3.0


def find(clips, prefix):
    hits = glob.glob(os.path.join(clips, prefix + "*.mp4"))
    if not hits:
        sys.exit(f"clip {prefix}* not found in {clips}")
    return hits[0]


def title_png(path, text):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    size = 66
    while size > 30:
        f = ImageFont.truetype(FONT, size)
        if d.textlength(text, font=f) <= W - 160:
            break
        size -= 2
    x = (W - d.textlength(text, font=f)) / 2
    d.text((x, 300), text, font=f, fill="white", stroke_width=3, stroke_fill=(0, 0, 0, 200))
    img.save(path)


def main():
    clips, out = sys.argv[1], sys.argv[2]
    title = sys.argv[3] if len(sys.argv) > 3 else "Staff Shell Belanja Makan"
    tmp = tempfile.mkdtemp()
    total = sum(s[2] for s in SHOTS)

    args, chains = [], []
    for i, (prefix, start, dur) in enumerate(SHOTS):
        args += ["-ss", str(start), "-t", str(dur), "-i", find(clips, prefix)]
        chains.append(
            f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"fps={FPS},setsar=1,eq=saturation=1.12:contrast=1.04,"
            f"trim=duration={dur},setpts=PTS-STARTPTS[v{i}];"
            f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,"
            f"atrim=duration={dur},apad=whole_dur={dur},asetpts=PTS-STARTPTS[a{i}]")
    n = len(SHOTS)
    png = os.path.join(tmp, "title.png")
    title_png(png, title)
    wav = os.path.join(tmp, "music.wav")
    write_wav(wav, music(total))
    args += ["-loop", "1", "-t", str(TITLE_SECS), "-i", png, "-i", wav]
    graph = ";".join(chains) + ";" + "".join(f"[v{i}][a{i}]" for i in range(n))
    graph += (f"concat=n={n}:v=1:a=1[vc][ac];"
              f"[{n}:v]format=rgba,fade=t=out:st={TITLE_SECS - 0.3}:d=0.3:alpha=1[t];"
              f"[vc][t]overlay=0:0:eof_action=pass,format=yuv420p[v];"
              f"[ac]volume=0.35[orig];[{n + 1}:a]aformat=channel_layouts=stereo,volume=0.8[m];"
              f"[m][orig]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", graph,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                    "-t", str(total), "-movflags", "+faststart", out], check=True)
    print(out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
