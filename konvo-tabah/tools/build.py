#!/usr/bin/env python3
"""Generate index.html (HyperFrames composition) for the Tabah Sazwan Othman convocation edit.

Edit list (EDL) lives here so timings stay easy to tweak.  Run:  python3 tools/build.py
then tools/build.sh applies the colour grade through `hyperframes media-treatment`.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30

# ---------------------------------------------------------------------------
# SHOTS: (id, clip, media_start, t_start, t_end, opts)
#   opts: audio=volume (keeps clip sound), rate=playback rate,
#         push=(scale_from, scale_to), origin="x% y%", whip_in="left|right|up"
# ---------------------------------------------------------------------------
SHOTS = [
    # 1. HOOK – Tabah, interview: "Tidak pernah saya bayangkan sama sekali"
    ("hook", "c5339", 0.00, 0.00, 2.20, dict(audio=1.6, push=(1.75, 1.95), origin="60% 17%")),
    # 2. teaser freeze card is an image scene (see CARDS)
    # 3. PREP – getting ready
    ("prep1", "c5233", 0.40, 4.60, 5.90, dict(audio=0.25, rate=0.75, push=(1.12, 1.22), origin="45% 22%", whip_in="right")),
    ("prep2", "c5233", 4.50, 5.90, 7.00, dict(audio=0.25, rate=0.75, push=(1.45, 1.55), origin="50% 45%")),
    ("prep3", "c5234", 1.00, 7.00, 8.20, dict(audio=0.25, rate=0.75, push=(1.25, 1.15), origin="55% 30%")),
    ("prep4", "c5233", 12.0, 8.20, 9.40, dict(audio=0.25, rate=0.75, push=(1.10, 1.20), origin="40% 30%")),
    ("prep5", "c5342", 1.50, 9.40, 10.80, dict(audio=0.25, push=(1.30, 1.40), origin="50% 35%")),
    # 4. THE HALL
    ("hall1", "c5250", 1.00, 10.80, 12.20, dict(audio=0.35, push=(1.05, 1.15), origin="60% 50%", whip_in="up")),
    ("hall2", "c5250", 44.0, 12.20, 13.40, dict(audio=0.35, rate=0.8, push=(1.15, 1.08), origin="50% 60%")),
    ("hall3", "c5265", 12.0, 13.40, 14.60, dict(audio=0.6, push=(1.25, 1.35), origin="50% 60%")),
    ("hall4", "c5265", 50.0, 14.60, 15.70, dict(audio=0.6, push=(1.35, 1.25), origin="40% 70%")),
    # 5. DECLARATION – audio runs under three pictures (separate <audio>)
    ("decl1", "c5267", 23.40, 15.70, 18.70, dict(push=(1.10, 1.25), origin="30% 30%", whip_in="right")),
    ("decl2", "c5269", 146.0, 18.70, 20.70, dict(push=(1.05, 1.12), origin="50% 50%")),
    ("decl3", "c5250", 92.0, 20.70, 22.75, dict(push=(1.10, 1.25), origin="50% 45%")),
    # 6. THE ANNOUNCEMENT – "Seterusnya, penerima kedua ialah Tabah Sazwan bin Othman"
    ("ann1", "c5294", 12.50, 22.75, 25.83, dict(audio=1.5, push=(1.05, 1.30), origin="35% 30%", whip_in="left")),
    ("ann2", "c5294", 15.58, 25.83, 27.40, dict(audio=1.5, push=(1.55, 1.65), origin="30% 30%")),
    # "Beliau telah berjaya menamatkan pengajian Doktor Falsafah" (separate <audio>)
    ("grad1", "c5294", 56.0, 27.40, 29.00, dict(push=(1.30, 1.45), origin="72% 40%")),
    ("grad2", "c5294", 60.0, 29.00, 30.65, dict(push=(1.35, 1.55), origin="45% 52%")),
    # 7. PAYOFF freeze card (image scene, 30.65-33.65)
    # 8. WISDOM – Pro-Canselor: "Setinggi mana pun kita terbang ..."
    ("wis1", "c5290", 96.0, 33.65, 35.00, dict(push=(1.25, 1.35), origin="45% 35%", whip_in="up")),
    ("wis2", "c5267", 51.0, 35.00, 36.45, dict(rate=0.8, push=(1.30, 1.40), origin="50% 45%")),
    ("wis3", "c5267", 69.0, 36.45, 39.35, dict(rate=0.8, push=(1.30, 1.42), origin="40% 40%")),
    ("wis4", "c5290", 19.0, 39.35, 41.95, dict(push=(1.35, 1.48), origin="45% 40%")),
    ("wis5", "c5267", 56.0, 41.95, 43.60, dict(rate=0.8, push=(1.30, 1.40), origin="50% 45%")),
    ("wis6", "c5267", 63.0, 43.60, 45.15, dict(rate=0.8, push=(1.35, 1.45), origin="40% 40%")),
    # 9. AFTER – photos and media
    ("aft1", "c5367", 0.50, 45.15, 46.45, dict(audio=0.3, push=(1.10, 1.20), origin="50% 50%", whip_in="right")),
    ("aft2", "c5368", 1.00, 46.45, 47.65, dict(audio=0.3, push=(1.20, 1.10), origin="50% 45%")),
    ("aft3", "c5370", 4.00, 47.65, 48.95, dict(audio=0.3, push=(1.15, 1.25), origin="45% 40%")),
    ("aft4", "c5371", 7.00, 48.95, 50.15, dict(audio=0.3, push=(1.25, 1.35), origin="35% 45%")),
    # 10. CLOSER – "Ini adalah satu pengiktirafan."
    ("close", "c5339", 12.10, 50.15, 52.50, dict(audio=1.6, push=(1.70, 1.90), origin="58% 18%", whip_in="left")),
    # 11. END CARD background
    ("end", "c5342", 4.00, 52.50, 57.00, dict(rate=0.6, push=(1.35, 1.50), origin="50% 30%")),
]

# Detached speech (J/L cuts): (id, clip, media_start, media_end, t_start, volume)
SPEECH = [
    ("sp-decl", "c5267", 23.40, 30.45, 15.70, 1.5),
    ("sp-grad", "c5294", 28.20, 31.45, 27.40, 1.5),
    ("sp-w1", "c5290", 72.10, 74.70, 33.65, 1.6),
    ("sp-w2", "c5290", 75.20, 78.10, 36.45, 1.6),
    ("sp-w3", "c5290", 78.60, 80.90, 39.55, 1.6),
    ("sp-w4", "c5290", 81.80, 84.90, 42.05, 1.6),
]

# Sound effects: (id, file, t_start, media_start, duration, volume)
SFX = [
    ("fx-hit1", "impact-bass-1", 2.23, 0.0, 2.0, 0.9),
    ("fx-wh1", "whoosh-cinematic", 3.20, 1.0, 2.6, 0.55),
    ("fx-wh2", "whoosh", 10.62, 0.0, 0.57, 0.6),
    ("fx-wh3", "whoosh-short", 15.52, 0.0, 0.57, 0.6),
    ("fx-hit2", "impact-bass-2", 22.08, 0.0, 2.4, 0.8),
    ("fx-wh4", "whoosh", 22.60, 0.0, 0.57, 0.5),
    ("fx-rise", "riser", 22.80, 1.15, 3.06, 0.45),
    ("fx-hit3", "impact-bass-1", 25.86, 0.0, 2.0, 0.85),
    ("fx-hit4", "impact-bass-2", 30.68, 0.0, 2.4, 0.9),
    ("fx-spk1", "sparkle", 30.75, 0.0, 1.8, 0.5),
    ("fx-wh5", "whoosh-cinematic", 32.25, 1.0, 2.6, 0.45),
    ("fx-wh6", "whoosh", 45.00, 0.0, 0.57, 0.55),
    ("fx-wh7", "whoosh-short", 50.00, 0.0, 0.57, 0.55),
    ("fx-spk2", "sparkle", 52.55, 0.0, 1.8, 0.45),
]

# Captions for speech: (t_start, t_end, html)
CAPTIONS = [
    (0.05, 1.15, 'Tidak pernah saya <b>bayangkan</b>'),
    (1.15, 2.20, '<b>sama sekali…</b>'),
    (21.0 - 5.3 + 0.0, 17.9, 'Dengan ini saya <b>mengisytiharkan</b>'),
    (17.9, 20.0, 'Majlis Konvokesyen UPTM'),
    (20.0, 22.75, 'kali keempat <b>dibuka.</b>'),
    (22.8, 24.4, 'Seterusnya, penerima kedua ialah'),
    (24.4, 27.40, '<b>Tabah Sazwan bin Othman</b>'),
    (27.45, 29.0, 'Beliau telah <b>berjaya</b>'),
    (29.0, 30.65, 'menamatkan pengajian <b>Doktor Falsafah</b>'),
    (33.70, 36.30, 'Setinggi mana pun kita <b>terbang</b>'),
    (36.45, 39.40, 'di langit yang <b>biru</b>,<br>yang kini makin membiru'),
    (39.55, 41.95, 'jangan sekali-kali kita <b>lupa</b>'),
    (42.05, 45.15, '<b>rumput menghijau</b><br>tempat kita mula berpijak'),
    (50.20, 52.50, 'Ini adalah satu <b>pengiktirafan.</b>'),
]

WHIP_CUTS = {s[0]: s[5].get("whip_in") for s in SHOTS if s[5].get("whip_in")}


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def shot_html(i, s):
    sid, clip, ms, t0, t1, o = s
    dur = t1 - t0
    rate = o.get("rate", 1.0)
    audio = o.get("audio")
    attrs = [
        f'id="v-{sid}"', 'class="clip footage"', f'src="assets/footage/{clip}.mp4"',
        f'data-start="{fmt(t0)}"', f'data-duration="{fmt(dur)}"', f'data-media-start="{fmt(ms)}"',
        'data-track-index="0"', "playsinline",
    ]
    if rate != 1.0:
        attrs.append(f'data-playback-rate="{rate}"')
    if audio:
        attrs += ['data-has-audio="true"', f'data-volume="{audio}"', 'data-fade-in="0.06"', 'data-fade-out="0.06"']
    else:
        attrs.append("muted")
    return (f'      <div class="shot" id="w-{sid}" style="z-index:{10 + i}">\n'
            f'        <video {" ".join(attrs)}></video>\n      </div>')


def sfx_lanes():
    ends, out = [], []
    for a, f, t, ms, d, v in SFX:
        for i, e in enumerate(ends):
            if e <= t:
                ends[i] = t + d; out.append(3 + i); break
        else:
            ends.append(t + d); out.append(3 + len(ends) - 1)
    return out


def main():
    shots = "\n".join(shot_html(i, s) for i, s in enumerate(SHOTS))
    speech = "\n".join(
        f'      <audio id="{a}" src="assets/footage/{c}.mp4" data-start="{fmt(t)}" data-duration="{fmt(me - ms)}" '
        f'data-media-start="{fmt(ms)}" data-volume="{v}" data-fade-in="0.05" data-fade-out="0.08" data-track-index="2"></audio>'
        for a, c, ms, me, t, v in SPEECH)
    sfx = "\n".join(
        f'      <audio id="{a}" src="assets/sfx/{f}.mp3" data-start="{fmt(t)}" data-duration="{fmt(d)}" '
        f'data-media-start="{fmt(ms)}" data-volume="{v}" data-track-index="{lane}"></audio>'
        for (a, f, t, ms, d, v), lane in zip(SFX, sfx_lanes()))
    caps = "\n".join(
        f'        <div id="cap{i}" class="clip cap" data-start="{fmt(a)}" data-duration="{fmt(b - a)}" data-track-index="9">'
        f'<span class="cap-in">{t}</span></div>'
        for i, (a, b, t) in enumerate(CAPTIONS))

    # ---------------- GSAP timeline --------------------------------------
    js = []
    for s in SHOTS:
        sid, clip, ms, t0, t1, o = s
        p0, p1 = o.get("push", (1.0, 1.06))
        org = o.get("origin", "50% 50%")
        js.append(f'tl.fromTo("#w-{sid}", {{scale:{p0}, x:0, y:0, transformOrigin:"{org}"}}, '
                  f'{{scale:{p1}, duration:{fmt(t1 - t0)}, ease:"sine.inOut"}}, {fmt(t0)});')
        w = o.get("whip_in")
        if w:
            dx, dy = {"left": (-420, 0), "right": (420, 0), "up": (0, 520)}[w]
            js.append(f'tl.fromTo("#w-{sid}", {{x:{dx}, y:{dy}}}, {{x:0, y:0, duration:0.22, ease:"power3.out", immediateRender:false}}, {fmt(t0)});')
    js.append(TEXT_JS)
    timeline = "\n      ".join(js)

    html = TEMPLATE.format(W=W, H=H, shots=shots, speech=speech, sfx=sfx, caps=caps, timeline=timeline)
    (ROOT / "index.html").write_text(html)
    print("wrote index.html", len(SHOTS), "shots", len(SPEECH), "speech", len(SFX), "sfx", len(CAPTIONS), "captions")


TEXT_JS = r"""
      // ---- flashes on the big cuts ----
      [["#fl1", 2.20], ["#fl2", 22.75], ["#fl3", 30.65], ["#fl4", 52.50]].forEach(([id, t]) => {
        tl.fromTo(id, {opacity: 0}, {opacity: 0.95, duration: 0.05, ease: "power4.in"}, t - 0.05);
        tl.to(id, {opacity: 0, duration: 0.35, ease: "power2.out"}, t + 0.02);
      });
      // ---- teaser card (2.20 - 4.60) ----
      tl.fromTo("#t1-bg", {scale: 1.15}, {scale: 1.25, duration: 2.4, ease: "none"}, 2.2);
      tl.fromTo("#t1-photo", {scale: 1.25, rotation: -6, y: 60, opacity: 0}, {scale: 1, rotation: -3, y: 0, opacity: 1, duration: 0.45, ease: "back.out(1.6)"}, 2.2);
      tl.to("#t1-photo", {scale: 1.05, rotation: -2, duration: 1.9, ease: "sine.inOut"}, 2.65);
      tl.fromTo("#t1-kicker", {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: 0.35, ease: "power3.out"}, 2.45);
      tl.fromTo("#t1-name", {opacity: 0, scale: 1.25, y: 30}, {opacity: 1, scale: 1, y: 0, duration: 0.6, ease: "power4.out"}, 2.6);
      tl.fromTo("#t1-rule", {scaleX: 0}, {scaleX: 1, duration: 0.5, ease: "power3.out"}, 2.9);
      tl.to("#t1-wrap", {opacity: 0, y: -40, duration: 0.25, ease: "power2.in"}, 4.32);
      // ---- hall kicker (10.80 - 14.60) ----
      tl.fromTo("#k1-a", {opacity: 0, y: 24}, {opacity: 1, y: 0, duration: 0.45, ease: "power3.out"}, 11.0);
      tl.fromTo("#k1-b", {opacity: 0, scale: 1.3}, {opacity: 1, scale: 1, duration: 0.7, ease: "power4.out"}, 11.15);
      tl.fromTo("#k1-c", {opacity: 0, y: 16}, {opacity: 1, y: 0, duration: 0.4, ease: "power3.out"}, 11.45);
      tl.to("#k1-wrap", {opacity: 0, duration: 0.3, ease: "power2.in"}, 14.25);
      // ---- name lower third (25.83 - 30.65) ----
      tl.fromTo("#lt-bar", {scaleY: 0}, {scaleY: 1, duration: 0.3, ease: "power3.out"}, 25.83);
      tl.fromTo("#lt-name", {opacity: 0, x: -60}, {opacity: 1, x: 0, duration: 0.45, ease: "power4.out"}, 25.9);
      tl.fromTo("#lt-role", {opacity: 0, x: -40}, {opacity: 1, x: 0, duration: 0.45, ease: "power3.out"}, 26.1);
      tl.to("#lt-wrap", {opacity: 0, x: -40, duration: 0.3, ease: "power2.in"}, 28.65);
      // ---- payoff card (30.65 - 33.65) ----
      tl.fromTo("#p1-bg", {scale: 1.2}, {scale: 1.32, duration: 3.0, ease: "none"}, 30.65);
      tl.fromTo("#p1-photo", {scale: 1.4, rotation: 4, opacity: 0}, {scale: 1, rotation: 2, opacity: 1, duration: 0.5, ease: "back.out(1.4)"}, 30.65);
      tl.to("#p1-photo", {scale: 1.06, rotation: 1, duration: 2.5, ease: "sine.inOut"}, 31.15);
      tl.fromTo("#p1-top", {opacity: 0, y: -30}, {opacity: 1, y: 0, duration: 0.4, ease: "power3.out"}, 30.85);
      tl.fromTo("#p1-big", {opacity: 0, scale: 1.6}, {opacity: 1, scale: 1, duration: 0.5, ease: "power4.out"}, 31.0);
      tl.fromTo("#p1-sub", {opacity: 0, y: 20}, {opacity: 1, y: 0, duration: 0.45, ease: "power3.out"}, 31.35);
      tl.to("#p1-wrap", {opacity: 0, duration: 0.25, ease: "power2.in"}, 33.35);
      // ---- light leak over the wisdom section (34.6 - 45.2) ----
      tl.fromTo("#leak", {opacity: 0}, {opacity: 0.55, duration: 1.6, ease: "sine.out"}, 34.8);
      tl.to("#leak", {opacity: 0.25, duration: 3.0, ease: "sine.inOut"}, 37.0);
      tl.to("#leak", {opacity: 0.6, duration: 2.5, ease: "sine.inOut"}, 40.5);
      tl.to("#leak", {opacity: 0, duration: 1.0, ease: "sine.in"}, 44.0);
      tl.fromTo(".leak-amber", {xPercent: -20, scale: 0.92}, {xPercent: 18, scale: 1.1, duration: 10.4, ease: "sine.inOut"}, 34.8);
      tl.fromTo(".leak-gold", {xPercent: -28, rotation: -6}, {xPercent: 24, rotation: 4, duration: 10.4, ease: "sine.inOut"}, 34.8);
      // ---- captions pop ----
      document.querySelectorAll(".cap").forEach((el) => {
        const t = parseFloat(el.dataset.start);
        tl.fromTo(el.querySelector(".cap-in"), {opacity: 0, y: 18, scale: 0.94}, {opacity: 1, y: 0, scale: 1, duration: 0.18, ease: "power3.out"}, t);
      });
      // ---- end card (52.50 - 57.00) ----
      tl.fromTo("#e-dim", {opacity: 0}, {opacity: 0.55, duration: 0.8, ease: "sine.out"}, 52.5);
      tl.fromTo("#e-a", {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: 0.6, ease: "power3.out"}, 52.75);
      tl.fromTo("#e-b", {opacity: 0, scale: 1.2, y: 20}, {opacity: 1, scale: 1, y: 0, duration: 0.9, ease: "power4.out"}, 53.0);
      tl.fromTo("#e-rule", {scaleX: 0}, {scaleX: 1, duration: 0.6, ease: "power3.out"}, 53.5);
      tl.fromTo("#e-c", {opacity: 0, y: 16}, {opacity: 1, y: 0, duration: 0.5, ease: "power3.out"}, 53.7);
      tl.fromTo("#e-d", {opacity: 0}, {opacity: 1, duration: 0.6, ease: "sine.out"}, 54.1);
      tl.fromTo("#fade-out", {opacity: 0}, {opacity: 1, duration: 0.8, ease: "sine.in"}, 56.15);
