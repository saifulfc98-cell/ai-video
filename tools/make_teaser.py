"""Dramatic 60 s teaser from the UPTM convocation clips (9:16).

  python3 tools/make_teaser.py preview   # 540x960, PREVIEW watermark
  python3 tools/make_teaser.py final     # 1080x1920

Footage dir: $TEASER_SRC (default: the session upload folder). Needs ffmpeg + numpy and the
fonts Cinzel / Montserrat SemiBold / Special Elite installed for libass.
"""
import glob, json, os, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from teaser_dialog import build

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, "konvo-uptm-teaser")
SRC = os.environ.get("TEASER_SRC", "/root/.claude/uploads/cded5224-314c-56ed-8f0b-ffec0022deb9")
WORK = os.environ.get("TEASER_WORK", "/tmp/claude-0/s/792683085558/scratchpad/build")
SR = 48000
TOTAL = 60.0
FPS = 30


def clip(n):
    return glob.glob(f"{SRC}/*{n}.mp4")[0]


D = build(os.path.join(PROJ, "vad.json"))

# ---------------------------------------------------------------- dialogue placement
# line -> timeline start (s). Pieces of a line play back to back.
PLACE = {"hook": 0.50, "phd": 7.40, "ubah": 9.30, "wang1": 16.40, "wang2": 23.60,
         "berjaya": 28.60, "langit": 32.80, "rendah": 45.50}


def piece_times(name):
    """[(tl_start, src_in, src_out)] for each piece of a line."""
    t, out = PLACE[name], []
    for a, b in D[name]["pieces"]:
        out.append((t, a, b))
        t += b - a
    return out


def sync(name, k, t0=None, t1=None, zoom=1.0, **kw):
    """Video shot in lip sync with piece k of a dialogue line."""
    ts, a, b = piece_times(name)[k]
    t0 = ts if t0 is None else t0
    t1 = ts + (b - a) if t1 is None else t1
    return dict(t0=t0, t1=t1, clip=D[name]["clip"], src=a + (t0 - ts), zoom=zoom, **kw)


def broll(t0, t1, n, src, zoom=1.0, speed=1.0, **kw):
    return dict(t0=t0, t1=t1, clip=n, src=src, zoom=zoom, speed=speed, **kw)


P = {k: piece_times(k) for k in PLACE}
end = lambda k: P[k][-1][0] + P[k][-1][2] - P[k][-1][1]

SHOTS = [
    dict(t0=0.0, t1=0.30, black=True),
    # HOOK
    sync("hook", 0, 0.30, 2.90, zoom=1.15, fin=0.3),
    dict(t0=2.90, t1=3.10, black=True),
    # TITLE over the hall, then robing
    broll(3.10, 6.40, "1000035287", 37.0, zoom=1.05, speed=0.7, fin=0.4),
    broll(6.40, 7.40, "1000035233", 2.5, zoom=1.2),
    # WHY PHD
    sync("phd", 0, 7.40, end("phd")),
    broll(end("phd"), P["ubah"][1][0], "1000035250", 40.0, zoom=1.1),
    broll(P["ubah"][1][0], P["ubah"][3][0], "1000035250", 70.0, zoom=1.1),
    sync("ubah", 3, P["ubah"][3][0], 15.20, zoom=1.15),
    # BREATH
    broll(15.20, 16.40, "1000035250", 112.0, zoom=1.1, speed=0.6),
    # STRUGGLE (close-ups, zoom alternates to hide the cuts)
    sync("wang1", 0, 16.40, P["wang1"][1][0], zoom=1.0),
    sync("wang1", 1, zoom=1.2),
    sync("wang1", 2, P["wang1"][2][0], 23.60, zoom=1.0),
    sync("wang2", 0, 23.60, 26.90, zoom=1.3, fout=0.6),
    dict(t0=26.90, t1=28.40, black=True),
    # CLIMAX
    sync("berjaya", 0, 28.40, 31.80, zoom=1.1, fin=0.15),
    broll(31.80, 32.60, "1000035294", 44.0, zoom=1.15),
    # ADVICE: speech montage
    broll(32.60, P["langit"][1][0], "1000035290", 1.0, zoom=1.2),
    broll(P["langit"][1][0], P["langit"][2][0], "1000035287", 40.0, zoom=1.05),
    broll(P["langit"][2][0], P["langit"][3][0], "1000035290", 79.0, zoom=1.1),
    broll(P["langit"][3][0], P["langit"][4][0], "1000035294", 46.0, zoom=1.15),
    broll(P["langit"][4][0], 45.30, "1000035371", 5.0, zoom=1.1),
    broll(45.30, P["rendah"][2][0], "1000035290", 99.0, zoom=1.3),
    broll(P["rendah"][2][0], P["rendah"][4][0], "1000035368", 2.5, zoom=1.1),
    broll(P["rendah"][4][0], 53.60, "1000035370", 4.0, zoom=1.1),
    broll(53.60, 55.90, "1000035293", 105.0, zoom=1.1),
    # END
    broll(55.90, 59.40, "1000035340", 30.0, zoom=1.1, speed=0.6, fout=1.2),
    dict(t0=59.40, t1=TOTAL, black=True),
]

