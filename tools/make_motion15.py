"""Shell Café 15 s motion-graphics promo: footage + kinetic type + synthesized music & SFX.

Usage (from repo root):
  python3 tools/make_motion15.py <uploads_dir> <out.mp4>
<uploads_dir> holds the five source clips (matched by the id in their file name).
Needs: ffmpeg, numpy, pillow. Everything else (music, SFX, graphics) is generated here.
"""
import math, os, random, subprocess, sys, tempfile, glob, wave
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 15.0
NF = int(DUR * FPS)
SR = 48000

TEAL = (10, 92, 99); TEAL_L = (32, 140, 146); TEAL_D = (5, 52, 58)
YEL = (255, 206, 31); RED = (221, 29, 33); PINK = (255, 112, 146); CREAM = (250, 243, 230)
WHITE = (255, 255, 255)
FD = "/usr/share/fonts/opentype/inter/"

CLIPS = {"cup": "7d715c59", "beans": "5130195e", "poster": "51808153",
         "americano": "7c4fb73d", "straw": "83a42871"}
# name, start, end, clip, src_in, src_out, time-curve
SHOTS = [
    ("cup", 1.0, 2.0, "cup", 3.9, 5.5, "lin"),
    ("esp", 2.0, 3.5, "americano", 0.2, 2.7, "ramp"),
    ("ice", 3.5, 5.0, "americano", 33.6, 37.0, "ramp"),
    ("blend", 5.0, 6.5, "straw", 2.4, 7.2, "ramp"),
    ("pour", 6.5, 9.0, "straw", 28.8, 33.8, "ramp"),
    ("hero", 9.0, 10.5, "straw", 47.9, 48.9, "lin"),
    ("poster", 10.5, 13.0, "poster", 1.2, 4.2, "lin"),
    ("end", 13.0, 15.0, "beans", 4.0, 6.5, "lin"),
]
WHIPS = {2.0: (1, 0), 3.5: (-1, 0), 5.0: (0, -1), 6.5: (1, 0), 10.5: (0, 1)}
STEPS = {"esp": ("01", "ESPRESSO", "Shot pekat, aroma penuh"),
         "ice": ("02", "AIS", "Sejuk sampai ke hujung"),
         "blend": ("03", "STRAWBERRY", "Susu strawberi dikisar gebu"),
         "pour": ("04", "TUANG", "Lapisan demi lapisan")}
ICE_HITS = [3.62, 3.76, 3.9, 4.08, 4.3]
WORD_SLAMS = [(7.45, "SEJUK.", WHITE), (7.95, "MANIS.", PINK), (8.45, "PENUH RASA.", YEL)]


# ---------------------------------------------------------------- easing
def cl(u): return 0.0 if u < 0 else 1.0 if u > 1 else u
def e_out(u): u = cl(u); return 1 - (1 - u) ** 3
def e_in(u): u = cl(u); return u ** 3
def e_io(u): u = cl(u); return u * u * (3 - 2 * u)
def e_back(u, s=1.9): u = cl(u) - 1; return u * u * ((s + 1) * u + s) + 1
def prog(t, a, b): return cl((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u


# ---------------------------------------------------------------- text / sprites
@lru_cache(None)
def font(name, size): return ImageFont.truetype(FD + name + ".otf", size)


@lru_cache(None)
def text_img(s, fname, size, fill, stroke=0, sfill=None, shadow=True, track=0):
    f = font(fname, size)
    asc, desc = f.getmetrics()
    w = int(sum(f.getlength(c) for c in s) + track * max(len(s) - 1, 0)) + 2 * stroke + 40
    h = asc + desc + 2 * stroke + 40
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    x = 20 + stroke
    for c in s:
        d.text((x, 20 + stroke), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
        x += f.getlength(c) + track
    if shadow:
        a = im.split()[3].filter(ImageFilter.GaussianBlur(8))
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * 0.55)))
        out = Image.new("RGBA", (w, h))
        out.alpha_composite(sh, (0, 6))
        out.alpha_composite(im)
        im = out
    return im


def comp(layer, img, x, y, clip=None):
    """alpha-composite img at integer (x,y), clipped to the layer (and to rows clip=(y0,y1))."""
    x, y = int(round(x)), int(round(y))
    y0, y1 = (0, H) if clip is None else clip
    sx0, sy0 = max(0, -x), max(0, -y, y0 - y)
    sx1, sy1 = min(img.width, W - x), min(img.height, H - y, y1 - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    layer.alpha_composite(img.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def place(layer, img, cx, cy, scale=1.0, alpha=1.0, rot=0.0, clip=None):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BICUBIC)
    if rot: img = img.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = np.asarray(img.split()[3], dtype=np.float32) * alpha
        img = img.copy(); img.putalpha(Image.fromarray(a.astype(np.uint8)))
    comp(layer, img, cx - img.width / 2, cy - img.height / 2, clip)


def char_offsets(s, fname, size, track=0):
    f = font(fname, size); xs = []; x = 0
    for c in s:
        xs.append(x + f.getlength(c) / 2); x += f.getlength(c) + track
    return [v - x / 2 for v in xs], x


def kinetic(layer, t, t0, s, fname, size, fill, cx, cy, stagger=0.035, dur=0.32,
            mode="up", stroke=0, sfill=None, track=0, out_t=None):
    """per-letter animated line. mode up: rise+fade, slam: scale-down from big."""
    offs, _ = char_offsets(s, fname, size, track)
    for i, (c, ox) in enumerate(zip(s, offs)):
        if c == " ": continue
        u = prog(t, t0 + i * stagger, t0 + i * stagger + dur)
        if u <= 0: continue
        a = cl(u * 3)
        if out_t is not None: a *= 1 - prog(t, out_t, out_t + 0.15)
        im = text_img(c, fname, size, fill, stroke, sfill)
        if mode == "slam":
            place(layer, im, cx + ox, cy, scale=lerp(2.2, 1.0, e_back(u, 1.4)), alpha=a)
        else:
            place(layer, im, cx + ox, cy + (1 - e_back(u)) * size * 0.6, alpha=a,
                  rot=(1 - e_out(u)) * 12)


def star(d, cx, cy, r, col):
    pts = []
    for k in range(8):
        ang = k * math.pi / 4; rr = r if k % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col)


