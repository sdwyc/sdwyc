"""Code skills as GitHub trophies (lucthienphong1120/github-trophies layout).

Four fixed trophies — language, rank, and a self-assessed proficiency bar that
doubles as the "next rank" progress of the original card. 396 px wide so it can
sit in the right-hand column of a two-column README table.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

W, H = 396, 410
HEAD_H = 46
CARD_W, CARD_H = 372, 82
GAP_Y = 8
PAD = 12

# rank -> (colour light, colour dark, subtitle)
TIERS = {
    "S": ("#b8860b", "#e3b341", "Legendary"),
    "AAA": ("#6e7781", "#adbac7", "Great"),
    "AA": ("#a05a2c", "#d18616", "Good"),
    "B": ("#6e7781", "#9198a1", "Working hard"),
}

# The four skills, in the order they are shown. Proficiency is self-assessed.
SKILLS = [
    ("C++", "S", 96),
    ("Python", "AAA", 88),
    ("CUDA", "AA", 80),
    ("HTML", "B", 72),
]

LANG_DOT = {"C++": "#f34b7d", "Python": "#3572A5", "CUDA": "#4b8bbe", "HTML": "#e34c26"}


def trophy(x, y, size, color):
    """Cup trophy silhouette, no lettering (the rank lives in the pill)."""
    s = size / 24.0
    g = [f'<g transform="translate({x},{y}) scale({s:.4f})">']
    g.append(f'<path d="M5 2.4 H19 V9.2 A7 7 0 0 1 5 9.2 Z" fill="{color}"/>')
    g.append(f'<path d="M5 4.2 H2.6 A2.8 2.8 0 0 0 5.4 10.4" fill="none" '
             f'stroke="{color}" stroke-width="1.7"/>')
    g.append(f'<path d="M19 4.2 H21.4 A2.8 2.8 0 0 1 18.6 10.4" fill="none" '
             f'stroke="{color}" stroke-width="1.7"/>')
    g.append(f'<rect x="10.7" y="13.0" width="2.6" height="4.4" fill="{color}"/>')
    g.append(f'<rect x="7.4" y="17.2" width="9.2" height="2.6" rx="1" fill="{color}"/>')
    g.append(f'<rect x="5.8" y="19.9" width="12.4" height="1.9" rx="0.95" fill="{color}"/>')
    g.append("</g>")
    return "".join(g)


def card(x, y, name, rank, pct, idx, theme):
    tier_c = TIERS[rank][0 if theme == "light" else 1]
    subtitle = TIERS[rank][2]
    name_c = "#1f2328" if theme == "light" else "#e6edf3"
    muted = "#59636e" if theme == "light" else "#9198a1"
    track = "#eaeef2" if theme == "light" else "#21262d"
    dot = LANG_DOT.get(name, "#8b949e")

    out = [f'<g transform="translate({x},{y})">']
    out.append(
        f'<rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{CARD_H - 1}" rx="9" '
        f'fill="{"#f6f8fa" if theme == "light" else "#11151c"}" '
        f'stroke="{"#d8dee4" if theme == "light" else "#262c36"}"/>'
    )
    # language dot + name
    out.append(f'<circle cx="20" cy="19" r="4.2" fill="{dot}"/>')
    out.append(
        f'<text x="30" y="24" font-size="13" font-weight="700" fill="{name_c}" '
        f'font-family="{C.FONT}">{C.esc(name)}</text>'
    )
    # rank pill
    pill_w = 24 + 6.4 * len(rank)
    px = CARD_W - 13 - pill_w
    out.append(
        f'<rect x="{px}" y="9" width="{pill_w}" height="17" rx="8.5" fill="{tier_c}" '
        f'opacity="0.16"/>'
    )
    out.append(
        f'<text x="{px + pill_w / 2}" y="21.5" font-size="11" font-weight="700" '
        f'text-anchor="middle" fill="{tier_c}" letter-spacing="0.4" '
        f'font-family="{C.MONO}">{rank}</text>'
    )
    # cup + subtitle
    out.append(trophy(14, 29, 26, tier_c))
    out.append(
        f'<text x="50" y="44" font-size="10.5" fill="{muted}" '
        f'font-family="{C.FONT}">{subtitle}</text>'
    )
    # proficiency row
    out.append(
        f'<text x="50" y="62" font-size="9.5" fill="{muted}" '
        f'font-family="{C.FONT}">proficiency</text>'
    )
    out.append(
        f'<text x="{CARD_W - 12}" y="62.5" font-size="11" font-weight="700" '
        f'text-anchor="end" fill="{tier_c}" font-family="{C.MONO}">{pct}%</text>'
    )
    bar_w = CARD_W - 24
    out.append(
        f'<rect x="12" y="{CARD_H - 14}" width="{bar_w}" height="4.5" rx="2.25" fill="{track}"/>'
    )
    out.append(
        f'<rect x="12" y="{CARD_H - 14}" width="0" height="4.5" rx="2.25" fill="{tier_c}">'
        f'<animate attributeName="width" from="0" to="{bar_w * pct / 100:.1f}" '
        f'dur="1.1s" begin="{0.15 + idx * 0.12:.2f}s" fill="freeze" '
        f'calcMode="spline" keySplines="0.22 1 0.36 1" keyTimes="0;1"/></rect>'
    )
    out.append("</g>")
    return "".join(out)


def build(theme):
    head_c = "#57606a" if theme == "light" else "#7d8590"
    out = [C.svg_open(W, H, "Code skills as GitHub trophies: C++ S, Python AAA, CUDA AA, HTML B")]
    out.append(
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" '
        f'fill="{"#ffffff" if theme == "light" else "#0d1117"}" '
        f'stroke="{"#d1d9e0" if theme == "light" else "#30363d"}"/>'
    )
    out.append(
        f'<text x="12" y="21" font-size="11" font-weight="700" letter-spacing="1.4" '
        f'fill="{head_c}" font-family="{C.FONT}">CODE SKILLS</text>'
    )
    out.append(
        f'<text x="12" y="36" font-size="10.5" fill="{head_c}" font-family="{C.FONT}">'
        f'GitHub trophy ranks · proficiency self-assessed</text>'
    )

    for i, (name, rank, pct) in enumerate(SKILLS):
        y = HEAD_H + i * (CARD_H + GAP_Y)
        out.append(card(PAD, y, name, rank, pct, i, theme))

    out.append("</svg>")
    return "".join(out)


def main():
    for theme in ("light", "dark"):
        C.save_svg(os.path.join(C.ASSETS, f"lang-trophy-{theme}.svg"), build(theme))


if __name__ == "__main__":
    main()
