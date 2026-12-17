"""Music-only montage of the UPTM convocation clips, cut on the beat of the reference song.
Style follows the user's reference (ref-2): black & white behind-the-scenes intro, colour from
the build-up, 2-beat cuts, slow push-ins, flicker cuts at the start and end, no text. At Sazwan's
award the music drops to a muffled bed so the hall's own sound (announcer, applause) is clear.

  python3 tools/make_montage.py preview 60   # 60 s (song extended on the beat)
  python3 tools/make_montage.py preview 48   # song's own length
  python3 tools/make_montage.py final 60     # 1080x1920
  NO_SONG=1 python3 tools/make_montage.py final 48   # same cut, only the award's own sound

The song is taken from the reference video (env MONTAGE_SONG, a video or audio file).
"""
import glob, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, "konvo-uptm-teaser")
SRC = os.environ.get("TEASER_SRC", "/root/.claude/uploads/cded5224-314c-56ed-8f0b-ffec0022deb9")
SONG = os.environ.get("MONTAGE_SONG", f"{SRC}/ef99612e-1000035446.mp4")
WORK = os.environ.get("TEASER_WORK", "/tmp/claude-0/s/792683085558/scratchpad/montage")
SR = 48000
FPS = 30
NO_SONG = os.environ.get("NO_SONG") == "1"   # cut to the song's beats, but export without it


def clip(n):
    return glob.glob(f"{SRC}/*{n}.mp4")[0]


def run(cmd):
    subprocess.run(cmd, check=True)


# ------------------------------------------------------------------ song
def load_song():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SONG, "-vn", "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def splice(parts, xf=0.025):
    """Join [(a, b)] ranges of the song (seconds) with short equal-power crossfades."""
    y = load_song()
    n = int(xf * SR)
    out = y[int(parts[0][0] * SR):int(parts[0][1] * SR)].copy()
    for a, b in parts[1:]:
        seg = y[int(a * SR) - n:int(b * SR)].copy() if int(a * SR) >= n else y[int(a * SR):int(b * SR)].copy()
        w = np.sin(np.linspace(0, np.pi / 2, n))[:, None]
        out[-n:] = out[-n:] * w[::-1] + seg[:n] * w
        out = np.concatenate([out, seg[n:]])
    return out


# The loop points were picked by beat-synchronous chroma/MFCC similarity (0.95 / 0.96).
VERSIONS = {
    # 60 s: drop 2 quiet intro beats (4.85-5.97), repeat 24 beats (30.35-43.07)
    60: dict(parts=[(0, 4.85), (5.97, 43.07), (30.35, 48.41)],
             col=7.28, drop=14.90, flick=58.40, end=60.0),
    48: dict(parts=[(0, 48.41)], col=8.40, drop=16.02, flick=46.80, end=48.40),
}


def beats(y):
    import librosa
    m = librosa.resample(y.mean(axis=1), orig_sr=SR, target_sr=22050)
    _, b = librosa.beat.beat_track(y=m, sr=22050)
    return librosa.frames_to_time(b, sr=22050)


# ------------------------------------------------------------------ shots
# (clip, src_s, speed, push-in)  -- picked from the contact sheets, story order
FLICK_IN = [("1000035369", 2.0), ("1000035367", 6.0), ("1000035233", 10.0), ("1000035287", 40.0),
            ("1000035294", 40.0), ("1000035341", 20.0)]
BW = [("1000035233", 1.0, 0.6), ("1000035234", 4.0, 0.8), ("1000035233", 13.0, 0.8),
      ("1000035369", 0.5, 0.8), ("1000035367", 5.0, 0.7), ("1000035370", 1.0, 0.8)]
BUILD = [("1000035250", 0.5, 1.0), ("1000035250", 15.0, 1.0), ("1000035250", 95.0, 1.0),
         ("1000035265", 12.0, 1.0), ("1000035265", 30.0, 1.0), ("1000035287", 1.0, 1.0), ("1000035287", 44.0, 1.0)]