TITLE = ("SEBUAH PERJALANAN ILMU", 3.25, 6.30)        # typewriter, centre
ENDCARD = ("MAJLIS KONVOKESYEN KE-04  ·  UPTM", 56.6, 59.2)
CAPS = {  # line -> [(first piece, last piece, text)]
    "hook": [(0, 0, "Tidak pernah saya bayangkan sama sekali.")],
    "phd": [(0, 0, "Melanjutkan pelajaran ke peringkat PhD...")],
    "ubah": [(0, 1, "...yang paling utama,"), (2, 3, "untuk kembali memberi perubahan kepada masyarakat.")],
    "wang1": [(0, 1, "Pemilihan ke UPTM sebenarnya pada dasarnya"), (2, 2, "adalah tentang faktor kewangan.")],
    "wang2": [(0, 0, "Saya tidak mempunyai kewangan yang baik.")],
    "berjaya": [(0, 0, "Beliau telah berjaya menamatkan pengajian Doktor Falsafah.")],
    "langit": [(0, 0, "Namun ingatlah para graduan sekalian,"), (1, 2, "setinggi mana pun kita terbang di langit yang biru,"),
               (3, 3, "jangan sekali-kali kita lupa"), (4, 4, "rumput menghijau tempat kita mula berpijak.")],
    "rendah": [(0, 1, "Kekal rasa rendah diri,"), (2, 3, "bahawa kita ini semua adalah generasi"), (4, 5, "yang sedang didambakan oleh masyarakat.")],
}

# LOOK=asal (default): original camera colours. LOOK=dramatik: dark teal/orange grade.
LOOK = os.environ.get("LOOK", "asal")
GRADE_DRAMATIK = ("eq=contrast=1.15:brightness=-0.05:saturation=0.78:gamma=0.95,"
         "colorbalance=rs=-0.06:gs=-0.01:bs=0.08:rm=-0.02:bm=0.03:rh=0.07:gh=0.02:bh=-0.06,"
         "vignette=angle=PI/4.2,noise=alls=5:allf=t")
GRADE = GRADE_DRAMATIK if LOOK == "dramatik" else "null"


# ---------------------------------------------------------------- video
def run(cmd):
    subprocess.run(cmd, check=True)


def render_shots(W, H):
    os.makedirs(WORK, exist_ok=True)
    parts = []
    for i, s in enumerate(SHOTS):
        dur = round(s["t1"] - s["t0"], 4)
        out = f"{WORK}/s{i:02d}_{W}.mp4"
        parts.append(out)
        if s.get("black"):
            run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={dur}",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])
            continue
        sp, z = s.get("speed", 1.0), s.get("zoom", 1.0)
        zw, zh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
        vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={zw}:{zh}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H},setsar=1,{GRADE}")
        if s.get("fin"):
            vf += f",fade=in:st=0:d={s['fin']}"
        if s.get("fout"):
            vf += f",fade=out:st={dur - s['fout']:.3f}:d={s['fout']}"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(s['src'], 0):.3f}", "-t", f"{dur * sp + 0.2:.3f}",
             "-i", clip(s["clip"]), "-vf", vf, "-t", f"{dur}", "-an", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), out])
    lst = f"{WORK}/concat_{W}.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    body = f"{WORK}/body_{W}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body])
    return body


