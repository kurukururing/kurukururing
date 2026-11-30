#!/usr/bin/env python3
"""Generate the bento-grid SVG cards used in README.md.

Each card is written twice: assets/light/<name>.svg and assets/dark/<name>.svg.
README.md picks the right one with <picture> + prefers-color-scheme, which
GitHub maps to the viewer's GitHub theme.

Edit the CONTENT section below, then run:  python3 scripts/build_cards.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
W = 880          # card width (viewBox units); README scales it to 100%
GAP = 16
R = 20           # tile corner radius
FONT = ("'Segoe UI Variable Display','Segoe UI',-apple-system,BlinkMacSystemFont,"
        "'Helvetica Neue',Helvetica,Arial,sans-serif")

# ---------------------------------------------------------------- tokens ---
THEMES = {
    "light": dict(
        tile="#F6F8FA", border="#D1D9E0", text="#1F2328", muted="#59636E",
        accent="#2563EB", accent2="#7C3AED", tint="#EEF3FE", tint_border="#BFD1FB",
        chip="#E6EDFC", chip_text="#1D4ED8",
        hero_a="#2563EB", hero_b="#7C3AED", on_hero="#FFFFFF", on_hero_muted="#E0E7FF",
    ),
    "dark": dict(
        tile="#161B22", border="#30363D", text="#F0F6FC", muted="#9198A1",
        accent="#7AA2F7", accent2="#BB9AF7", tint="#1A2233", tint_border="#3D59A1",
        chip="#1F2A44", chip_text="#A9C1FF",
        hero_a="#3D59A1", hero_b="#6D4AA8", on_hero="#FFFFFF", on_hero_muted="#DCE3FF",
    ),
}

# Feather icons (MIT) – 24x24 stroke paths
ICONS = {
    "pen": '<path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/><path d="M2 2l7.586 7.586"/><circle cx="11" cy="11" r="2"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "chart": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    "award": '<circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/>',
    "pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "book": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    "monitor": '<rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "arrow": '<line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/>',
}

# --------------------------------------------------------------- helpers ---
def t(x, y, s, size, fill, weight=400, anchor="start", ls=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{escape(s)}</text>')

def lines(x, y, rows, size, fill, lh=1.45, weight=400):
    return "".join(t(x, y + i * size * lh, r, size, fill, weight) for i, r in enumerate(rows))

def tile(x, y, w, h, c, fill=None, stroke=None):
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{R}" '
            f'fill="{fill or c["tile"]}" stroke="{stroke or c["border"]}"/>')

def icon(name, x, y, size, color, sw=2):
    s = size / 24
    return (f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{color}" '
            f'stroke-width="{sw / s * s:.2f}" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{ICONS[name]}</g>')

def icon_badge(name, x, y, c):
    """44x44 rounded square with an icon inside."""
    return (f'<rect x="{x}" y="{y}" width="44" height="44" rx="12" fill="{c["chip"]}"/>'
            + icon(name, x + 11, y + 11, 22, c["chip_text"]))

def chip(x, y, label, c, fill=None, color=None, size=12):
    w = len(label) * size * 0.7 + 24
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="{fill or c["chip"]}"/>'
            + t(x + 12, y + 17.5, label, size, color or c["chip_text"], 700, ls=0.6))

def svg(h, body, title, anim=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            f'role="img" aria-label="{escape(title)}" font-family="{FONT}">'
            f'<title>{escape(title)}</title>{anim}{body}</svg>\n')

# --------------------------------------------------------------- content ---
def hero(c):
    h = 312
    hw = 560
    side = W - hw - GAP
    half = (h - GAP) / 2
    anim = ('<style>.rise{animation:rise .7s cubic-bezier(.2,.8,.2,1) backwards}'
            '.d1{animation-delay:.08s}.d2{animation-delay:.16s}'
            '@keyframes rise{from{opacity:0;transform:translateY(10px)}}'
            '@media (prefers-reduced-motion:reduce){.rise{animation:none}}</style>')
    grad = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c["hero_a"]}"/><stop offset="1" stop-color="{c["hero_b"]}"/>'
            f'</linearGradient><clipPath id="hc"><rect width="{hw}" height="{h}" rx="{R}"/></clipPath></defs>')
    b = [grad]
    # big gradient tile
    b.append(f'<g class="rise">'
             f'<rect x="0" y="0" width="{hw}" height="{h}" rx="{R}" fill="url(#g)"/>'
             f'<g clip-path="url(#hc)"><circle cx="{hw - 40}" cy="40" r="120" fill="#FFFFFF" opacity=".07"/>'
             f'<circle cx="{hw - 10}" cy="{h - 10}" r="70" fill="#FFFFFF" opacity=".06"/></g>'
             + chip(32, 32, "HALO, SAYA", c, fill="#FFFFFF33", color=c["on_hero"])
             + t(32, 112, "Gregorius Frederick", 40, c["on_hero"], 800, ls=-0.8)
             + t(32, 160, "Jefferson", 40, c["on_hero"], 800, ls=-0.8)
             + t(32, 200, "UI/UX Designer  ·  Front-End Developer", 19, c["on_hero"], 600)
             + icon("book", 32, 240, 18, c["on_hero_muted"])
             + t(58, 254, 'S1 Sistem Informasi, UPN "Veteran" Jawa Timur', 15, c["on_hero_muted"])
             + icon("pin", 32, 268, 18, c["on_hero_muted"])
             + t(58, 282, "Jawa Timur, Indonesia", 15, c["on_hero_muted"])
             + '</g>')
    x = hw + GAP
    # GPA tile
    b.append(f'<g class="rise d1">' + tile(x, 0, side, half, c)
             + t(x + 24, 40, "IPK", 13, c["muted"], 700, ls=1.2)
             + f'<text x="{x + 24}" y="98" font-size="52" font-weight="800" fill="{c["text"]}" letter-spacing="-1.5">3,80'
             f'<tspan dx="10" font-size="18" font-weight="600" fill="{c["muted"]}" letter-spacing="0">/ 4,00</tspan></text>'
             + t(x + 24, 126, "Sistem Informasi · 2024–sekarang", 14, c["muted"])
             + '</g>')
    # awards tile
    y2 = half + GAP
    b.append(f'<g class="rise d2">' + tile(x, y2, side, half, c, fill=c["tint"], stroke=c["tint_border"])
             + icon("award", x + side - 52, y2 + 22, 28, c["accent2"])
             + t(x + 24, y2 + 40, "PENGHARGAAN 2026", 13, c["muted"], 700, ls=1.2)
             + f'<text x="{x + 24}" y="{y2 + 98}" font-size="52" font-weight="800" fill="{c["accent"]}" letter-spacing="-1.5">4×'
             f'<tspan dx="12" font-size="16" font-weight="600" fill="{c["text"]}" letter-spacing="0">juara &amp; finalis UI/UX</tspan></text>'
             + t(x + 24, y2 + 126, "+ Penerima pendanaan PMW 2025", 14, c["muted"])
             + '</g>')
    return svg(h, "".join(b), "Gregorius Frederick Jefferson — UI/UX Designer dan Front-End Developer, "
               "S1 Sistem Informasi UPN Veteran Jawa Timur, IPK 3,80, 4 penghargaan kompetisi UI/UX 2026", anim)


def focus(c):
    h = 196
    w = (W - 2 * GAP) / 3
    items = [
        ("pen", "UI/UX Design", ["Riset pengguna, user flow,", "wireframe, hingga prototipe", "high-fidelity di Figma."]),
        ("code", "Front-End Development", ["Website responsif dengan", "React.js, TailwindCSS,", "dan Bootstrap."]),
        ("chart", "Analisis Sistem & Bisnis", ["Pemodelan proses bisnis,", "UML, dan perancangan", "model bisnis produk."]),
    ]
    b = []
    for i, (ic, title, desc) in enumerate(items):
        x = i * (w + GAP)
        b.append(tile(x, 0, w, h, c) + icon_badge(ic, x + 24, 24, c)
                 + t(x + 24, 100, title, 19, c["text"], 700, ls=-0.2)
                 + lines(x + 24, 128, desc, 14.5, c["muted"]))
    return svg(h, "".join(b), "Fokus: UI/UX Design, Front-End Development, Analisis Sistem dan Bisnis")


def awards(c):
    h = 340
    bw = 400
    b = []
    # featured
    b.append(tile(0, 0, bw, h, c, fill=c["tint"], stroke=c["tint_border"])
             + chip(28, 28, "JUARA 3 INTERNASIONAL", c)
             + icon("award", bw - 76, 24, 48, c["accent2"], sw=1.6)
             + t(28, 150, "HACKFEST", 46, c["text"], 800, ls=-1.2)
             + t(28, 196, "2026", 46, c["accent"], 800, ls=-1.2)
             + t(28, 236, "Kompetisi Internasional UI/UX Design", 15, c["muted"])
             + f'<line x1="28" y1="262" x2="{bw - 28}" y2="262" stroke="{c["tint_border"]}"/>'
             + t(28, 296, "LOUSEL", 17, c["text"], 700)
             + t(28, 318, "UX Designer · Mei 2026", 14, c["muted"])
             )
    rows = [
        ("JUARA 2", "Multimedia In Action 2026", 'KETUK · UPN "Veteran" Jakarta', "Nov 2026"),
        ("JUARA 2", "INSYS FEST 2026", "Hi-Clean · UI/UX Design", "Okt 2026"),
        ("TOP 6", "TECHSPRINT 2026", "BANTU.IN · Kompetisi Nasional", "Mei 2026"),
        ("PMW", "Program Mahasiswa Wirausaha", "D'Sign · Penerima pendanaan", "Okt 2025"),
    ]
    x = bw + GAP
    rw = W - x
    rh = (h - 3 * 12) / 4
    for i, (rank, title, sub, date) in enumerate(rows):
        y = i * (rh + 12)
        b.append(tile(x, y, rw, rh, c)
                 + f'<rect x="{x + 18}" y="{y + 18}" width="64" height="{rh - 36}" rx="12" fill="{c["chip"]}"/>'
                 + t(x + 50, y + rh / 2 + 4.5, rank, 12.5, c["chip_text"], 800, "middle", 0.5)
                 + t(x + 100, y + 33, title, 16.5, c["text"], 700)
                 + t(x + 100, y + 55, sub, 13.5, c["muted"])
                 + t(x + rw - 20, y + 33, date, 13, c["muted"], 600, "end"))
    return svg(h, "".join(b), "Prestasi: Juara 3 Internasional HACKFEST 2026 (LOUSEL); Juara 2 Multimedia In Action 2026 "
               "(KETUK); Juara 2 INSYS FEST 2026 (Hi-Clean); Top 6 TECHSPRINT 2026 (BANTU.IN); Penerima PMW 2025 (D'Sign)")


def projects(c):
    w = (W - 2 * GAP) / 3
    ph = 228
    h = ph * 2 + GAP
    data = [
        ("KETUK", "Ketua Tim · UI/UX Designer", "JUARA 2 NASIONAL",
         ["Memimpin riset pengguna dan", "perumusan masalah hingga", "prototipe high-fidelity."]),
        ("Hi-Clean", "UI/UX Designer", "JUARA 2",
         ["Antarmuka & pengalaman", "pengguna dari riset dan", "wireframe hingga hi-fi."]),
        ("LOUSEL", "UX Designer", "JUARA 3 INTERNASIONAL",
         ["Riset pengguna, user flow,", "dan wireframe yang mudah", "digunakan & konsisten."]),
        ("BANTU.IN", "UI/UX Designer", "TOP 6 NASIONAL",
         ["Platform dukungan komunitas", "dan bantuan sosial, dari", "wireframe hingga prototipe."]),
        ("D'Sign", "Desainer Prototipe", "DIDANAI PMW 2025",
         ["Prototipe layanan desain", "kreatif untuk freelancer", "beserta model bisnisnya."]),
        ("Thinkara", "Ketua Tim · Front-End Dev", "PROYEK WEB",
         ["Website responsif; memimpin", "pembagian tugas hingga", "proyek selesai."]),
    ]
    b = []
    for i, (name, role, tag, desc) in enumerate(data):
        x = (i % 3) * (w + GAP)
        y = (i // 3) * (ph + GAP)
        b.append(tile(x, y, w, ph, c) + chip(x + 22, y + 22, tag, c, size=11)
                 + t(x + 22, y + 92, name, 26, c["text"], 800, ls=-0.6)
                 + t(x + 22, y + 118, role, 14, c["accent"], 600)
                 + lines(x + 22, y + 156, desc, 14.5, c["muted"]))
    return svg(h, "".join(b), "Proyek unggulan: KETUK, Hi-Clean, LOUSEL, BANTU.IN, D'Sign, Thinkara")


def experience(c):
    h = 196
    w = (W - GAP) / 2
    data = [
        ("monitor", "Asisten Laboratorium Komputer", "Jan – Jun 2025",
         ["Mendampingi praktikum, menangani kendala teknis", "mahasiswa, serta mendukung seminar dan", "pelatihan laboratorium."]),
        ("users", 'HIMASIFO UPN "Veteran" Jawa Timur', "Agu – Okt 2025",
         ["Divisi Perlengkapan & Konsumsi untuk SCOC,", "EDISI 2025, dan DIMENSI 2025: logistik dan", "konsumsi tepat waktu sesuai rundown."]),
    ]
    b = []
    for i, (ic, title, date, desc) in enumerate(data):
        x = i * (w + GAP)
        b.append(tile(x, 0, w, h, c) + icon_badge(ic, x + 24, 24, c)
                 + t(x + 82, 44, title, 17, c["text"], 700)
                 + t(x + 82, 64, date, 13.5, c["accent"], 600)
                 + lines(x + 24, 112, desc, 14.5, c["muted"]))
    return svg(h, "".join(b), "Pengalaman: Asisten Laboratorium Komputer (Jan–Jun 2025); "
               "Divisi Perlengkapan dan Konsumsi HIMASIFO UPN Veteran Jawa Timur (Agu–Okt 2025)")


CARDS = {"hero": hero, "focus": focus, "awards": awards, "projects": projects, "experience": experience}

if __name__ == "__main__":
    for theme, c in THEMES.items():
        out = ROOT / "assets" / theme
        out.mkdir(parents=True, exist_ok=True)
        for name, fn in CARDS.items():
            (out / f"{name}.svg").write_text(fn(c), encoding="utf-8")
    print("cards written to", ROOT / "assets")