HERO = ("1000035294", 38.0, 0.7)        # graduate on the big screen, lands on the drop
# steady section, story order; o=True may be dropped when the song is short
STEADY = [
    ("1000035267", 16.0, 1.0, False), ("1000035268", 15.0, 1.0, True), ("1000035269", 2.0, 1.0, False),
    ("1000035269", 24.0, 1.0, True), ("1000035287", 52.0, 0.8, False), ("1000035290", 15.0, 1.0, False),
    ("1000035290", 50.0, 1.0, True), ("1000035290", 2.0, 1.0, False), ("1000035293", 30.0, 1.0, False),
    ("1000035293", 60.0, 1.0, True), ("1000035294", 3.0, 1.0, False), ("1000035294", 15.0, 0.8, True),
    ("1000035294", 36.0, 1.0, False), ("1000035294", 54.0, 1.0, False), ("1000035294", 63.0, 1.0, True),
    ("1000035267", 70.0, 1.0, False), ("1000035267", 64.0, 1.0, True), ("1000035267", 88.0, 1.0, True),
    ("1000035287", 24.0, 1.0, False),
    ("1000035339", 5.0, 1.0, False), ("1000035340", 10.0, 1.0, False), ("1000035341", 10.0, 0.8, False),
    ("1000035341", 36.0, 1.0, True), ("1000035342", 3.0, 1.0, True), ("1000035367", 2.0, 1.0, False),
    ("1000035368", 2.0, 1.0, False), ("1000035369", 0.0, 1.0, True), ("1000035370", 3.0, 1.0, False),
    ("1000035371", 1.0, 1.0, False), ("1000035371", 8.0, 1.0, True), ("1000035367", 6.0, 0.8, False),
    ("1000035371", 12.0, 1.0, False),
]
OUTRO = ("1000035341", 40.0, 0.6)        # close-up smile, slow
FLICK_OUT = [("1000035371", 12.5), ("1000035294", 41.0), ("1000035290", 50.5), ("1000035367", 2.5),
             ("1000035287", 44.5), ("1000035341", 40.5), ("1000035233", 1.5), ("1000035369", 1.0)]


# Clear raw sound at Sazwan's award: music drops to a muffled bed, the hall audio comes through.
RAW_AT = {60: 28.70, 48: 24.0}       # snapped to a beat
RAW_V = [  # (offset, clip, src)  video, natural sound kept under it
    (0.00, "1000035294", 13.05),     # stage, graduates lined up
    (4.55, "1000035294", 61.80),     # big screen: scroll handed to Sazwan
]
RAW_A = [  # (offset, clip, src_in, src_out, gain)
    (0.00, "1000035294", 13.05, 17.45, 1.0),   # "Penerima kedua ialah Ts. Sazwan bin Othman"
    (4.55, "1000035294", 61.80, 67.30, 0.45),  # hall air / applause under the award
    (4.75, "1000035294", 28.35, 31.50, 1.0),   # "Beliau telah berjaya menamatkan pengajian Doktor Falsafah"
]
RAW_LEN = 9.3


def raw_window(v, bt):
    rs = snap(RAW_AT[v], bt)
    return rs, snap(rs + RAW_LEN, bt)


def insert_raw(shots, rs, re):
    out = []
    for s in shots:
        if s["t1"] <= rs or s["t0"] >= re:
            out.append(s)
            continue
        if s["t0"] < rs:
            out.append(dict(s, t1=rs))
        if s["t1"] > re:
            out.append(dict(s, t0=re, src=s.get("src", 0) + (re - s["t0"]) * s.get("speed", 1.0)))
    raw = []
    for k, (o, c, src) in enumerate(RAW_V):
        t1 = rs + RAW_V[k + 1][0] if k + 1 < len(RAW_V) else re
        raw.append(dict(t0=rs + o, t1=t1, clip=c, src=src, speed=1.0, bw=False, push=True))
    return sorted(out + raw, key=lambda s: s["t0"])


def load_mono(n, a, b):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", clip(n),
                        "-ac", "1", "-ar", str(SR), "-af", "highpass=f=90", "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).astype(np.float64)
    k = int(0.03 * SR)
    x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    return x


