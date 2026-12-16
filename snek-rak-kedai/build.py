"""Generate the HyperFrames project (index.html + compositions/) from one edit list.

Edit the EDL below, then:  python3 build.py && npx hyperframes check
Times are seconds on the film's clock unless noted.
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
W, H = 1080, 1920

# ---------------------------------------------------------------- EDL (picture)
# id, footage file, film start, source in, duration, punch-in at (film time) or None
SHOTS = [
    ("s01", "popcorn-caramel",          0.0,  0.3, 2.4, None),   # HOOK: botol gergasi
    ("s02", "popcorn-coklat",           2.4,  4.0, 1.8, None),
    ("s03", "kedai-cookie-popiah-tart", 4.2,  1.3, 2.3, None),   # "Sedap gini, tengok yang kecil"
    ("s04", "kedai-cookie-popiah-tart", 6.5,  8.0, 3.0, 7.08),   # "Yang BESAR lah!" XXL
    ("s05", "cookie-dekat",             9.5,  2.5, 1.5, None),
    ("s06", "kedai-cookie-popiah-tart", 11.0, 18.3, 1.0, None),  # "Ini apa nama?"
    ("s07", "kedai-cookie-popiah-tart", 12.0, 21.8, 1.5, 12.1),  # "Simpul!"
    ("s08", "banana-telur-seaweed",     13.5, 2.0, 2.0, None),
    ("s09", "banana-caramel",           15.5, 0.5, 1.6, None),
    ("s10", "banana-telur-seaweed",     17.1, 10.0, 1.8, None),
    ("s11", "tempe-chips",              18.9, 1.0, 1.8, None),
    ("s12", "kerepek-pisang",           20.7, 2.5, 1.8, None),
    ("s13", "rempeyek",                 22.5, 1.8, 1.8, None),
    ("s14", "popia-rak",                24.3, 3.0, 1.8, None),
    ("s15", "sambal-b",                 26.1, 0.3, 2.0, None),
    ("s16", "popcorn-coklat",           28.1, 7.6, 3.6, None),   # end card
]
TOTAL = 31.7

# ---------------------------------------------------------------- live voice (from clip 1)
# id, file, film start, offset into file, duration
VOICE = [
    ("v-sedap-gini", "sedap-gini", 4.20, 0.00, 2.35),
    ("v-yang",       "yang",       6.55, 0.00, 0.43),
    ("v-besar-lah",  "besar-lah",  6.98, 0.00, 1.36),
    ("v-sedap",      "ini-sedap",  8.65, 1.05, 1.45),
    ("v-apa-nama",   "apa-nama",   11.10, 0.00, 0.90),
    ("v-simpul",     "simpul",     12.05, 0.00, 1.05),
]

# captions for the live voice: start, end, html (one <b> = highlighted word)
CAPTIONS = [
    (4.28, 5.72, "Sedap <b>gini!</b>"),
    (5.76, 6.52, "Tengok yang kecil"),
    (6.58, 8.40, "Yang <b>BESAR</b> lah!"),
    (8.80, 9.50, "<b>Sedap!</b>"),
    (11.10, 12.00, "Ini apa nama?"),
    (12.08, 13.45, "<b>SIMPUL!</b>"),
]

# product labels: start, end, number, name, sub
LABELS = [
    (2.4,  4.2,  "01", "Big Bottle Popcorn", "Caramel &amp; Coklat"),
    (4.2,  11.0, "02", "Dubai Chewy Cookie", "Pistachio Kunafa"),
    (11.0, 13.5, "03", "Popiah Simpul", "Abah Bob"),
    (13.5, 15.5, "04", "Banana Chips", "Salted Egg"),
    (15.5, 17.1, "05", "Banana Chips", "Golden Salted Caramel"),
    (17.1, 18.9, "06", "Seaweed Chips", "Rumpai Laut"),
    (18.9, 20.7, "07", "Tempe Chips", "Soybean"),
    (20.7, 22.5, "08", "Kerepek Pisang", "Pisang Tanduk"),
    (22.5, 24.3, "09", "Rempeyek", "Rangup berkacang"),
    (24.3, 26.1, "10", "Popia Nestum", "Horlicks"),
    (26.1, 28.1, "BONUS", "Sambal Padang", "Untuk geng pedas"),
]

# ---------------------------------------------------------------- sound
# id, file, film start, volume, media-start, duration(None = whole file)
cuts_whoosh = [2.4, 4.2, 11.0, 13.5, 17.1, 20.7, 24.3, 26.1]
SFX = [("sfx-hook", "impact-bass-1", 0.0, 0.45, 0, None)]
for i, c in enumerate(cuts_whoosh):
    # whoosh onset is 0.123 s into the file: land it a frame after the cut
    SFX.append((f"sfx-wh{i+1}", "whoosh" if i % 2 == 0 else "whoosh-short", round(c - 0.09, 3), 0.45, 0, None))
for i, (s, *_r) in enumerate(LABELS):
    # badge lands at s+0.15; pop onset 0.116 s into the file
    SFX.append((f"sfx-pop{i+1}", "pop", round(s + 0.067, 3), 0.6, 0, None))
SFX += [
    ("sfx-chip", "click-soft", 1.27, 0.7, 0, None),
    ("sfx-besar", "impact-bass-1", 7.06, 0.3, 0, None),
    ("sfx-riser", "riser", 26.13, 0.5, 1.5, 2.0),   # riser peak (3.47 s) lands on the end card
    ("sfx-end", "impact-bass-1", 28.08, 0.4, 0, None),
    ("sfx-cta", "sparkle", 29.35, 0.5, 0, None),
]

VOICE_WINDOWS = [(4.1, 13.3)]  # duck music under the live voice


def music_tag():
    pts = [{"t": 0, "v": 1}]
    for a, b in VOICE_WINDOWS:
        pts += [{"t": a - 0.3, "v": 1}, {"t": a, "v": 0.5}, {"t": b, "v": 0.5}, {"t": b + 0.4, "v": 1}]
    pts += [{"t": TOTAL - 1.2, "v": 1}, {"t": TOTAL, "v": 0}]
    auto = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": pts}]})
    return (f'      <audio id="music" class="clip" src="assets/music/bgm.wav" data-start="0" '
            f'data-duration="{TOTAL}" data-track-index="5" data-volume="0.75" '
            f"data-automation='{auto}'></audio>")


# ---------------------------------------------------------------- index.html
def build_index():
    vids, auds = [], []
    for z, (sid, src, start, mi, dur, _p) in enumerate(SHOTS):
        vids.append(f'''      <div id="{sid}-wrap" class="shot" style="z-index:{z+1}">
        <video id="{sid}" class="clip" src="assets/footage/{src}.mp4" data-start="{start}" data-duration="{dur}" data-media-start="{mi}" data-track-index="0" muted playsinline></video>
      </div>''')
    for vid, f, start, off, dur in VOICE:
        auds.append(f'      <audio id="{vid}" class="clip" src="assets/voice/{f}.wav" data-start="{start}" data-duration="{dur}" data-media-start="{off}" data-track-index="4" data-volume="1"></audio>')
    lane = {}
    for sid, f, start, vol, ms, dur in sorted(SFX, key=lambda s: s[2]):
        d = dur if dur else {"impact-bass-1": 2.1, "whoosh": 0.57, "whoosh-short": 0.57, "pop": 0.72,
                             "sparkle": 1.8, "click-soft": 0.4}[f]
        # lowest SFX lane (6+) free at this time
        tr = 6
        while lane.get(tr, -1) > start:
            tr += 1
        lane[tr] = start + d
        auds.append(f'      <audio id="{sid}" class="clip" src="assets/sfx/{f}.mp3" data-start="{start}" data-duration="{round(d,3)}" data-media-start="{ms}" data-track-index="{tr}" data-volume="{vol}"></audio>')

    # punch-ins and settle-ins on each shot's wrapper
    js = []
    for sid, src, start, mi, dur, punch in SHOTS:
        if sid in ("s01", "s16"):
            continue  # own moves below
        settle = min(0.4, (punch - start - 0.02) if punch else 0.4)
        js.append(f'tl.fromTo("#{sid}-wrap", {{scale: 1.07}}, {{scale: 1, duration: {round(settle,3)}, ease: "expo.out"}}, {start});')
        if punch:
            js.append(f'tl.fromTo("#{sid}-wrap", {{scale: 1}}, {{scale: 1.16, duration: 0.12, ease: "power3.out", immediateRender: false}}, {punch});')
            js.append(f'tl.to("#{sid}-wrap", {{scale: 1.1, duration: 0.6, ease: "power2.out"}}, {punch + 0.12});')
    # hook: slam the first shot in already-zoomed so frame 0 is not static
    js.append('tl.fromTo("#s01-wrap", {scale: 1.22, rotation: -1.5}, {scale: 1, rotation: 0, duration: 0.5, ease: "expo.out", immediateRender: true}, 0);')
    # end: slow push behind the end card is the world moving while the type holds
    js.append('tl.fromTo("#s16-wrap", {scale: 1.05}, {scale: 1.14, duration: 3.6, ease: "none"}, 28.1);')

    scenes = [
        ("hook", 0, 2.4),
        ("labels", 2.4, 28.1 - 2.4),
        ("captions", 4.2, 13.5 - 4.2),
        ("endcard", 28.1, TOTAL - 28.1),
    ]
    hosts = []
    for i, (cid, s, d) in enumerate(scenes):
        kind = "captions" if cid == "captions" else "graphics"
        tr = 1 if cid in ("hook", "labels", "endcard") else 2
        hosts.append(f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{s}" data-duration="{round(d,3)}" data-track-index="{tr}" data-track-kind="{kind}" data-width="{W}" data-height="{H}" style="z-index:{100+i}"></div>')

    html = f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      .shot {{ position: absolute; inset: 0; transform-origin: 50% 45%; }}
      .shot video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      <!-- picture: generated by build.py from SHOTS -->
{chr(10).join(vids)}

      <!-- graphics -->
{chr(10).join(hosts)}

      <!-- sound -->
{music_tag()}
{chr(10).join(auds)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {(chr(10) + "      ").join(js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    (ROOT / "index.html").write_text(html)


# ---------------------------------------------------------------- shared look
BASE_CSS = """
      #root { position: absolute; inset: 0; font-family: 'Poppins', sans-serif; }
      .yellow { color: #FFD100; }
"""


def scene(cid, css, body, js):
    return f'''<template>
  <style>{BASE_CSS}{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
'''


def build_hook():
    css = """
      #hk-top { position: absolute; top: 300px; left: 0; width: 1080px; display: flex; flex-direction: column; align-items: center; gap: 14px; }
      #hk-l1 { font-weight: 800; font-size: 46px; color: #fff; background: #111; padding: 10px 30px; border-radius: 60px; }
      #hk-l2 { font-family: 'Archivo Black', sans-serif; font-size: 76px; line-height: 1; color: #FFD100;
               -webkit-text-stroke: 10px #111; paint-order: stroke fill; letter-spacing: -1px; }
      #hk-l3 { font-family: 'Archivo Black', sans-serif; font-size: 150px; line-height: 1; color: #fff;
               background: #E1251B; padding: 4px 40px 14px; border-radius: 18px; box-shadow: 0 14px 0 #111; }
      #hk-chip { position: absolute; top: 1110px; left: 120px; width: 660px; display: flex; justify-content: center; }
      #hk-chip span { font-weight: 800; font-size: 46px; color: #111; background: #FFD100; padding: 14px 40px;
               border-radius: 70px; box-shadow: 0 8px 0 #111; }
"""
    body = """    <div id="hk-top">
      <div id="hk-l1">Jangan singgah rak ni...</div>
      <div id="hk-l2">KALAU TENGAH</div>
      <div id="hk-l3">DIET!</div>
    </div>
    <div id="hk-chip"><span id="hk-chip-t">10 snek bahaya ni &#8595;</span></div>"""
    js = """    // frame 0 already reads: lines start visible and slam down to size
    tl.fromTo("#hk-l1", {scale: 1.3, opacity: 1}, {scale: 1, duration: 0.35, ease: "expo.out", immediateRender: true}, 0);
    tl.fromTo("#hk-l2", {scale: 1.45, opacity: 1}, {scale: 1, duration: 0.4, ease: "expo.out", immediateRender: true}, 0.04);
    tl.fromTo("#hk-l3", {scale: 1.25, rotation: -6, opacity: 1}, {scale: 1, rotation: -3, duration: 0.45, ease: "back.out(1.6)", immediateRender: true}, 0.1);
    tl.fromTo("#hk-chip-t", {scale: 0, opacity: 0}, {scale: 1, opacity: 1, duration: 0.35, ease: "back.out(1.8)"}, 0.5);
    // exit with the cut: blur out
    tl.to(["#hk-top", "#hk-chip"], {opacity: 0, filter: "blur(10px)", duration: 0.15, ease: "power3.in"}, 2.22);"""
    (ROOT / "compositions/hook.html").write_text(scene("hook", css, body, js))


def build_labels():
    off = LABELS[0][0]
    css = """
      .lb { position: absolute; left: 124px; top: 1020px; width: 650px; display: flex; align-items: center; gap: 22px; }
      .lb-num { flex: none; min-width: 128px; height: 128px; padding: 0 16px; display: flex; align-items: center; justify-content: center;
                background: #FFD100; border-radius: 26px; box-shadow: 0 10px 0 #111; transform: rotate(-5deg);
                font-family: 'Archivo Black', sans-serif; font-size: 64px; color: #E1251B; -webkit-text-stroke: 3px #111; paint-order: stroke fill; }
      .lb-num.bonus { font-size: 36px; color: #fff; background: #E1251B; }
      .lb-card { background: #fff; border-radius: 22px; padding: 14px 24px 16px; box-shadow: 0 10px 0 #111; max-width: 490px; }
      .lb-name { font-family: 'Archivo Black', sans-serif; font-size: 42px; line-height: 1.04; color: #111; }
      .lb-sub { font-weight: 700; font-size: 28px; color: #E1251B; margin-top: 4px; }
"""
    body, js = [], []
    for i, (s, e, num, name, sub) in enumerate(LABELS):
        ls, ld = round(s - off, 3), round(e - s, 3)
        k = f"lb{i+1}"
        bonus = " bonus" if not num.isdigit() else ""
        body.append(f'''    <div id="{k}" class="clip lb" data-start="{ls}" data-duration="{ld}">
      <div id="{k}-num" class="lb-num{bonus}">{num}</div>
      <div id="{k}-card" class="lb-card"><div id="{k}-name" class="lb-name">{name}</div><div id="{k}-sub" class="lb-sub">{sub}</div></div>
    </div>''')
        js.append(f'''    tl.fromTo("#{k}-num", {{scale: 0, rotation: -40}}, {{scale: 1, rotation: -5, duration: 0.4, ease: "back.out(1.7)"}}, {ls + 0.02});
    tl.fromTo("#{k}-card", {{clipPath: "inset(0 100% 0 0 round 22px)"}}, {{clipPath: "inset(0 0% 0 0 round 22px)", duration: 0.32, ease: "expo.out"}}, {ls + 0.12});
    tl.fromTo("#{k}-name", {{opacity: 0, filter: "blur(6px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.16, ease: "power3.out"}}, {ls + 0.18});
    tl.fromTo("#{k}-sub", {{opacity: 0, filter: "blur(6px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.16, ease: "power3.out"}}, {ls + 0.26});
    tl.to(["#{k}-num", "#{k}-card"], {{opacity: 0, filter: "blur(8px)", duration: 0.14, ease: "power3.in"}}, {round(ls + ld - 0.17, 3)});''')
    (ROOT / "compositions/labels.html").write_text(scene("labels", css, "\n".join(body), "\n".join(js)))


def build_captions():
    off = 4.2
    css = """
      .cp { position: absolute; top: 640px; left: 124px; width: 760px; text-align: center;
            font-family: 'Archivo Black', sans-serif; font-size: 84px; line-height: 1.05; color: #fff;
            -webkit-text-stroke: 12px #111; paint-order: stroke fill; }
      .cp .w { display: inline-block; margin: 0 10px; }
      .cp .hi { color: #FFD100; }
"""
    body, js = [], []
    for i, (s, e, text) in enumerate(CAPTIONS):
        k = f"cp{i+1}"
        words, hi = [], False
        for tok in text.replace("<b>", " <b> ").replace("</b>", " </b> ").split():
            if tok == "<b>":
                hi = True; continue
            if tok == "</b>":
                hi = False; continue
            words.append((tok, hi))
        spans = "".join(f'<span id="{k}-w{j}" class="w{" hi" if h else ""}">{w}</span>' for j, (w, h) in enumerate(words))
        ls, ld = round(s - off, 3), round(e - s, 3)
        body.append(f'    <div id="{k}" class="clip cp" data-start="{ls}" data-duration="{ld}">{spans}</div>')
        for j in range(len(words)):
            js.append(f'    tl.fromTo("#{k}-w{j}", {{scale: 0.55, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.22, ease: "back.out(2)"}}, {round(ls + j*0.08, 3)});')
    (ROOT / "compositions/captions.html").write_text(scene("captions", css, "\n".join(body), "\n".join(js)))


def build_endcard():
    css = """
      #ec-dim { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0.75) 0%, rgba(0,0,0,0.35) 55%, rgba(0,0,0,0.7) 100%); }
      #ec-t { position: absolute; top: 330px; left: 0; width: 1080px; display: flex; flex-direction: column; align-items: center; gap: 10px; }
      #ec-l1 { font-family: 'Archivo Black', sans-serif; font-size: 96px; line-height: 1; color: #fff; -webkit-text-stroke: 10px #111; paint-order: stroke fill; }
      #ec-l2 { font-family: 'Archivo Black', sans-serif; font-size: 62px; line-height: 1; color: #111; background: #FFD100;
               padding: 10px 34px 18px; border-radius: 18px; box-shadow: 0 12px 0 #111; transform: rotate(-2deg); }
      #ec-grid { position: absolute; top: 700px; left: 130px; width: 640px; display: flex; flex-wrap: wrap; gap: 14px; justify-content: center; }
      .ec-n { width: 112px; height: 100px; border-radius: 20px; background: #fff; box-shadow: 0 8px 0 #111;
              display: flex; align-items: center; justify-content: center;
              font-family: 'Archivo Black', sans-serif; font-size: 50px; color: #E1251B; }
      #ec-cta { position: absolute; top: 1010px; left: 120px; width: 660px; display: flex; justify-content: center; }
      #ec-cta span { font-weight: 800; font-size: 44px; color: #fff; background: #E1251B; padding: 14px 44px; border-radius: 70px; box-shadow: 0 8px 0 #111; }
"""
    nums = "".join(f'<div id="ec-n{i}" class="ec-n">{i:02d}</div>' for i in range(1, 11))
    body = f"""    <div id="ec-dim"></div>
    <div id="ec-t"><div id="ec-l1">MANA SATU</div><div id="ec-l2">KORANG NAK TRY?</div></div>
    <div id="ec-grid">{nums}</div>
    <div id="ec-cta"><span id="ec-cta-t">Komen nombor dia &#8595;</span></div>"""
    js = """    tl.fromTo("#ec-dim", {opacity: 0}, {opacity: 1, duration: 0.3, ease: "power2.out"}, 0);
    tl.fromTo("#ec-l1", {scale: 1.6, opacity: 0}, {scale: 1, opacity: 1, duration: 0.4, ease: "expo.out"}, 0.0);
    tl.fromTo("#ec-l2", {scale: 0.4, opacity: 0, rotation: -12}, {scale: 1, opacity: 1, rotation: -2, duration: 0.45, ease: "back.out(1.7)"}, 0.18);
    for (let i = 1; i <= 10; i++) {
      tl.fromTo("#ec-n" + i, {y: 60, opacity: 0}, {y: 0, opacity: 1, duration: 0.35, ease: "back.out(1.6)"}, 0.45 + i * 0.06);
    }
    tl.fromTo("#ec-cta-t", {scale: 0, opacity: 0}, {scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.8)"}, 1.25);"""
    (ROOT / "compositions/endcard.html").write_text(scene("endcard", css, body, js))


if __name__ == "__main__":
    (ROOT / "compositions").mkdir(exist_ok=True)
    build_index(); build_hook(); build_labels(); build_captions(); build_endcard()
    print("built", TOTAL, "s,", len(SHOTS), "shots,", len(SFX), "sfx")
