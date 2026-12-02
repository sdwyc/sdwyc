"""Generate the language trophy shelf SVG from data/profile.json."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

W, H = 760, 214
TOP = 5
ROW_H = 36
BAR_X, BAR_W, BAR_H = 214, 372, 8
MEDAL = ["#f5b301", "#c9d1d9", "#cd7f32"]


def trophy(x, y, size, color, rank):
    """A small cup trophy; rank 1-3 get handles + stem + base."""
    s = size / 24.0
    g = [f'<g transform="translate({x},{y}) scale({s:.4f})">']
    g.append(f'<path d="M7 3 H17 V8 A5 5 0 0 1 7 8 Z" fill="{color}"/>')
    g.append(
        f'<path d="M7 4.2 H4.6 A2.6 2.6 0 0 0 7.4 9.4" fill="none" '
        f'stroke="{color}" stroke-width="1.5"/>'
    )
    g.append(
        f'<path d="M17 4.2 H19.4 A2.6 2.6 0 0 1 16.6 9.4" fill="none" '
        f'stroke="{color}" stroke-width="1.5"/>'
    )
    g.append(f'<rect x="10.9" y="12.4" width="2.2" height="4" fill="{color}"/>')
    g.append(f'<rect x="7.6" y="16.4" width="8.8" height="2.4" rx="1" fill="{color}"/>')
    g.append(f'<rect x="6.2" y="18.9" width="11.6" height="1.8" rx="0.9" fill="{color}"/>')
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

    out = [C.svg_open(W, H, "Top programming languages as trophies")]
    y = 16
    for i, lang in enumerate(langs):
        col = C.lang_color(lang["name"])
        rank_color = MEDAL[i] if i < 3 else "#8b949e"
        out.append(trophy(12, y - 4, 26, rank_color, i))
        out.append(
            f'<text x="52" y="{y + 14}" font-size="14" font-weight="600" '
            f'fill="{name_c}">{C.esc(lang["name"])}</text>'
        )
        out.append(
            f'<text x="{BAR_X + BAR_W + 12}" y="{y + 14}" font-size="12" '
            f'fill="{text_c}">{lang["pct"]:.1f}%</text>'
        )
        out.append(
            f'<rect x="{BAR_X}" y="{y + 3}" width="{BAR_W}" height="{BAR_H}" '
            f'rx="4" fill="{track}"/>'
        )
        out.append(
            f'<rect x="{BAR_X}" y="{y + 3}" width="0" height="{BAR_H}" rx="4" fill="{col}">'
            f'<animate attributeName="width" from="0" to="{BAR_W * lang["pct"] / 100:.1f}" '
            f'dur="1.1s" begin="{0.15 + i * 0.12:.2f}s" fill="freeze" '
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