def mix_raw(song, rs, re):
    N = len(song)
    t = np.arange(N) / SR
    # muffled copy of the song
    X = np.fft.rfft(song, axis=0)
    f = np.fft.rfftfreq(N, 1 / SR)[:, None]
    lp = np.fft.irfft(X / np.sqrt(1 + (f / 600) ** 4), N, axis=0)
    inside = np.interp(t, [0, rs - 0.25, rs, re - 0.3, re, t[-1] + 1], [0, 0, 1, 1, 0, 0])[:, None]
    music = song * (1 - inside) + lp * 0.30 * inside
    rms_song = np.sqrt(np.mean(song[int(rs * SR) - SR * 4:int(rs * SR)] ** 2))
    voice = np.zeros(N)
    ref = None
    for o, c, a, b, g in RAW_A:
        x = load_mono(c, a, b)
        r = np.sqrt(np.mean(x ** 2)) + 1e-9
        ref = ref or r
        x = x * (rms_song * 1.1 / ref) * g
        i = int((rs + o) * SR)
        x = x[: N - i]
        voice[i:i + len(x)] += x
    if NO_SONG:                      # award sound only; add the song in TikTok/IG instead
        return np.repeat(voice[:, None], 2, axis=1)
    return music + voice[:, None]


def snap(t, bt):
    return float(bt[np.argmin(np.abs(bt - t))])