def burst_poly(cx, cy, r0, r1, n, rot):
    pts = []
    for k in range(2 * n):
        ang = rot + k * math.pi / n; rr = r1 if k % 2 == 0 else r0
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return pts


# ---------------------------------------------------------------- footage
class Footage:
    def __init__(self, src_dir, work):
        self.dirs = {}
        for name, a, b, clip, si, so, _ in SHOTS:
            path = glob.glob(os.path.join(src_dir, f"{CLIPS[clip]}*.mp4"))[0]
            d = os.path.join(work, name); os.makedirs(d, exist_ok=True)
            if not os.listdir(d):
                subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{si:.3f}", "-i", path, "-t",
                                f"{so - si + 0.3:.3f}", "-vf",
                                f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                                "-q:v", "2", os.path.join(d, "%04d.jpg")], check=True)
            self.dirs[name] = (d, len(os.listdir(d)))
        self.cache = {}

    def load(self, name, i):
        d, n = self.dirs[name]; i = max(0, min(n - 1, i)); k = (name, i)
        if k not in self.cache:
            if len(self.cache) > 12: self.cache.pop(next(iter(self.cache)))
            self.cache[k] = np.asarray(Image.open(os.path.join(d, f"{i + 1:04d}.jpg")).convert("RGB"),
                                       dtype=np.float32)
        return self.cache[k]

    def frame(self, shot, t):
        name, a, b, clip, si, so, curve = shot
        u = cl((t - a) / (b - a))
        if curve == "ramp": u = u + 0.6 * math.sin(2 * math.pi * u) / (2 * math.pi)
        fi = u * (so - si) * FPS
        i0 = int(fi); fr = fi - i0
        f0 = self.load(name, i0)
        return f0 if fr < 0.05 else f0 * (1 - fr) + self.load(name, i0 + 1) * fr


def zoom(arr, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < 1e-3: return arr
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)), dtype=np.float32)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.45 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2))[..., None].clip(0.5, 1)
RAD = np.sqrt((xx - W / 2) ** 2 + (yy - H * 0.42) ** 2)[..., None]


def grade(arr):
    a = arr / 255.0
    a = a + 0.12 * (a - 0.5) * (1 - abs(2 * a - 1))  # gentle S-curve
    a = a * np.array([1.04, 1.0, 0.96], np.float32)  # warm
    lum = a.mean(axis=2, keepdims=True)
    a = lum + (a - lum) * 1.15  # saturation
    return np.clip(a * VIG * 255, 0, 255)


def teal_bg(t, shade=1.0):
    g = np.clip(1 - RAD / 1500, 0, 1)
    c0 = np.array(TEAL_D, np.float32); c1 = np.array(TEAL_L, np.float32)
    return (c0 + (c1 - c0) * g) * shade


def motion_blur(arr, k, axis):
    k = int(k)
    if k < 3: return arr
    c = np.cumsum(arr, axis=axis, dtype=np.float32)
    pad = [(0, 0)] * 3; pad[axis] = (k, 0)
    c = np.pad(c, pad, mode="edge")
    sl_hi = [slice(None)] * 3; sl_lo = [slice(None)] * 3
    n = arr.shape[axis]
    sl_hi[axis] = slice(k, k + n); sl_lo[axis] = slice(0, n)
    return (c[tuple(sl_hi)] - c[tuple(sl_lo)]) / k


# ---------------------------------------------------------------- scenes
def overlay_new(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def intro(t, foot):
    base = teal_bg(t)
    L = overlay_new(); d = ImageDraw.Draw(L)
    cx, cy = 540, 760
    # rotating sunburst + sun
    s = e_back(prog(t, 0.0, 0.35))
    if s > 0:
        rays = Image.new("RGBA", (W, H)); rd = ImageDraw.Draw(rays)
        for k in range(14):
            a0 = math.radians(t * 25 + k * 360 / 14); a1 = a0 + math.radians(360 / 28)
            R = 1500 * s
            rd.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)),
                        (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=YEL + (38,))
        L.alpha_composite(rays)
        for rr, al in ((330, 50), (290, 255)):
            r = rr * e_back(prog(t, 0.05, 0.4)) * (1 + 0.03 * math.sin(t * 14))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YEL + (al,))
        # heat shimmer lines on the sun
        for j in range(3):
            y = cy - 60 + j * 60; ph = t * 8 + j
            pts = [(cx - 150 + x, y + 10 * math.sin(ph + x / 30)) for x in range(0, 301, 15)]
            d.line(pts, fill=(255, 150, 20, int(200 * cl(prog(t, 0.3, 0.5)))), width=12, joint="curve")
    kinetic(L, t, 0.12, "PANAS", "InterDisplay-Black", 250, WHITE, 540, 1150, stagger=0.05, dur=0.22, mode="slam")
    kinetic(L, t, 0.42, "DI LUAR?", "InterDisplay-ExtraBold", 120, YEL, 540, 1330, stagger=0.03)
    arr = base * (1 - np.asarray(L, np.float32)[..., 3:] / 255) + np.asarray(L, np.float32)[..., :3] * (
        np.asarray(L, np.float32)[..., 3:] / 255)
    if t >= 1.0:  # iris reveal of the cup shot from the sun
        r = 1500 * e_io(prog(t, 1.0, 1.32))
        m = (RAD.squeeze(-1) * 0 + np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) < r)[..., None]
        shot_arr = cup_scene(t, foot)
        ring = (np.abs(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) - r) < 14)[..., None] & (r < 1450)
        arr = np.where(m, shot_arr, arr)
        arr = np.where(ring, np.array(YEL, np.float32), arr)
    return arr


