"""Dialogue lines for the UPTM convocation teaser: source ranges picked from the
Whisper word timestamps, with internal pauses (from Silero VAD) shrunk."""
import json, os

MAXGAP = 0.15   # a pause inside a line is cut down to this
MINGAP = 0.30   # only pauses longer than this are cut
KEEP = {"hook", "wang2"}   # lines left uncut (a cut there clipped a word)

# name: (clip id, [(src_in, src_out), ...], caption)
LINES = {
    "hook":   ("1000035339", [(0.40, 2.55)], "Tidak pernah saya bayangkan sama sekali."),
    "phd":    ("1000035340", [(0.05, 1.75)], "Melanjutkan pelajaran ke peringkat PhD..."),
    "ubah":   ("1000035340", [(6.42, 13.88)], "...yang paling utama, untuk kembali memberikan perubahan kepada masyarakat."),
    "ind":    ("1000035340", [(18.40, 21.50)], "Pengalaman itu sudah saya dapat daripada industri."),
    "akad":   ("1000035340", [(28.50, 30.84), (32.24, 35.10)], "Pengalaman itulah yang saya cuba gabungkan melalui akademik."),
    "wang1":  ("1000035341", [(27.70, 35.05)], "Pemilihan ke UPTM sebenarnya... tentang faktor kewangan."),
    "wang2":  ("1000035341", [(40.40, 43.65)], "Saya tidak mempunyai kewangan yang baik."),
    "berjaya":("1000035294", [(28.35, 31.45)], "Beliau telah berjaya menamatkan pengajian Doktor Falsafah."),
    "rendah": ("1000035290", [(88.20, 101.00)], "Kekal rasa rendah diri, bahawa kita ini semua adalah generasi yang sedang didambakan oleh masyarakat."),
    "langit": ("1000035290", [(68.10, 76.45), (78.95, 85.30)], "Setinggi mana pun kita terbang di langit yang biru... jangan sekali-kali kita lupa rumput menghijau tempat kita mula berpijak."),
}

def shrink(clip, ranges, vad):
    """Split each range at VAD pauses longer than MINGAP; return [(src_in, src_out)]."""
    speech = vad[clip]
    out = []
    for a, b in ranges:
        # gaps = parts of [a,b] not covered by speech
        cov = [(max(a, s), min(b, e)) for s, e in speech if e > a and s < b]
        gaps, pos = [], a
        for s, e in cov:
            if s - pos > MINGAP and pos > a:   # inner gap only
                gaps.append((pos, s))
            pos = max(pos, e)
        pos = a
        for g0, g1 in gaps:
            out.append((pos, g0 + MAXGAP / 2))
            pos = g1 - MAXGAP / 2
        out.append((pos, b))
    return out

def build(vad_path):
    vad = {k: v for k, v in json.load(open(vad_path)).items()}
    res = {}
    for name, (clip, ranges, cap) in LINES.items():
        pcs = list(ranges) if name in KEEP else shrink(clip, ranges, vad)
        res[name] = dict(clip=clip, pieces=pcs, dur=sum(b - a for a, b in pcs), cap=cap)
    return res

if __name__ == "__main__":
    import sys
    for k, v in build(sys.argv[1]).items():
        print(f"{k:8s} {v['dur']:5.2f}s  " + " ".join(f"{a:.2f}-{b:.2f}" for a, b in v['pieces']))