def plan(v, bt):
    V = VERSIONS[v]
    col, drop, flick, end = snap(V["col"], bt), snap(V["drop"], bt), snap(V["flick"], bt), V["end"]
    first = snap(1.07, bt)
    shots = []
    # intro flicker: 3-frame flashes, B&W
    t, i = 0.0, 0
    while t < first - 1e-6:
        c, s = FLICK_IN[i % len(FLICK_IN)]
        d = min(3 / FPS, first - t)
        shots.append(dict(t0=t, t1=t + d, clip=c, src=s, bw=True))
        t += d; i += 1
    # B&W: split evenly on beats
    def fill(t0, t1, items, bw, beat_pat):
        b = [x for x in bt if t0 - 1e-3 <= x <= t1 + 1e-3]
        idx = [0]
        k = 0
        while idx[-1] < len(b) - 1:
            idx.append(min(idx[-1] + beat_pat[k % len(beat_pat)], len(b) - 1)); k += 1
        cuts = [b[j] for j in idx]
        cuts[0], cuts[-1] = t0, t1
        out = []
        for n, (a, z) in enumerate(zip(cuts, cuts[1:])):
            it = items[n % len(items)]
            out.append(dict(t0=a, t1=z, clip=it[0], src=it[1], speed=it[2], bw=bw, push=True))
        return out
    shots += fill(first, col, BW, True, [2, 2, 3, 2, 2])
    shots += fill(col, drop, BUILD, False, [2])
    # steady: hero (4 beats) ... shots ... outro (6 beats)
    b = [x for x in bt if drop - 1e-3 <= x <= flick + 1e-3]
    nb = len(b) - 1 - 4 - 6
    pat = [2, 2, 2, 4, 2, 2, 1, 1]
    lens, k = [], 0
    while sum(lens) < nb:
        lens.append(pat[k % len(pat)]); k += 1
    lens[-1] -= sum(lens) - nb
    if lens[-1] <= 0: lens.pop()
    items = list(STEADY)
    while len(items) > len(lens):          # drop optional shots evenly
        opt = [j for j, x in enumerate(items) if x[3]]
        items.pop(opt[len(opt) // 2] if opt else len(items) // 2)
    while len(items) < len(lens):          # too few: merge the shortest slots
        j = int(np.argmin(lens[:-1])); lens[j] += lens.pop(j + 1)
    cuts = [0, 4]
    for L in lens: cuts.append(cuts[-1] + L)
    cuts.append(len(b) - 1)
    tt = [b[j] for j in cuts]
    tt[-1] = flick
    seq = [HERO] + [x[:3] for x in items] + [OUTRO]
    for (a, z), it in zip(zip(tt, tt[1:]), seq):
        shots.append(dict(t0=a, t1=z, clip=it[0], src=it[1], speed=it[2], bw=False, push=True))
    # outro flicker then black
    t, i = flick, 0
    stop = flick + 1.1
    while t < stop - 1e-6:
        c, s = FLICK_OUT[i % len(FLICK_OUT)]
        d = min((3 if i % 3 else 4) / FPS, stop - t)
        shots.append(dict(t0=t, t1=t + d, clip=c, src=s, bw=i % 2 == 1))
        t += d; i += 1
    shots.append(dict(t0=t, t1=end, black=True))
    return shots


# ------------------------------------------------------------------ render
def render(shots, W, H, tag):
    os.makedirs(WORK, exist_ok=True)
    parts = []
    # frame-exact durations so the cuts stay on the beat
    for i, s in enumerate(shots):
        f0, f1 = round(s["t0"] * FPS), round(s["t1"] * FPS)
        nfr = f1 - f0
        if nfr <= 0:
            continue
        dur = nfr / FPS
        out = f"{WORK}/{tag}_{i:03d}.mp4"
        parts.append(out)
        if s.get("black"):
            run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}",
                 "-frames:v", str(nfr), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                 "-pix_fmt", "yuv420p", out])
            continue
        sp = s.get("speed", 1.0)
        z0, z1 = (1.04, 1.12) if s.get("push") else (1.06, 1.06)
        vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
              f"scale=w='trunc({W}*({z0}+({z1}-{z0})*t/{dur:.3f})/2)*2':"
              f"h='trunc({H}*({z0}+({z1}-{z0})*t/{dur:.3f})/2)*2':eval=frame,"
              f"crop={W}:{H},setsar=1")
        if s.get("bw"):
            vf += ",hue=s=0,eq=contrast=1.25:brightness=-0.03"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['src']:.3f}", "-i", clip(s["clip"]),
             "-vf", vf, "-frames:v", str(nfr), "-an", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), out])
    lst = f"{WORK}/{tag}.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    body = f"{WORK}/{tag}_body.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body])
    return body


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    v = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    W, H = (540, 960) if mode == "preview" else (1080, 1920)
    V = VERSIONS[v]
    os.makedirs(WORK, exist_ok=True)
    song = splice(V["parts"])[: int(V["end"] * SR)]
    fo = int(0.3 * SR)
    song[-fo:] *= np.linspace(1, 0, fo)[:, None]
    bt = beats(song)
    shots = plan(v, bt)
    rs, re = raw_window(v, bt)
    shots = insert_raw(shots, rs, re)
    song = mix_raw(song, rs, re)
    tag = f"m{v}_{W}"
    body = render(shots, W, H, tag)
    wav = f"{WORK}/{tag}.wav"
    raw = f"{WORK}/{tag}.f32"
    song.astype(np.float32).tofile(raw)
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
         "-af", "alimiter=limit=0.89:level=false", "-c:a", "pcm_s16le", wav])
    out_dir = os.path.join(PROJ, "output")
    os.makedirs(out_dir, exist_ok=True)
    name = f"montage-{v}s-preview.mp4" if mode == "preview" else f"montage-{v}s-final-1080x1920.mp4"
    if NO_SONG:
        name = name.replace(".mp4", "-tanpa-lagu.mp4")
    out = os.path.join(out_dir, name)
    vf = []
    if mode == "preview":
        vf = ["-vf", "drawtext=text='PREVIEW':fontcolor=white@0.45:fontsize=18:x=w-tw-12:y=12"]
    run(["ffmpeg", "-v", "error", "-y", "-i", body, "-i", wav, *vf, "-c:v", "libx264", "-preset", "medium",
         "-crf", "26" if mode == "preview" else "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-t", f"{V['end']:.3f}", "-movflags", "+faststart", out])
    with open(os.path.join(WORK, f"{tag}_plan.txt"), "w") as f:
        for s in shots:
            f.write(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s.get('clip', 'BLACK')} @{s.get('src', 0):.1f}"
                    f"{'  BW' if s.get('bw') else ''}\n")
    print(out)


if __name__ == "__main__":
    main()