def cup_scene(t, foot):
    sh = SHOTS[0]
    arr = grade(zoom(foot.frame(sh, t), 1.12 - 0.08 * prog(t, 1.0, 2.0), 540, 1100))
    L = overlay_new(); d = ImageDraw.Draw(L)
    kinetic(L, t, 1.28, "JOM,", "InterDisplay-Black", 130, WHITE, 540, 330)
    u = e_out(prog(t, 1.45, 1.7))
    if u > 0:
        im = text_img("SEJUKKAN HARI.", "InterDisplay-Black", 108, TEAL, shadow=False)
        bw = (im.width + 30) * u
        d.rounded_rectangle((540 - (im.width + 30) / 2, 410, 540 - (im.width + 30) / 2 + bw, 560), 26, fill=YEL)
        place(L, im, 540, 485, alpha=cl(prog(t, 1.55, 1.7)), clip=(410, 560))
    return blend_layer(arr, L)


def blend_layer(arr, L):
    a = np.asarray(L, np.float32)
    al = a[..., 3:] / 255
    return arr * (1 - al) + a[..., :3] * al


def progress_bar(L, d, step, t, a):
    x0, y, w, gap = 140, 1560, 185, 15
    for i in range(4):
        x = x0 + i * (w + gap)
        d.rounded_rectangle((x, y, x + w, y + 14), 7, fill=(255, 255, 255, 70))
        f = 1.0 if i < step else e_out(prog(t, a, a + 0.4)) if i == step else 0
        if f > 0: d.rounded_rectangle((x, y, x + max(14, w * f), y + 14), 7, fill=YEL + (255,))


def step_scene(sh, t, foot):
    name, a, b = sh[0], sh[1], sh[2]
    lt = t - a
    z = 1.18 - 0.1 * prog(t, a, b) + 0.08 * math.exp(-lt * 9)
    focus = {"esp": (540, 1150), "ice": (540, 1250), "blend": (720, 900), "pour": (560, 1150)}[name]
    arr = grade(zoom(foot.frame(sh, t), z, *focus))
    L = overlay_new(); d = ImageDraw.Draw(L)
    num, label, cap = STEPS[name]
    step = list(STEPS).index(name)
    # big outlined number
    u = e_back(prog(lt, 0.02, 0.32))
    place(L, text_img(num, "InterDisplay-Black", 260, (0, 0, 0, 0), stroke=5, sfill=WHITE, shadow=False),
          lerp(-200, 215, u), 300, alpha=cl(u * 2))
    # label pill wipe
    im = text_img(label, "InterDisplay-Black", 92, WHITE, shadow=False, track=4)
    pw = im.width + 40; u2 = e_out(prog(lt, 0.12, 0.36))
    if u2 > 0:
        d.rounded_rectangle((70, 430, 70 + pw * u2, 560), 30, fill=TEAL + (240,))
        d.rounded_rectangle((70, 430, 70 + 16, 560), 8, fill=YEL + (255,))
        kinetic(L, lt, 0.2, label, "InterDisplay-Black", 92, WHITE, 70 + pw / 2 + 8, 495, stagger=0.02, dur=0.2,
                track=4)
    kinetic(L, lt, 0.38, cap, "Inter-SemiBold", 50, WHITE, 70 + char_offsets(cap, "Inter-SemiBold", 50)[1] / 2 + 10,
            620, stagger=0.012, dur=0.25)
    progress_bar(L, d, step, lt, 0.1)
    # scene specific particles
    if name == "esp":
        rnd = random.Random(3)
        for k in range(16):
            x = rnd.uniform(150, 930); sp = rnd.uniform(220, 420); ph = rnd.uniform(0, 1.0)
            yv = 1500 - ((lt + ph) * sp) % 900; r = rnd.uniform(6, 16)
            d.ellipse((x - r, yv - r, x + r, yv + r), outline=CREAM + (150,), width=4)
    if name == "ice":
        rnd = random.Random(7)
        for k, ht in enumerate(ICE_HITS):
            st = ht - a - 0.35
            if lt < st: continue
            for j in range(2):
                x0 = rnd.uniform(200, 880); vx = rnd.uniform(-80, 80); sz = rnd.uniform(60, 100)
                rot0 = rnd.uniform(0, 90); vr = rnd.uniform(-300, 300)
                tt = lt - st; y = -120 + 0.5 * 5200 * tt ** 2
                if y > 1250:  # bounce + fade
                    continue
                ang = math.radians(rot0 + vr * tt); x = x0 + vx * tt
                pts = [(x + sz / 2 * math.cos(ang + q * math.pi / 2 + math.pi / 4) * 1.41,
                        y + sz / 2 * math.sin(ang + q * math.pi / 2 + math.pi / 4) * 1.41) for q in range(4)]
                d.polygon(pts, fill=(220, 245, 255, 120), outline=(255, 255, 255, 230), width=5)
                d.line([pts[0], pts[1]], fill=(255, 255, 255, 255), width=9)
        for ht in ICE_HITS:  # ripple rings on clink
            u3 = prog(t, ht, ht + 0.45)
            if 0 < u3 < 1:
                r = 60 + 340 * e_out(u3)
                d.ellipse((540 - r, 1180 - r * 0.4, 540 + r, 1180 + r * 0.4), outline=(255, 255, 255, int(200 * (1 - u3))),
                          width=6)
    if name == "blend":
        for k in range(3):
            r = 230 + k * 70; st = (lt * (500 + 120 * k)) % 360
            d.arc((720 - r, 900 - r, 720 + r, 900 + r), st, st + 110, fill=PINK + (200 - k * 40,), width=14 - 3 * k)
            d.arc((720 - r, 900 - r, 720 + r, 900 + r), st + 180, st + 250, fill=WHITE + (150 - k * 30,), width=8)
        for k in range(10):
            ang = lt * 6 + k * 2 * math.pi / 10; r = 380 + 30 * math.sin(lt * 8 + k)
            x, y = 720 + r * math.cos(ang), 900 + r * math.sin(ang) * 0.9; rr = 12 + 6 * (k % 3)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=PINK + (220,))
    if name == "pour":
        for i, (ts, word, col) in enumerate(WORD_SLAMS):
            if t < ts: continue
            u4 = prog(t, ts, ts + 0.22)
            y = 900 + i * 165
            im = text_img(word, "InterDisplay-Black", 150, col, stroke=0, shadow=True)
            place(L, im, 540, y, scale=lerp(1.9, 1.0, e_back(u4, 1.3)), alpha=cl(u4 * 4))
            if u4 < 1:  # impact streaks
                for q in range(6):
                    ang = q * math.pi / 3 + 0.4; r0, r1 = 320 + 200 * u4, 380 + 300 * u4
                    d.line((540 + r0 * math.cos(ang), y + r0 * 0.35 * math.sin(ang), 540 + r1 * math.cos(ang),
                            y + r1 * 0.35 * math.sin(ang)), fill=col + (int(255 * (1 - u4)),), width=8)
    return blend_layer(arr, L)