"""

TEMPLATE = """<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{
        --ground: #05060a;
        --ink: #ffffff;
        --gold: #e2c27a;
        --font-display: "Playfair Display", serif;
        --font-ui: "Montserrat", sans-serif;
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: var(--ground); }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: var(--ground); font-family: var(--font-ui); }}
      .shot {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; overflow: hidden; }}
      .shot video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      .layer {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; }}
      .flash {{ position: absolute; inset: 0; background: radial-gradient(ellipse 80% 60% at 45% 45%, #fff 0%, #fff8ee 45%, rgba(255,190,120,0.6) 80%, rgba(255,190,120,0) 100%); opacity: 0; z-index: 90; pointer-events: none; }}
      /* freeze-frame cards */
      .card-bg {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      .photo {{ position: absolute; left: 60px; width: 960px; height: 545px; padding: 16px; background: #f7f3ea; box-shadow: 0 30px 80px rgba(0,0,0,0.55); }}
      .photo img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .kicker {{ font-family: var(--font-ui); font-weight: 700; font-size: 30px; letter-spacing: 0.32em; color: var(--gold); text-transform: uppercase; text-align: center; }}
      .name {{ font-family: var(--font-display); font-weight: 700; font-size: 84px; line-height: 1.05; color: var(--ink); text-align: center; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }}
      .rule {{ width: 220px; height: 4px; background: var(--gold); margin: 26px auto 0; transform-origin: 50% 50%; }}
      .sub {{ font-family: var(--font-ui); font-weight: 600; font-size: 32px; color: #f2eee6; text-align: center; letter-spacing: 0.04em; }}
      /* captions: bottom of the safe band */
      .cap {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; z-index: 80; pointer-events: none; }}
      .cap-in {{ position: absolute; left: 120px; width: 660px; top: 1095px; text-align: center; font-family: var(--font-ui); font-weight: 700; font-size: 44px; line-height: 1.22; color: #fff;
        text-shadow: 0 2px 3px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.85), 0 0 40px rgba(0,0,0,0.6); }}
      .cap-in b {{ color: var(--gold); font-weight: 800; }}
      /* lower third */
      #lt-wrap {{ position: absolute; left: 130px; top: 330px; width: 650px; }}
      #lt-bar {{ position: absolute; left: 0; top: 4px; width: 8px; height: 150px; background: var(--gold); transform-origin: 50% 0%; }}
      #lt-name {{ margin-left: 34px; font-family: var(--font-display); font-weight: 700; font-size: 62px; line-height: 1.05; color: #fff; text-shadow: 0 4px 20px rgba(0,0,0,0.8); }}
      #lt-role {{ margin-left: 34px; margin-top: 12px; font-family: var(--font-ui); font-weight: 700; font-size: 28px; letter-spacing: 0.1em; line-height:1.3; color: var(--gold); text-transform: uppercase; text-shadow: 0 2px 10px rgba(0,0,0,0.8); }}
      /* light leak (after the registry's organic-light-leak-overlay) */
      #leak {{ position: absolute; inset: -16%; opacity: 0; overflow: hidden; mix-blend-mode: screen; z-index: 70; pointer-events: none; }}
      #leak .leak-l {{ position: absolute; inset: -20%; }}
      #leak .leak-amber {{ background: radial-gradient(ellipse 52% 110% at 10% 58%, rgb(255 241 197 / 85%), transparent 45%), radial-gradient(ellipse 72% 120% at 24% 54%, rgb(255 126 57 / 70%), transparent 66%); filter: blur(3vmin); }}
      #leak .leak-gold {{ background: linear-gradient(104deg, transparent 24%, rgb(255 144 62 / 26%) 40%, rgb(255 247 205 / 60%) 51%, rgb(255 124 48 / 20%) 62%, transparent 78%); filter: blur(2vmin); }}
      #e-dim {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0.8) 35%, rgba(0,0,0,0.85) 60%, rgba(0,0,0,0.9) 100%); }}
      #fade-out {{ position: absolute; inset: 0; background: #000; opacity: 0; z-index: 99; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="57" data-width="{W}" data-height="{H}" data-motion-blur="on">
      <!-- ================= FOOTAGE ================= -->
{shots}

      <!-- teaser freeze card -->
      <div id="t1" class="clip layer" data-start="2.2" data-duration="2.4" data-track-index="1" style="z-index:60">
        <img id="t1-bg" class="card-bg" src="assets/img/stage-handover.jpg" alt="" />
        <div id="t1-wrap" class="layer">
          <div id="t1-kicker" class="kicker" style="position:absolute; left:120px; width:768px; top:400px">Konvokesyen ke-04</div>
          <div id="t1-photo" class="photo" style="top:480px"><img src="assets/img/stage-handover.jpg" alt="" /></div>
          <div style="position:absolute; left:120px; width:660px; top:1060px">
            <div id="t1-name" class="name" style="font-size:72px">Dr. Tabah<br />Sazwan Othman</div>
            <div id="t1-rule" class="rule"></div>
          </div>
        </div>
      </div>

      <!-- hall kicker -->
      <div id="k1" class="clip layer" data-start="10.8" data-duration="3.8" data-track-index="1" style="z-index:61">
        <div id="k1-wrap" style="position:absolute; left:120px; width:768px; top:520px; text-align:center">
          <div id="k1-a" class="kicker" style="font-size:28px">Universiti Poly-Tech Malaysia</div>
          <div id="k1-b" class="name" style="font-size:76px; margin-top:18px">KONVOKESYEN<br />KE-04</div>
          <div id="k1-c" class="sub" style="margin-top:22px">Kuala Lumpur · 2026</div>
        </div>
      </div>

      <!-- name lower third -->
      <div id="lt" class="clip layer" data-start="25.83" data-duration="3.17" data-track-index="1" style="z-index:62">
        <div id="lt-wrap">
          <div id="lt-bar"></div>
          <div id="lt-name">Tabah Sazwan<br />Othman</div>
          <div id="lt-role">Doktor Falsafah<br />Pentadbiran Perniagaan</div>
        </div>
      </div>

      <!-- payoff freeze card -->
      <div id="p1" class="clip layer" data-start="30.65" data-duration="3.0" data-track-index="1" style="z-index:63">
        <img id="p1-bg" class="card-bg" src="assets/img/stage-handover.jpg" alt="" />
        <div id="p1-wrap" class="layer">
          <div id="p1-top" class="kicker" style="position:absolute; left:120px; width:768px; top:380px">Doctor of Philosophy</div>
          <div id="p1-photo" class="photo" style="top:470px"><img src="assets/img/stage-handover.jpg" alt="" /></div>
          <div id="p1-big" class="name" style="position:absolute; left:120px; width:660px; top:1060px; font-size:96px">Dr. Tabah</div>
          <div id="p1-sub" class="sub" style="position:absolute; left:120px; width:660px; top:1185px">Pentadbiran Perniagaan</div>
        </div>
      </div>

      <!-- end card -->
      <div id="e" class="clip layer" data-start="52.5" data-duration="4.5" data-track-index="1" style="z-index:64">
        <div id="e-dim"></div>
        <div style="position:absolute; left:120px; width:660px; top:720px; text-align:center">
          <div id="e-a" class="kicker" style="font-size:34px; color:#f5e2b0">Tahniah</div>
          <div id="e-b" class="name" style="font-size:76px; margin-top:22px">Dr. Tabah<br />Sazwan Othman</div>
          <div id="e-rule" class="rule"></div>
          <div id="e-c" class="sub" style="margin-top:28px; font-size:30px">Doktor Falsafah<br />(Pentadbiran Perniagaan)</div>
          <div id="e-d" class="sub" style="margin-top:16px; font-size:28px; color:var(--gold); letter-spacing:0.12em">UPTM · KONVOKESYEN KE-04</div>
        </div>
      </div>

      <div id="leak" aria-hidden="true" data-layout-ignore><div class="leak-l leak-amber"></div><div class="leak-l leak-gold"></div></div>
      <div id="fl1" class="flash" data-layout-ignore></div>
      <div id="fl2" class="flash" data-layout-ignore></div>
      <div id="fl3" class="flash" data-layout-ignore></div>
      <div id="fl4" class="flash" data-layout-ignore></div>
      <div id="fade-out" data-layout-ignore></div>

      <!-- ================= CAPTIONS ================= -->
      <div id="captions" data-track-kind="captions">
{caps}
      </div>

      <!-- ================= SPEECH (J/L cuts) ================= -->
{speech}

      <!-- ================= SFX ================= -->
{sfx}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {timeline}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

if __name__ == "__main__":
    main()