def ass_time(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(W, H, preview):
    k = H / 1920
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Special Elite,{int(64 * k)},&H00F2F2F2,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,{int(4 * k)},0,1,0,{int(3 * k)},4,{int(90 * k)},{int(60 * k)},0,1
Style: Cap,Montserrat SemiBold,{int(50 * k)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,{2.2 * k:.1f},{1.5 * k:.1f},2,{int(110 * k)},{int(110 * k)},{int(330 * k)},1
Style: End,Cinzel,{int(44 * k)},&H00E6E6E6,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,{int(3 * k)},0,1,0,0,5,{int(60 * k)},{int(60 * k)},0,1
Style: Mark,Montserrat SemiBold,{int(34 * k)},&H80FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,{int(6 * k)},0,1,0,0,9,{int(30 * k)},{int(30 * k)},{int(40 * k)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    # typewriter title with blinking cursor (like the reference), left-centre
    text, t0, t1 = TITLE
    step = 0.08
    for i in range(1, len(text) + 1):
        a = t0 + (i - 1) * step
        b = t0 + i * step if i < len(text) else t1
        ev.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},Title,,0,0,0,,{{\\fad(0,{300 if i == len(text) else 0})}}{text[:i]}|")
    text, t0, t1 = ENDCARD
    ev.append(f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},End,,0,0,0,,{{\\fad(600,500)}}{text}")
    for name, caps in CAPS.items():
        pt = P[name]
        for a, b, txt in caps:
            s = pt[a][0]
            e = pt[b][0] + pt[b][2] - pt[b][1] + 0.15
            ev.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Cap,,0,0,0,,{{\\fad(120,120)}}{txt}")
    if preview:
        ev.append(f"Dialogue: 2,{ass_time(0)},{ass_time(TOTAL)},Mark,,0,0,0,,PREVIEW")
    path = f"{WORK}/subs_{W}.ass"
    open(path, "w").write(head + "\n".join(ev) + "\n")
    return path


# ---------------------------------------------------------------- audio
def load(n, a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", clip(n),
                          "-ac", "1", "-ar", str(SR), "-af", "highpass=f=90,lowpass=f=12000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def fade(x, fi=0.015, fo=0.015):
    x = x.copy()
    ni, no = int(fi * SR), int(fo * SR)
    if ni: x[:ni] *= np.linspace(0, 1, ni)
    if no: x[-no:] *= np.linspace(1, 0, no)
    return x


def put(buf, t, x, g=1.0):
    i = int(t * SR)
    x = x[: max(0, len(buf) - i)]
    buf[i:i + len(x)] += g * x


def lp_fft(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def bp_fft(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / np.sqrt(1 + (f / hi) ** 4)) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(X, len(x))


def reverb(x, sec=2.8, mix=0.35, seed=1):
    rng = np.random.default_rng(seed)
    n = int(sec * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * sec / 6.9))
    ir = lp_fft(ir, 5000)
    ir /= np.sqrt(np.sum(ir ** 2))
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
    return (1 - mix) * x + mix * y


def tt(d):
    return np.arange(int(d * SR)) / SR


def braam(d=4.0, f=55.0, g=1.0):
    t = tt(d)
    env = (1 - np.exp(-t / 0.02)) * np.exp(-t / (d / 3.2))
    x = np.zeros_like(t)
    for m, det in [(1, 1.0), (1, 1.006), (1.5, 1.0), (2, 0.997), (3, 1.0)]:
        ph = 2 * np.pi * f * m * det * t
        x += (2 * ((ph / (2 * np.pi)) % 1) - 1) / m          # saw
    x = np.tanh(1.8 * lp_fft(x, 900)) * env
    sub_f = 90 * np.exp(-t / 0.25) + 38
    sub = np.sin(2 * np.pi * np.cumsum(sub_f) / SR) * np.exp(-t / 1.2)
    rng = np.random.default_rng(3)
    hit = lp_fft(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.08)
    return g * (0.45 * x + 0.9 * sub + 0.25 * hit)


def heartbeat():
    t = tt(0.5)
    def thump(dl, amp):
        y = np.zeros_like(t)
        i = int(dl * SR)
        tl = t[: len(t) - i]
        y[i:] = amp * np.sin(2 * np.pi * (60 * np.exp(-tl / 0.05) + 42) * tl) * np.exp(-tl / 0.07)
        return y
    return thump(0, 1.0) + thump(0.22, 0.7)


def tick():
    t = tt(0.06)
    rng = np.random.default_rng(5)
    return bp_fft(rng.standard_normal(len(t)), 2500, 7000) * np.exp(-t / 0.008) * 0.6


def riser(d=2.0):
    t = tt(d)
    rng = np.random.default_rng(7)
    n = rng.standard_normal(len(t))
    # sweep by blending bands
    lo = bp_fft(n, 300, 1200); hi = bp_fft(n, 2000, 9000)
    k = (t / d) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(120 + 600 * (t / d) ** 2) / SR)
    return ((1 - k) * lo + k * hi) * k * 0.8 + tone * k * 0.25


def pad(freqs, d, g=1.0, cut=1400):
    t = tt(d)
    x = np.zeros_like(t)
    for f in freqs:
        for det in (0.996, 1.0, 1.004):
            ph = f * det * t
            x += 2 * (ph % 1) - 1
    x = lp_fft(x / (3 * len(freqs)), cut)
    env = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.0).clip(0)
    return g * x * env


def piano(f, d=3.0, g=1.0):
    t = tt(d)
    x = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.2 + h)) / h for h in (1, 2, 3, 4))
    return g * x * (1 - np.exp(-t / 0.004))