def hero_scene(t, foot):
    sh = SHOTS[5]; lt = t - 9.0
    z = 1.0 + 0.18 * math.exp(-lt * 6) + 0.04 * lt
    arr = grade(zoom(foot.frame(sh, t), z, 560, 1150))
    L = overlay_new(); d = ImageDraw.Draw(L)
    for k in range(3):  # expanding rings
        u = prog(lt, 0.02 + k * 0.12, 0.8 + k * 0.12)
        if 0 < u < 1:
            r = 120 + 900 * e_out(u)
            d.ellipse((540 - r, 1150 - r, 540 + r, 1150 + r), outline=YEL + (int(230 * (1 - u)),), width=int(18 * (1 - u)) + 2)
    rnd = random.Random(11)
    for k in range(9):  # twinkles
        x, y = rnd.uniform(120, 960), rnd.uniform(700, 1500); ph = rnd.uniform(0, 6)
        s = max(0, math.sin(lt * 9 + ph)) * cl(lt * 4)
        if s > 0.05: star(d, x, y, 45 * s, WHITE + (230,))
    # title
    clip = (190, 360)
    u = e_out(prog(lt, 0.18, 0.45))
    place(L, text_img("ICED AMERICANO", "InterDisplay-Black", 104, WHITE), 540, 285 + (1 - u) * 170, clip=clip)
    u2 = e_back(prog(lt, 0.4, 0.62))
    if u2 > 0:
        im = text_img("× STRAWBERRY", "InterDisplay-Black", 88, WHITE, shadow=False)
        sc = u2; w2, h2 = (im.width + 40) * sc, 130 * sc
        d.rounded_rectangle((540 - w2 / 2, 440 - h2 / 2, 540 + w2 / 2, 440 + h2 / 2), int(65 * sc), fill=PINK + (255,))
        place(L, im, 540, 440, scale=sc)
    arr = blend_layer(arr, L)
    fl = math.exp(-lt * 12)  # white flash
    return arr * (1 - fl) + 255 * fl


STRIPES = None


