"""Generate one animated terminal card per featured repository.

Cards are 396 px wide so three of them stack inside the left column of the
two-column "Representative Repo & Code Skills" table.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

W, H = 396, 118
FEATURED = ["ROLO", "frontier_exploration_occupancygrid", "history-aware-planner"]

# Hand-written blurbs: the GitHub description field is too terse for a card.
BLURBS = {
    "ROLO": "Rotation-optimized LiDAR-only SLAM: a ROS package for LiDAR "
            "odometry, published in JFR.",
    "frontier_exploration_occupancygrid":
        "Frontier exploration on occupancy grids, for single- and multi-robot teams.",
    "history-aware-planner":
        "History-aware path planning: code behind our ICRA 2024 paper.",
}

BG, BORDER, DIM = "#0d1117", "#30363d", "#7d8590"
FG, GREEN, YELLOW = "#e6edf3", "#3fb950", "#d29922"

CMD_SIZE, DESC_SIZE = 10.5, 10.5
CW = 6.3                       # mono advance at those sizes
TEXT_L, TEXT_R = 18, W - 16


def clip_id(name):
    return "c-" + "".join(ch if ch.isalnum() else "-" for ch in name)


def wrap(text, cols, lines):
    """Greedy word wrap; truncates on a word boundary if it overflows."""
    words = text.split()
    out, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= cols:
            cur = cand
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    if len(out) > lines:
        kept = out[:lines]
        kept[-1] = kept[-1].rstrip(" ,.;:") + " ..."
        while len(kept[-1]) > cols and " " in kept[-1]:
            kept[-1] = " ".join(kept[-1].split()[:-2]) + " ..."
        return kept
    return out


def typing(text, x, y, cw, dur, begin, clip, color, size=13, weight="400",
           caret=True):
    chars = len(text)
    times = ";".join(f"{i / chars:.4f}" for i in range(chars + 1))
    widths = ";".join(f"{i * cw:.1f}" for i in range(chars + 1))
    xs = ";".join(f"{x + i * cw:.1f}" for i in range(chars + 1))
    cursor = ""
    if caret:
        cursor = (
            f'<rect x="{x}" y="{y - size + 1}" width="6" height="{size + 2}" fill="{GREEN}">'
            f'<animateTransform attributeName="transform" type="translate" values="{xs};{xs}" '
            f'dur="{dur}s" begin="{begin}s" calcMode="discrete" fill="freeze"/>'
            f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" '
            f'dur="1s" repeatCount="indefinite"/></rect>'
        )
        cursor = (
            f'<g>{cursor}<animate attributeName="opacity" values="1;1;0" '
            f'keyTimes="0;0.999;1" dur="{dur}s" begin="{begin}s" fill="freeze"/></g>'
        )
    return (
        f'<clipPath id="{clip}"><rect x="{x}" y="{y - size}" width="0" height="{size + 5}">'
        f'<animate attributeName="width" values="{widths}" keyTimes="{times}" '
        f'dur="{dur}s" begin="{begin}s" calcMode="discrete" fill="freeze"/></rect></clipPath>'
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
        f'clip-path="url(#{clip})" font-family="{C.MONO}">{C.esc(text)}</text>'
        f"{cursor}"
    )


def build(repo):
    name = repo["name"]
    cmd = f"gh repo view sdwyc/{name}"
    desc = BLURBS.get(name) or repo["description"] or "No description provided."
    lines = wrap(desc, int((W - 36) / CW), 2)

    d_cmd = 0.28 + len(cmd) * 0.028
    d_desc = 0.30 + sum(len(x) for x in lines) * 0.012

    out = [C.svg_open(W, H, f"Terminal card for {name}")]
    out.append(
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" '
        f'stroke="{BORDER}"/>'
    )
    out.append(f'<path d="M0.5 28 H{W - 0.5}" stroke="{BORDER}"/>')
    for i, col in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        out.append(f'<circle cx="{16 + i * 13}" cy="14.5" r="3.8" fill="{col}" opacity="0.85"/>')
    out.append(
        f'<text x="{W / 2}" y="18" font-size="10" fill="{DIM}" text-anchor="middle" '
        f'font-family="{C.MONO}">sdwyc / {C.esc(name)}</text>'
    )

    out.append(f'<text x="{TEXT_L}" y="50" font-size="{CMD_SIZE}" fill="{GREEN}" '
               f'font-family="{C.MONO}">$</text>')
    out.append(typing(cmd, TEXT_L + 11, 50, CW, d_cmd, 0.20, clip_id("cmd"), FG,
                      size=CMD_SIZE))

    y = 66
    t = 0.20 + d_cmd
    for i, line in enumerate(lines):
        out.append(typing(line, TEXT_L, y, CW, d_desc * len(line) / max(1, len(desc)),
                          t, clip_id(f"d{i}"), "#8b949e", size=DESC_SIZE,
                          caret=(i == len(lines) - 1)))
        t += d_desc * len(line) / max(1, len(desc))
        y += 13

    # stats line fades in once typing has finished
    t_stats = t + 0.12
    lang = repo["language"] or "Text"
    lcol = C.lang_color(lang)
    out.append(
        f'<g opacity="0" font-family="{C.MONO}" font-size="9.5" fill="{DIM}">'
        f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;0.6;1" '
        f'dur="0.5s" begin="{t_stats:.2f}s" fill="freeze"/>'
        f'<text x="{TEXT_L}" y="103"><tspan fill="{YELLOW}">&#9733;</tspan> {repo["stars"]}</text>'
        f'<text x="{TEXT_L + 52}" y="103">&#9906; {repo["forks"]}</text>'
        f'<circle cx="{TEXT_L + 100}" cy="99.5" r="4" fill="{lcol}"/>'
        f'<text x="{TEXT_L + 109}" y="103">{C.esc(lang)}</text>'
        f'<text x="{TEXT_R}" y="103" text-anchor="end">{repo["updated_at"]}</text>'
        f"</g>"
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
