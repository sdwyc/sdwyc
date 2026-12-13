"""Generate the language trophy shelf (ryo-ma/github-profile-trophy style).

Narrow (396 px) so it can sit in the right-hand column of a two-column
README table next to the repository cards.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

W, H = 396, 376
TOP = 5                     # number of languages on the shelf
HEAD_H = 44
ROW_H = 64
ICON = 34

MEDAL = {"light": ["#d4a72c", "#afb8c1", "#c0703a", "#8b949e", "#8b949e"],
         "dark": ["#e3b341", "#adbac7", "#c0703a", "#768390", "#768390"]}
RANK = ["S", "A", "B", "C", "D"]


def trophy(x, y, size, color, rank):
    """Cup trophy with the rank letter engraved on the bowl."""
    s = size / 24.0
    g = [f'<g transform="translate({x},{y}) scale({s:.4f})">']
    # bowl
    g.append(f'<path d="M5 2.4 H19 V9.2 A7 7 0 0 1 5 9.2 Z" fill="{color}"/>')
    # handles
    g.append(f'<path d="M5 4.2 H2.6 A2.8 2.8 0 0 0 5.4 10.4" fill="none" '
             f'stroke="{color}" stroke-width="1.7"/>')
    g.append(f'<path d="M19 4.2 H21.4 A2.8 2.8 0 0 1 18.6 10.4" fill="none" '
             f'stroke="{color}" stroke-width="1.7"/>')
    # stem + base
    g.append(f'<rect x="10.7" y="13.0" width="2.6" height="4.4" fill="{color}"/>')
    g.append(f'<rect x="7.4" y="17.2" width="9.2" height="2.6" rx="1" fill="{color}"/>')
    g.append(f'<rect x="5.8" y="19.9" width="12.4" height="1.9" rx="0.95" fill="{color}"/>')
    # rank letter engraved on the bowl
    g.append(
        f'<text x="12" y="9.6" font-size="7.6" font-weight="700" text-anchor="middle" '
        f'fill="#1f2328" opacity="0.78" font-family="{C.FONT}">{rank}</text>'
    )
    g.append("</g>")
    return "".join(g)


def build(theme):
    data = C.load_json(os.path.join(C.DATA, "profile.json"))
    if not data:
        raise SystemExit("data/profile.json missing — run fetch_github.py first")
    langs = data["languages"][:TOP]
    text_c = C.TEXT[theme]
    name_c = "#1f2328" if theme == "light" else "#e6edf3"
    track = "#eaeef2" if theme == "light" else "#21262d"
    head_c = "#57606a" if theme == "light" else "#7d8590"

    out = [C.svg_open(W, H, "Trophy case: my programming languages ranked by code volume")]

    # panel, so the column reads as a card next to the terminal cards
    out.append(
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" '
        f'fill="{"#ffffff" if theme == "light" else "#0d1117"}" '
        f'stroke="{"#d1d9e0" if theme == "light" else "#30363d"}"/>'
    )
    out.append(
        f'<text x="12" y="20" font-size="11" font-weight="700" letter-spacing="1.4" '
        f'fill="{head_c}" font-family="{C.FONT}">TROPHY CASE</text>'
    )
    out.append(
        f'<text x="12" y="35" font-size="10.5" fill="{head_c}" font-family="{C.FONT}">'
        f'ranked by bytes of code shipped</text>'
    )

    bar_x = 54
    bar_w = W - bar_x - 14
    y = HEAD_H
    for i, lang in enumerate(langs):
        col = C.lang_color(lang["name"])
        medal = MEDAL[theme][min(i, len(MEDAL[theme]) - 1)]
        out.append(trophy(10, y + 12, ICON, medal, RANK[min(i, 4)]))
        out.append(
            f'<text x="{bar_x}" y="{y + 27}" font-size="13.5" font-weight="600" '
            f'fill="{name_c}" font-family="{C.FONT}">{C.esc(lang["name"])}</text>'
        )
        out.append(
            f'<text x="{W - 12}" y="{y + 27}" font-size="11.5" '
            f'font-weight="600" text-anchor="end" fill="{text_c}" '
            f'font-family="{C.MONO}">{lang["pct"]:.1f}%</text>'
        )
        out.append(
            f'<rect x="{bar_x}" y="{y + 35}" width="{bar_w}" height="6" rx="3" fill="{track}"/>'
        )
        out.append(
            f'<rect x="{bar_x}" y="{y + 35}" width="0" height="6" rx="3" fill="{col}">'
            f'<animate attributeName="width" from="0" to="{bar_w * lang["pct"] / 100:.1f}" '
            f'dur="1.1s" begin="{0.15 + i * 0.1:.2f}s" fill="freeze" '
            f'calcMode="spline" keySplines="0.22 1 0.36 1" keyTimes="0;1"/></rect>'
        )
        y += ROW_H

    out.append("</svg>")
    return "".join(out)


def main():
    for theme in ("light", "dark"):
        C.save_svg(os.path.join(C.ASSETS, f"lang-trophy-{theme}.svg"), build(theme))


if __name__ == "__main__":
    main()