def poster_scene(t, foot):
    global STRIPES
    lt = t - 10.5
    if STRIPES is None:
        STRIPES = (((xx + yy) % 160) < 70)[..., None]
    sh_ = int(lt * 120) % 160
    stripes = np.roll(STRIPES, sh_, axis=1)
    arr = np.where(stripes, teal_bg(t) * 1.12, teal_bg(t))
    L = overlay_new(); d = ImageDraw.Draw(L)
    # header
    kinetic(L, lt, 0.1, "TAWARAN BULANAN", "InterDisplay-ExtraBold", 54, YEL, 540, 150, stagger=0.015, track=6)
    kinetic(L, lt, 0.2, "DI SHELL APP", "InterDisplay-Black", 104, WHITE, 540, 240, stagger=0.025)
    # poster card
    u = e_back(prog(lt, 0.0, 0.45), 1.2)
    src = Image.fromarray(np.clip(grade(foot.frame(SHOTS[6], t)), 0, 255).astype(np.uint8))
    cw, ch = 600, 1067
    card = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0))
    m = Image.new("L", (cw + 24, ch + 24)); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw + 23, ch + 23), 44, fill=255)
    card.paste(WHITE + (255,), (0, 0), m)
    m2 = Image.new("L", (cw, ch)); ImageDraw.Draw(m2).rounded_rectangle((0, 0, cw - 1, ch - 1), 34, fill=255)
    card.paste(src.resize((cw, ch), Image.BICUBIC), (12, 12), m2)
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0)); shadow.putalpha(m.point(lambda v: v // 2))
    rot = lerp(14, -3, u) + 0.8 * math.sin(lt * 3)
    fy = math.sin(lt * 2.6) * 8
    place(L, shadow.filter(ImageFilter.GaussianBlur(20)), 560, lerp(2000, 905, u) + 30 + fy, rot=rot, alpha=0.8)
    place(L, card, 540, lerp(2000, 895, u) + fy, rot=rot)
    # price badge
    ub = prog(lt, 0.5, 0.82)
    if ub > 0:
        sc = e_back(ub, 2.2); bx, by = 285, 1300
        burst = Image.new("RGBA", (560, 560)); bd = ImageDraw.Draw(burst)
        bd.polygon(burst_poly(280, 280, 200, 250, 16, lt * 0.9), fill=RED + (255,))
        bd.ellipse((280 - 175, 280 - 175, 280 + 175, 280 + 175), fill=YEL + (255,))
        bd.ellipse((280 - 155, 280 - 155, 280 + 155, 280 + 155), outline=RED + (255,), width=5)
        burst.alpha_composite(text_img("DONAT", "InterDisplay-Black", 54, TEAL, shadow=False, track=4),
                              (280 - text_img("DONAT", "InterDisplay-Black", 54, TEAL, shadow=False, track=4).width // 2, 150))
        pr = text_img("RM1*", "InterDisplay-Black", 140, RED, shadow=False)
        burst.alpha_composite(pr, (280 - pr.width // 2, 205))
        place(L, burst, bx, by, scale=sc * 0.95, rot=lerp(-40, 8, e_out(ub)))
        rnd = random.Random(5)  # confetti burst
        pu = prog(lt, 0.5, 1.4)
        if 0 < pu < 1:
            for k in range(26):
                ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(300, 650); col = rnd.choice([YEL, WHITE, PINK, RED])
                r = sp * e_out(pu); x, y = bx + r * math.cos(ang), by + r * math.sin(ang) + 300 * pu ** 2
                s = 14 * (1 - pu) + 4
                d.rectangle((x - s, y - s / 2, x + s, y + s / 2), fill=col + (int(255 * (1 - pu)),))
    # bottom pill
    up = e_back(prog(lt, 0.9, 1.15))
    if up > 0:
        im = text_img("Tambah RM5 untuk minuman Shell Café", "Inter-Bold", 44, TEAL, shadow=False)
        pw = (im.width + 30) * up
        d.rounded_rectangle((540 - pw / 2, 1500, 540 + pw / 2, 1590), 45, fill=WHITE + (255,))
        place(L, im, 540, 1545, scale=up)
    arr = blend_layer(arr, L)
    if t > 12.75:  # teal circle wipe out of the badge into the end card
        r = 2300 * e_in(prog(t, 12.75, 13.0))
        m = (np.sqrt((xx - 285) ** 2 + (yy - 1300) ** 2) < r)[..., None]
        arr = np.where(m, end_bg(13.0, foot), arr)
    return arr


END_BG = {}


def end_bg(t, foot):
    fi = int((t - 13.0) * FPS) // 3
    if fi not in END_BG:
        f = foot.frame(SHOTS[7], 13.0 + fi * 3 / FPS)
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((270, 480)).filter(ImageFilter.GaussianBlur(6))
        b = np.asarray(im.resize((W, H), Image.BICUBIC), np.float32)
        END_BG[fi] = b * 0.3 + teal_bg(t) * 0.7
    return END_BG[fi]


def end_scene(t, foot):
    lt = t - 13.0
    arr = end_bg(t, foot).copy()
    L = overlay_new(); d = ImageDraw.Draw(L)
    rnd = random.Random(21)
    for k in range(18):  # rising bubbles
        x = rnd.uniform(60, 1020); sp = rnd.uniform(60, 160); r = rnd.uniform(6, 22); ph = rnd.uniform(0, 1900)
        y = 1900 - (ph + lt * sp) % 1950
        d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE + (90,), width=3)
    # logo ring
    ur = e_back(prog(lt, 0.05, 0.45))
    if ur > 0:
        r = 330 * ur
        d.ellipse((540 - r, 800 - r, 540 + r, 800 + r), fill=TEAL + (255,), outline=YEL + (255,), width=14)
        for k in range(12):
            ang = k * math.pi / 6 + lt * 0.6; r0, r1 = r + 30, r + 30 + 40 * e_out(prog(lt, 0.2, 0.6))
            d.line((540 + r0 * math.cos(ang), 800 + r0 * math.sin(ang), 540 + r1 * math.cos(ang),
                    800 + r1 * math.sin(ang)), fill=YEL + (200,), width=8)
    kinetic(L, lt, 0.2, "Shell", "InterDisplay-SemiBold", 110, WHITE, 540, 690, stagger=0.04)
    kinetic(L, lt, 0.32, "café", "InterDisplay-Black", 210, WHITE, 540, 860, stagger=0.06, mode="slam", dur=0.25)
    ul = e_out(prog(lt, 0.55, 0.85))
    if ul > 0:
        d.rounded_rectangle((540 - 200 * ul, 990, 540 + 200 * ul, 1006), 8, fill=YEL + (255,))
    kinetic(L, lt, 0.6, "Sentiasa Penuh Rasa", "InterDisplay-BoldItalic", 84, YEL, 540, 1230, stagger=0.02)
    up = e_back(prog(lt, 0.95, 1.2))
    if up > 0:
        im = text_img("SINGGAH HARI INI", "InterDisplay-Black", 58, TEAL, shadow=False, track=3)
        pw, ph = (im.width + 50) * up, 110 * up
        d.rounded_rectangle((540 - pw / 2, 1370 - ph / 2, 540 + pw / 2, 1370 + ph / 2), int(55 * up), fill=WHITE + (255,))
        place(L, im, 540, 1370, scale=up)
    da = cl(prog(lt, 1.1, 1.4))
    for i, line in enumerate(["*Tawaran donat melalui Shell App, 1 Ogos – 31 Disember.",
                              "Tertakluk pada terma & syarat."]):
        place(L, text_img(line, "Inter-Medium", 30, (255, 255, 255, 200), shadow=False), 540, 1480 + i * 42, alpha=da)
    for k, (sx, sy, ph) in enumerate(((250, 560, 0.0), (860, 640, 0.3), (800, 1060, 0.55), (300, 1010, 0.8))):
        s = max(0, math.sin((lt - 0.4 - ph) * 7)) * (lt > 0.4 + ph)
        if s > 0.05: star(d, sx, sy, 40 * s, WHITE + (240,))
    return blend_layer(arr, L)


def scene(t, foot):
    if t < 1.0: return intro(t, foot)
    if t < 2.0: return intro(t, foot) if t < 1.33 else cup_scene(t, foot)
    if t < 9.0:
        sh = next(s for s in SHOTS if s[1] <= t < s[2])
        return step_scene(sh, t, foot)
    if t < 10.5: return hero_scene(t, foot)
    if t < 13.0: return poster_scene(t, foot)
    return end_scene(t, foot)


SHAKES = [(0.12 + 0.05 * i + 0.1, 14) for i in range(5)] + [(ts + 0.08, 18) for ts, _, _ in WORD_SLAMS] + [(9.0, 26),
                                                                                                          (11.0, 16)]


def render_frame(t, foot):
    arr = scene(t, foot)
    for c, (dx, dy) in WHIPS.items():
        if abs(t - c) < 0.12:
            if t < c: u = e_in(prog(t, c - 0.12, c)); off = -u
            else: u = e_out(prog(t, c, c + 0.12)); off = 1 - u
            axis = 1 if dx else 0; sgn = dx or dy
            span = W if axis == 1 else H
            arr = np.roll(arr, int(sgn * off * span * 0.6), axis=axis)
            arr = motion_blur(arr, 160 * (1 - abs(2 * u - 1)) + 40 * abs(off), axis)
    sx = sy = 0.0
    for ts, amp in SHAKES:
        if 0 <= t - ts < 0.25:
            k = amp * math.exp(-(t - ts) * 16); sx += k * math.sin(t * 93); sy += k * math.cos(t * 71)
    if sx or sy: arr = np.roll(arr, (int(sy), int(sx)), axis=(0, 1))
    return np.clip(arr, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- audio
rng = np.random.default_rng(1)
N = int(DUR * SR)


def tt(n): return np.arange(n) / SR
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


def fft_filter(x, lo=0, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: g *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def sweep_filter(x, c0, c1, q=1.5, block=1024):
    """band-pass whose centre moves exponentially c0->c1 over x (overlap-add STFT)."""
    hop = block // 2; win = np.hanning(block); out = np.zeros(len(x) + block)
    xp = np.pad(x, (0, block)); f = np.fft.rfftfreq(block, 1 / SR)
    nb = max(1, (len(x)) // hop)
    for i in range(nb + 1):
        s = i * hop; c = c0 * (c1 / c0) ** (min(1, i / max(nb, 1)))
        g = np.exp(-0.5 * (np.log2(np.maximum(f, 1) / c) * q) ** 2)
        out[s:s + block] += np.fft.irfft(np.fft.rfft(xp[s:s + block] * win) * g, block)
    return out[:len(x)]


def add(buf, x, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    x = x[:N - i] * gain
    buf[0, i:i + len(x)] += x * math.sqrt(0.5 * (1 - pan)) * 1.414
    buf[1, i:i + len(x)] += x * math.sqrt(0.5 * (1 + pan)) * 1.414


def reverb(x, secs=1.4, wet=0.25):
    n = int(secs * SR); ir = rng.standard_normal(n) * np.exp(-tt(n) * 5 / secs)
    ir = fft_filter(ir, 200, 7000); ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:len(x)]
    return x + wet * y


def kick(): n = int(0.4 * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(45 + 110 * np.exp(-t * 30)) / SR; return (np.sin(ph) * np.exp(-t * 7) + 0.3 * rng.standard_normal(n) * np.exp(-t * 300)) * 0.95
def clap():
    n = int(0.3 * SR); t = tt(n); nz = fft_filter(rng.standard_normal(n), 900, 3500)
    e = np.exp(-t * 22) + sum(np.exp(-(t - d) * 120) * (t >= d) for d in (0, 0.01, 0.02)) * 0.5
    return nz * e * 0.5
def hat(open_=False): n = int((0.25 if open_ else 0.05) * SR); return fft_filter(rng.standard_normal(n), 7000) * np.exp(-tt(n) * (14 if open_ else 80)) * 0.35
def saw(f, n, det=(0,)):
    t = tt(n); return sum(2 * ((t * f * 2 ** (c / 1200)) % 1) - 1 for c in det) / len(det)


def pluck(m, dur=0.35):
    n = int(dur * SR); t = tt(n); f = mtof(m)
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * saw(f, n)) * np.exp(-t * 9)
    return x * np.minimum(1, t * 400)


CHORDS = [(0, [58, 62, 65, 69]), (2, [53, 57, 60, 64]), (4, [48, 52, 55, 60]), (6, [50, 53, 57, 60]),
          (8, [46, 50, 53, 57]), (9, [55, 58, 62, 65]), (10, [48, 52, 55, 58]), (10.5, [50, 53, 57, 62]),
          (11.5, [46, 50, 53, 57]), (12.5, [48, 52, 55, 60]), (13, [53, 57, 60, 64])]


def chord_at(t): return [c for s, c in CHORDS if s <= t + 1e-6][-1]


def music():
    drums = np.zeros((2, N)); mus = np.zeros((2, N)); kicks = []
    beat = 0.5; s16 = beat / 4
    groove = lambda t: (2.0 <= t < 8.5) or (10.5 <= t < 13.0)
    for i in range(int(DUR / s16)):
        t = i * s16; pos = i % 16
        if groove(t):
            if pos % 4 == 0: add(drums, kick(), t, 1.0); kicks.append(t)
            if pos in (4, 12): add(drums, clap(), t, 0.7)
            if pos % 4 == 2: add(drums, hat(True), t, 0.45, 0.2)
            else: add(drums, hat(), t, 0.25 + 0.1 * (pos % 2 == 0), -0.2)
        elif t < 2.0 and t >= 1.0:  # intro hat build + snare roll
            add(drums, hat(), t, 0.15 + 0.2 * (t - 1), -0.2)
            if t >= 1.5: add(drums, clap(), t, 0.2 + 0.5 * (t - 1.5) * 2)
        elif 13.0 <= t < 14.5 and pos % 2 == 0:
            add(drums, hat(), t, 0.18 * (14.5 - t), 0.1)
    for t in (9.0, 10.0): add(drums, kick(), t, 1.0); kicks.append(t)
    add(drums, kick(), 13.0, 1.1); kicks.append(13.0)
    add(drums, kick(), 0.12, 0.7); kicks.append(0.12)
    # bass: offbeat 8ths in groove, long notes elsewhere
    for i in range(int(DUR / (beat / 2))):
        t = i * beat / 2; root = chord_at(t)[0] - 24 + (12 if chord_at(t)[0] < 50 else 0)
        if groove(t) and i % 2 == 1:
            n = int(0.22 * SR); f = mtof(root)
            x = fft_filter(saw(f, n, (-8, 8)), 0, 700) * 0.5 + np.sin(2 * np.pi * f * tt(n)) * 0.6
            add(mus, x * np.exp(-tt(n) * 6) * np.minimum(1, tt(n) * 300), t, 0.55)
    # chord stabs (groove) and pads (intro / hero / outro)
    stab_pos = (0, 3, 6, 10, 12)
    for i in range(int(DUR / s16)):
        t = i * s16
        if groove(t) and i % 16 in stab_pos:
            n = int(0.24 * SR)
            x = sum(saw(mtof(m + 12), n, (-12, 0, 12)) for m in chord_at(t)) / 4
            x = fft_filter(x, 150, 2600) * np.exp(-tt(n) * 9) * np.minimum(1, tt(n) * 500)
            add(mus, x, t, 0.32, 0.25 * (1 if i % 2 else -1))
    for a, b, g, lp in ((0.0, 2.0, 0.22, 900), (9.0, 10.5, 0.3, 2400), (13.0, 15.0, 0.34, 2000)):
        segs = [(s, c) for s, c in CHORDS if a - 2 < s < b]
        for j, (s, c) in enumerate(segs):
            s0 = max(s, a); e = min(b, segs[j + 1][0] if j + 1 < len(segs) else b)
            if e <= s0: continue
            n = int((e - s0 + 0.6) * SR); t = tt(n)
            x = sum(saw(mtof(m), n, (-10, -3, 4, 11)) for m in c) / 4
            env = np.minimum(1, t / 0.08) * np.where(t > e - s0, np.exp(-(t - (e - s0)) * 8), 1)
            if b == 15.0: env *= np.where(t > 1.2, np.exp(-(t - 1.2) * 3.5), 1)
            add(mus, fft_filter(x, 80, lp) * env, s0, g)
    # arp pluck melody
    for i in range(int(DUR / s16)):
        t = i * s16
        if groove(t) or 9.0 <= t < 10.5 or t < 2.0 and t >= 0.5:
            c = chord_at(t); seq = [c[0] + 12, c[1] + 12, c[2] + 12, c[3] + 12, c[2] + 12, c[1] + 24, c[3] + 12, c[2] + 12]
            if (i % 2 == 0) or t >= 10.5 or 9.0 <= t:
                g = 0.2 if t >= 2 else 0.08 + 0.08 * (t - 0.5)
                add(mus, pluck(seq[i % 8]), t, g, 0.35 * math.sin(i))
    # final melody hit on end card
    for k, m in enumerate((77, 81, 84, 89)): add(mus, pluck(m, 1.5), 13.0 + k * 0.09, 0.22, -0.3 + 0.2 * k)
    # sidechain pump
    sc = np.ones(N)
    for k in kicks:
        i = int(k * SR); n = int(0.3 * SR); seg = 1 - 0.55 * np.exp(-tt(n) / 0.07)
        sc[i:i + n] = np.minimum(sc[i:i + n], seg[:N - i])
    mus *= sc
    mus = np.stack([reverb(mus[0], 1.6, 0.22), reverb(mus[1], 1.7, 0.22)])
    # 3/16 ping-pong delay on the music bus
    d = int(3 * s16 * SR); dl = np.zeros_like(mus)
    dl[1, d:] = mus[0, :-d] * 0.25; dl[0, 2 * d:] = mus[1, :-2 * d] * 0.15
    return drums + mus + dl


def whoosh(dur=0.45, c0=400, c1=5000, peak=0.6):
    n = int(dur * SR); t = tt(n)
    x = sweep_filter(rng.standard_normal(n), c0, c1, 1.2)
    env = np.where(t < peak * dur, (t / (peak * dur)) ** 2, np.exp(-(t - peak * dur) * 18))
    return x * env


def sfx():
    out = np.zeros((2, N))
    def wh(tc, gain=0.9, pan=0.0, up=True):
        x = whoosh(0.5, 300 if up else 4000, 6000 if up else 250)
        add(out, x, tc - 0.3, gain, pan)
    # intro: sun boom + letter thuds + sizzle
    n = int(1.0 * SR); t = tt(n)
    add(out, np.sin(2 * np.pi * np.cumsum(40 + 60 * np.exp(-t * 8)) / SR) * np.exp(-t * 4), 0.05, 0.6)
    add(out, fft_filter(rng.standard_normal(n), 3000) * (0.5 + 0.5 * np.sin(t * 60)) * np.exp(-t * 2) * np.minimum(1, t * 5), 0.2, 0.07)
    for i in range(5):
        n2 = int(0.15 * SR); t2 = tt(n2)
        x = np.sin(2 * np.pi * np.cumsum(180 - 100 * t2 / 0.15) / SR) * np.exp(-t2 * 30) + 0.4 * fft_filter(rng.standard_normal(n2), 1500) * np.exp(-t2 * 60)
        add(out, x, 0.17 + 0.05 * i + 0.05, 0.55, -0.4 + 0.2 * i)
    def pop(t0, f=700, g=0.35, pan=0.0):
        n2 = int(0.09 * SR); t2 = tt(n2)
        add(out, np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * t2 / 0.09)) / SR) * np.exp(-t2 * 45), t0, g, pan)
    for i in range(4): pop(0.44 + i * 0.06, 900 + 100 * i, 0.18, 0.3)
    wh(1.0, 0.8); pop(1.3, 650, 0.3); add(out, whoosh(0.25, 2000, 6000, 0.8), 1.45, 0.4)
    for c, (dx, dy) in WHIPS.items(): wh(c, 0.9, 0.6 * dx)
    for c in (2.0, 3.5, 5.0, 6.5):
        pop(c + 0.05, 520, 0.3, -0.3); pop(c + 0.2, 880, 0.22, -0.2)
    # espresso stream: thin trickle
    n = int(1.35 * SR); t = tt(n)
    tr = fft_filter(rng.standard_normal(n), 1800, 6000) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * t + np.sin(t * 40)))
    add(out, tr * np.minimum(1, t * 10) * np.minimum(1, (1.35 - t) * 6), 2.05, 0.16)
    def bubbles(t0, dur, rate, lo, hi, g):
        r = np.random.default_rng(int(t0 * 100))
        for k in range(int(dur * rate)):
            n2 = int(0.035 * SR); t2 = tt(n2); f = r.uniform(lo, hi)
            add(out, np.sin(2 * np.pi * np.cumsum(f * (1 + 2.5 * t2 / 0.035)) / SR) * np.sin(np.pi * t2 / 0.035),
                t0 + r.uniform(0, dur), g * r.uniform(0.4, 1), r.uniform(-0.5, 0.5))
    bubbles(2.1, 1.2, 14, 500, 1100, 0.07)
    # ice clinks
    for k, ht in enumerate(ICE_HITS):
        n2 = int(0.5 * SR); t2 = tt(n2); r = np.random.default_rng(k)
        x = sum(np.sin(2 * np.pi * f * r.uniform(0.95, 1.05) * t2) * np.exp(-t2 * d) * a
                for f, d, a in ((2150, 14, 1), (3380, 18, 0.7), (5230, 24, 0.5), (7710, 30, 0.35)))
        x += fft_filter(r.standard_normal(n2), 3000) * np.exp(-t2 * 200) * 0.8
        add(out, x, ht, 0.22, r.uniform(-0.6, 0.6))
    # frother / blender whirr
    n = int(1.4 * SR); t = tt(n); f = 70 + 80 * (1 - np.exp(-t * 6))
    ph = 2 * np.pi * np.cumsum(f) / SR
    mot = (np.sign(np.sin(ph)) * 0.3 + np.sin(2 * ph) * 0.4 + np.sin(5 * ph) * 0.2)
    mot = fft_filter(mot, 60, 2500) + 0.4 * fft_filter(rng.standard_normal(n), 800, 4000) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
    add(out, mot * np.minimum(1, t * 8) * np.minimum(1, (1.4 - t) * 5), 5.05, 0.22)
    # creamy pour + glugs
    n = int(1.9 * SR); t = tt(n)
    pr = sweep_filter(rng.standard_normal(n), 500, 900, 1.0) * (0.7 + 0.3 * np.sin(2 * np.pi * 6 * t))
    add(out, pr * np.minimum(1, t * 6) * np.minimum(1, (1.9 - t) * 4), 6.55, 0.35)
    bubbles(6.6, 1.7, 9, 250, 600, 0.16)
    # word slams: clink / bubble pop / hit
    for k, (ts, _, _) in enumerate(WORD_SLAMS):
        n2 = int(0.35 * SR); t2 = tt(n2)
        hit = np.sin(2 * np.pi * np.cumsum(70 + 150 * np.exp(-t2 * 25)) / SR) * np.exp(-t2 * 9)
        hit += fft_filter(rng.standard_normal(n2), 1200) * np.exp(-t2 * 40) * 0.6
        add(out, hit, ts + 0.04, 0.5 + 0.1 * k)
    pop(7.95 + 0.03, 420, 0.35)
    # riser into the hero impact
    n = int(1.0 * SR); t = tt(n)
    ris = sweep_filter(rng.standard_normal(n), 300, 9000, 1.3) * (t / 1.0) ** 2
    ris += np.sin(2 * np.pi * np.cumsum(200 * 6 ** (t / 1.0)) / SR) * (t / 1.0) ** 3 * 0.25
    add(out, ris, 8.0, 0.55)
    # impact
    n = int(2.0 * SR); t = tt(n)
    imp = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 12)) / SR) * np.exp(-t * 2.2)
    imp += fft_filter(rng.standard_normal(n), 100, 5000) * np.exp(-t * 9) * 0.6
    add(out, reverb(imp, 2.0, 0.35), 9.0, 0.85)
    # sparkle / shimmer
    def shimmer(t0, dur, notes, g):
        for k in range(int(dur * 22)):
            m = notes[k % len(notes)] + 12 * (k // len(notes) % 2)
            n2 = int(0.25 * SR); t2 = tt(n2)
            add(out, np.sin(2 * np.pi * mtof(m) * t2) * np.exp(-t2 * 14), t0 + k / 22, g, math.sin(k * 1.7) * 0.7)
    shimmer(9.1, 0.8, [89, 93, 96, 100], 0.07)
    add(out, whoosh(0.3, 1500, 7000, 0.85), 9.18, 0.45); pop(9.42, 760, 0.3)
    add(out, whoosh(0.3, 1500, 7000, 0.85), 10.6, 0.3); pop(10.72, 980, 0.18)
    # price "ding" (bell) + coin twinkles
    for k, m in enumerate((88, 95)):
        n2 = int(1.4 * SR); t2 = tt(n2); f = mtof(m)
        bell = sum(a * np.sin(2 * np.pi * f * r * t2) * np.exp(-t2 * dd)
                   for r, a, dd in ((1, 1, 3), (2.0, 0.5, 5), (2.76, 0.35, 7), (5.4, 0.2, 12)))
        add(out, bell, 11.0 + k * 0.11, 0.3, 0.2 * k)
    shimmer(11.05, 0.45, [96, 100, 103], 0.06)
    pop(11.4, 600, 0.28); add(out, whoosh(0.3, 800, 5000, 0.8), 11.3, 0.3)
    # end card: swell into wipe, logo shimmer, pops
    add(out, whoosh(0.6, 200, 3000, 0.9), 12.55, 0.8)
    shimmer(13.25, 0.7, [77, 81, 84, 89, 93], 0.06)
    pop(13.62, 700, 0.2); pop(13.95, 900, 0.28)
    return out


def master(x):
    x = x / (np.abs(x).max() + 1e-9) * 1.6
    x = np.tanh(x) / np.tanh(1.6)
    fade = np.minimum(1, (DUR - tt(N)) / 0.35)
    x = x * fade * 0.89
    return x


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x.T, -1, 1) * 32767).astype("<i2").tobytes())