def note(n):  # midi -> Hz
    return 440 * 2 ** ((n - 69) / 12)


def score(dlg_mask):
    N = int(TOTAL * SR)
    mus = np.zeros(N)
    t = tt(TOTAL)
    # drone: A minor, slow swell, darker in the struggle, brighter at the climax
    drone = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.41 * t) + 0.3 * np.sin(2 * np.pi * 110.3 * t))
    drone *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
    rng = np.random.default_rng(11)
    wind = bp_fft(rng.standard_normal(N), 150, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1))
    denv = np.interp(t, [0, 2, 15, 16.4, 26.4, 26.9, 28.4, 55.9, 59.5, 60], [0, .5, .6, .8, .9, 0, .6, .7, 0, 0])
    mus += 0.10 * drone * denv + 0.05 * wind * denv
    # braams on the big cuts
    for at, g, f in [(2.90, 0.9, 55), (6.40, 0.45, 55), (15.20, 0.7, 49), (28.40, 1.1, 55), (55.90, 0.8, 55)]:
        put(mus, at, braam(4.5, f), 0.30 * g)
    # clock ticks build tension through the story (100 bpm), louder over time
    for at in np.arange(6.4, 15.2, 0.6):
        put(mus, at, tick(), 0.10 + 0.10 * (at - 6.4) / 9)
    # heartbeat under the money struggle
    for at in np.arange(15.4, 26.6, 1.0):
        put(mus, at, heartbeat(), 0.35)
    put(mus, 26.9, riser(1.5), 0.22)
    # emotional chords from the climax to the end: Am - F - C - G - Am
    prog = [[57, 60, 64], [53, 57, 60], [48, 55, 60, 64], [55, 59, 62]] * 2 + [[53, 57, 60, 65]]
    chords = [(28.4 + 3.5 * i, c) for i, c in enumerate(prog)]
    for i, (at, ch) in enumerate(chords):
        d = 3.7 if i < len(chords) - 1 else 4.0
        put(mus, at, pad([note(m) for m in ch] + [note(ch[0] - 12)], d), 0.16)
        for j, m in enumerate(ch + [ch[1] + 12]):
            put(mus, at + j * 0.8, piano(note(m + 12), 3.0), 0.06)
    mus = reverb(mus, 3.0, 0.3)
    # duck under dialogue
    duck = 1 - 0.55 * dlg_mask
    return mus * duck


def dialogue():
    N = int(TOTAL * SR)
    dlg = np.zeros(N)
    mask = np.zeros(N)
    for name in PLACE:
        xs = [fade(load(D[name]["clip"], a, b)) for _, a, b in P[name]]
        x = np.concatenate(xs)
        rms = np.sqrt(np.mean(x ** 2)) + 1e-9
        x *= 10 ** (-19 / 20) / rms                       # rough level match
        put(dlg, P[name][0][0], x)
        i, j = int(P[name][0][0] * SR), int(end(name) * SR)
        mask[i:j] = 1
    # applause / hall air under the ending
    amb = fade(load("1000035290", 12.5, 15.3), 0.4, 1.2)
    put(dlg, 55.9, amb, 0.5)
    k = int(0.25 * SR)
    mask = np.convolve(mask, np.ones(k) / k, mode="same")
    return dlg, mask


def make_audio(out):
    dlg, mask = dialogue()
    mus = score(mask)
    mix = dlg + mus
    mix /= max(1e-9, np.max(np.abs(mix))) / 0.9
    raw = f"{WORK}/mix.f32"
    mix.astype(np.float32).tofile(raw)
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw,
         "-af", "loudnorm=I=-14:TP=-1.0:LRA=11,aresample=48000", "-ac", "2", "-c:a", "pcm_s16le", out])


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    W, H = (540, 960) if mode == "preview" else (1080, 1920)
    os.makedirs(WORK, exist_ok=True)
    body = render_shots(W, H)
    subs = write_ass(W, H, mode == "preview")
    wav = f"{WORK}/mix.wav"
    make_audio(wav)
    out_dir = os.path.join(PROJ, "output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "teaser-preview.mp4" if mode == "preview" else "teaser-final-1080x1920.mp4")
    crf = "26" if mode == "preview" else "17"
    run(["ffmpeg", "-v", "error", "-y", "-i", body, "-i", wav, "-vf", f"ass={subs}",
         "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), "-movflags", "+faststart", out])
    print(out)


if __name__ == "__main__":
    main()
