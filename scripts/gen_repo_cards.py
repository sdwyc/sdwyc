"""Generate one animated terminal card per featured repository."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

W, H = 760, 156
FEATURED = ["ROLO", "frontier_exploration_occupancygrid", "history-aware-planner"]

BG, BORDER, DIM = "#0d1117", "#30363d", "#7d8590"
FG, GREEN, YELLOW = "#e6edf3", "#3fb950", "#d29922"


def clip_id(name):
    return "c-" + "".join(ch if ch.isalnum() else "-" for ch in name)


def typing(text, x, y, cw, dur, begin, clip, color, weight="400", size=13,
           opacity=1, keep_cursor=False):
    chars = len(text)
    times = ";".join(f"{i / chars:.4f}" for i in range(chars + 1))
    widths = ";".join(f"{i * cw:.1f}" for i in range(chars + 1))
    xs = ";".join(f"{x + i * cw:.1f}" for i in range(chars + 1))
    cursor = (
        f'<rect x="{x}" y="{y - size}" width="7" height="{size + 4}" fill="{GREEN}" opacity="1">'
        f'<animateTransform attributeName="transform" type="translate" values="{xs};{xs}" '
        f'dur="{dur}s" begin="{begin}s" calcMode="discrete" fill="freeze"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" '
        f'dur="1s" repeatCount="indefinite"/></rect>'
    )
    if not keep_cursor:
        # hide this caret once its own line finished typing
        cursor = (
            f'<g>{cursor}<animate attributeName="opacity" values="1;1;0" '
            f'keyTimes="0;0.999;1" dur="{dur}s" begin="{begin}s" fill="freeze"/></g>'
        )
    return (
        f'<clipPath id="{clip}"><rect x="{x}" y="{y - size}" width="0" height="{size + 6}">'
        f'<animate attributeName="width" values="{widths}" keyTimes="{times}" '
        f'dur="{dur}s" begin="{begin}s" calcMode="discrete" fill="freeze"/></rect></clipPath>'
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
        f'opacity="{opacity}" clip-path="url(#{clip})" font-family="{C.MONO}">{C.esc(text)}</text>'
        f"{cursor}"
    )


def build(repo):
    name = repo["name"]
    cmd = f"gh repo view sdwyc/{name}"
    desc = repo["description"] or "No description provided."
    limit = 92
    if len(desc) > limit:
        cut = desc[:limit].rsplit(" ", 1)[0].rstrip(",.;")
        desc = cut + " ..."

    cw_cmd, cw_desc = 7.8, 7.2
    d_cmd = 0.32 + len(cmd) * 0.035
    d_desc = 0.32 + len(desc) * 0.018

    out = [C.svg_open(W, H, f"Terminal card for {name}")]
    out.append(
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" '
        f'stroke="{BORDER}"/>'
    )
    out.append(f'<path d="M0.5 34 H{W - 0.5}" stroke="{BORDER}"/>')
    for i, col in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        out.append(f'<circle cx="{20 + i * 16}" cy="17" r="4.5" fill="{col}" opacity="0.85"/>')
    out.append(
        f'<text x="{W / 2}" y="21" font-size="11" fill="{DIM}" text-anchor="middle" '
        f'font-family="{C.MONO}">sdwyc / {C.esc(name)}</text>'
    )

    # prompt + typed command
    out.append(f'<text x="24" y="62" font-size="13" fill="{GREEN}" font-family="{C.MONO}">$</text>')
    out.append(typing(cmd, 42, 62, cw_cmd, d_cmd, 0.25, clip_id("cmd"), FG))

    # typed description
    out.append(typing(desc, 42, 86, cw_desc, d_desc, 0.25 + d_cmd, clip_id("desc"), "#8b949e",
                      size=12, keep_cursor=True))

    # stats line fades in after typing
    t_stats = 0.25 + d_cmd + d_desc + 0.15
    lang = repo["language"] or "Text"
    lcol = C.lang_color(lang)
    out.append(
        f'<g opacity="0" font-family="{C.MONO}" font-size="12" fill="{DIM}">'
        f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;0.6;1" '
        f'dur="0.6s" begin="{t_stats:.2f}s" fill="freeze"/>'
        f'<text x="24" y="116"><tspan fill="{YELLOW}">★</tspan> {repo["stars"]}</text>'
        f'<text x="110" y="116"><tspan fill="{DIM}">⑂</tspan> {repo["forks"]} forks</text>'
        f'<circle cx="226" cy="111" r="5" fill="{lcol}"/>'
        f'<text x="238" y="116">{C.esc(lang)}</text>'
        f'<text x="{W - 24}" y="116" text-anchor="end">updated {repo["updated_at"]}</text>'
        f"</g>"
    )
    out.append(
        f'<text x="24" y="{H - 12}" font-size="11" fill="#6e7681" font-family="{C.MONO}">'
        f'{C.esc(repo["html_url"].replace("https://", ""))}</text>'
    )
    out.append("</svg>")
    return "".join(out)


def main():
    prof = C.load_json(os.path.join(C.DATA, "profile.json"))
    if not prof:
        raise SystemExit("data/profile.json missing — run fetch_github.py first")
    by_name = {r["name"]: r for r in prof["repos"]}
    for name in FEATURED:
        repo = by_name.get(name)
        if not repo:
            print(f"  ! repo {name} not found, skipped")
            continue
        C.save_svg(os.path.join(C.ASSETS, f"repo-{name}.svg"), build(repo))


if __name__ == "__main__":
    main()