# ---------------------------------------------------------------- main
def main():
    src, out = sys.argv[1], sys.argv[2]
    work = os.environ.get("MOTION_WORK") or tempfile.mkdtemp(prefix="motion15_")
    os.makedirs(work, exist_ok=True)
    base = os.path.splitext(out)[0]
    mus, fx = music(), sfx()
    write_wav(base + "-music.wav", master(mus))
    write_wav(work + "/sfx.wav", fx / (np.abs(fx).max() + 1e-9) * 0.9)
    mix = master(mus * 0.55 + fx * 1.0)
    write_wav(work + "/mix.wav", mix)
    print("audio done", flush=True)
    foot = Footage(src, work)
    only = os.environ.get("ONLY")  # comma separated times -> png stills for checks
    if only:
        for s in only.split(","):
            Image.fromarray(render_frame(float(s), foot)).save(f"{work}/still_{s}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", work + "/mix.wav", "-c:v", "libx264", "-preset", "slow",
                          "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                          "-af", "loudnorm=I=-14:TP=-1:LRA=9", "-ar", "48000", "-movflags", "+faststart", "-shortest", out],
                         stdin=subprocess.PIPE)
    for i in range(NF):
        p.stdin.write(render_frame(i / FPS, foot).tobytes())
        if i % 30 == 0: print(f"frame {i}/{NF}", flush=True)
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    main()
