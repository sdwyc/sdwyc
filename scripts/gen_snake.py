"""Generate the contribution-panel animation: a purple pigeon spelling WELCOME -> SDWYC.

Pure stdlib: emits an animated SVG driven by SMIL, no JS, no external assets.
A flat-illustration pigeon flies a serpentine path over a GitHub-style
contribution grid and eats the pixels that make up each word.

Usage:  python3 gen_snake.py [--print-ascii]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

COLS, ROWS = 43, 7
CELL, GAP = 11, 3
STEP = CELL + GAP
GRID_W = COLS * STEP - GAP          # 599
GRID_H = ROWS * STEP - GAP          # 95
PAD_L, PAD_T = 34, 24
W = PAD_L + GRID_W + 14
H = PAD_T + GRID_H + 40

GLYPHS = {
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
}

MESSAGES = ["WELCOME", "SDWYC"]

# ---- pigeon --------------------------------------------------------------
# Flat vector bird drawn in a 106 x 78 design box: tail and neck sit behind
# the body so each part keeps its own outline, which is what makes the
# silhouette read as a pigeon rather than a blob.
BIRD_W, BIRD_H = 106, 78
BIRD_S = 0.50                       # design units -> svg units

PIGEON = {
    "light": {"o": "#5a32a3", "b": "#8250df", "w": "#c09bf8", "k": "#e8590c", "e": "#2d1b4e"},
    "dark": {"o": "#7c4ddb", "b": "#b18cf5", "w": "#e3d0ff", "k": "#ffa657", "e": "#241640"},
}
TRAIL = {"light": "#b18cf5", "dark": "#a371f7"}


def wing_path(flap):
    return (f"M26 54 C33 {43 - flap * 7:.1f} 55 {41 - flap * 7:.1f} 66 51 "
            f"C58 {61 - flap * 2:.1f} 36 63 26 54 Z")


def bird_markup(theme):
    p = PIGEON[theme]
    s = BIRD_S
    dx = -(BIRD_W * s - CELL) / 2
    dy = -(BIRD_H * s - CELL) / 2
    return (
        f'<g transform="translate({dx:.2f},{dy:.2f}) scale({s})" '
        f'stroke="{p["o"]}" stroke-width="2.6" stroke-linejoin="round" '
        f'stroke-linecap="round" fill="none">'
        # tail feathers (behind the body)
        f'<path d="M30 56 L4 44 L10 53 L2 58 L11 61 L5 67 L26 63 Z" fill="{p["b"]}"/>'
        # neck (behind the body, so the body outline cuts it at the shoulder)
        f'<path d="M58 47 L69 35" stroke="{p["b"]}" stroke-width="20" stroke-linecap="round"/>'
        # body
        f'<ellipse cx="46" cy="57" rx="26" ry="16" fill="{p["b"]}" transform="rotate(-12 46 57)"/>'
        # wing, flapping
        f'<path d="{wing_path(0)}" fill="{p["w"]}">'
        f'<animate attributeName="d" '
        f'values="{wing_path(0)};{wing_path(1)};{wing_path(0)}" '
        f'keyTimes="0;0.5;1" dur="0.72s" repeatCount="indefinite"/></path>'
        # head
        f'<circle cx="73" cy="31" r="10.5" fill="{p["b"]}"/>'
        # beak
        f'<path d="M82 27 L98 31 L82 36 Z" fill="{p["k"]}"/>'
        # eye
        f'<circle cx="76" cy="26" r="2.6" fill="{p["e"]}" stroke="none"/>'
        f'<circle cx="75.2" cy="25.2" r=".9" fill="#ffffff" stroke="none" opacity=".9"/>'
        f"</g>"
    )


DT = 0.030          # seconds per grid step
PAUSE = 1.0         # seconds the finished word stays on screen


def rasterize(text):
    """Return the set of (row, col) grid cells forming `text`."""
    adv = 6  # 5 px glyph + 1 px spacing
    width = len(text) * 5 + (len(text) - 1)
    start = (COLS - width) // 2
    cells = set()
    for i, ch in enumerate(text):
        glyph = GLYPHS[ch]
        ox = start + i * adv
        for r, line in enumerate(glyph):
            for c, bit in enumerate(line):
                if bit == "1":
                    cells.add((r, ox + c))
    return cells


def serpentine():
    path = []
    for c in range(COLS):
        rows = range(ROWS) if c % 2 == 0 else range(ROWS - 1, -1, -1)
        for r in rows:
            path.append((r, c))
    return path


def print_ascii():
    for msg in MESSAGES:
        cells = rasterize(msg)
        print(f"\n  {msg}")
        for r in range(ROWS):
            print("   " + "".join("██" if (r, c) in cells else "  " for c in range(COLS)))
    print()


def keytrack(points, seconds, total):
    """Build SMIL values/keyTimes pairs; both must start at 0 and end at 1."""
    pairs = []
    for p, t in zip(points, seconds):
        kt = round(max(0.0, min(1.0, t / total)), 5)
        if pairs and kt <= pairs[-1][0]:
            continue
        pairs.append((kt, p))
    if pairs[0][0] > 0:
        pairs.insert(0, (0.0, pairs[0][1]))
    if pairs[-1][0] < 1:
        pairs.append((1.0, pairs[-1][1]))
    return ";".join(p for _, p in pairs), ";".join(f"{kt:g}" for kt, _ in pairs)


def build(theme):
    levels = C.LEVELS[theme]
    text_c = C.TEXT[theme]
    empty, food = levels[0], levels[2]

    path = serpentine()
    steps = len(path)
    d1 = steps * DT
    s2 = d1 + PAUSE
    total = s2 + d1 + PAUSE

    out = [C.svg_open(
        W, H,
        "A purple pigeon flying over a contribution grid, eating the pixels "
        "that spell WELCOME and SDWYC")]

    # ---- empty grid ----
    out.append(f'<g fill="{empty}">')
    for r in range(ROWS):
        y = PAD_T + r * STEP
        for c in range(COLS):
            out.append(
                f'<rect x="{PAD_L + c * STEP}" y="{y}" width="{CELL}" height="{CELL}" rx="2"/>'
            )
    out.append("</g>")

    # ---- month + weekday labels ----
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    out.append(f'<g fill="{text_c}" font-size="10">')
    for i, name in enumerate(months[:10]):
        x = PAD_L + int(i * 4.3) * STEP
        out.append(f'<text x="{x}" y="{PAD_T - 9}">{name}</text>')
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        out.append(f'<text x="0" y="{PAD_T + row * STEP + CELL - 2}">{label}</text>')
    out.append("</g>")

    # ---- one animated group per message ----
    for idx, msg in enumerate(MESSAGES):
        cells = rasterize(msg)
        base = 0.0 if idx == 0 else s2
        out.append(f'<g id="msg{idx + 1}">')

        # food cells disappear the moment the bird flies over them
        out.append(f'<g fill="{food}">')
        for (r, c) in sorted(cells):
            te = base + path.index((r, c)) * DT
            x = PAD_L + c * STEP
            y = PAD_T + r * STEP
            if idx == 0:
                vals = "1;1;0;0"
                times = f"0;{te / total:.5f};{(te + 0.001) / total:.5f};1"
            else:
                vals = "0;0;1;1;0;0"
                times = (f"0;{base / total:.5f};{(base + 0.001) / total:.5f};"
                         f"{te / total:.5f};{(te + 0.001) / total:.5f};1")
            out.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" opacity="0">'
                f'<animate attributeName="opacity" values="{vals}" keyTimes="{times}" '
                f'dur="{total:.3f}s" repeatCount="indefinite" calcMode="linear"/></rect>'
            )
        out.append("</g>")

        # ---- the bird: fading trail + pigeon, stepping cell by cell ----
        if idx == 0:
            ovals, otimes = "1;1;0;0", f"0;{(d1 - 0.001) / total:.5f};{d1 / total:.5f};1"
        else:
            ovals = "0;0;1;1;0;0"
            otimes = (f"0;{s2 / total:.5f};{(s2 + 0.001) / total:.5f};"
                      f"{(s2 + d1 - 0.001) / total:.5f};{(s2 + d1) / total:.5f};1")
        out.append(f'<g opacity="0">')
        out.append(
            f'<animate attributeName="opacity" values="{ovals}" keyTimes="{otimes}" '
            f'dur="{total:.3f}s" repeatCount="indefinite"/>'
        )

        # comet trail left behind the tail
        for lag, size, op in ((3, 9, 0.42), (6, 7, 0.26), (9, 5.5, 0.14)):
            pts, ts = [], []
            for i in range(steps):
                r, c = path[max(0, i - lag)]
                pts.append(f"{PAD_L + c * STEP + (CELL - size) / 2:.1f},"
                           f"{PAD_T + r * STEP + (CELL - size) / 2:.1f}")
                ts.append(base + i * DT)
            vals, times = keytrack(pts, ts, total)
            out.append(
                f'<rect width="{size}" height="{size}" rx="2" fill="{TRAIL[theme]}" opacity="{op}">'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="{vals}" keyTimes="{times}" dur="{total:.3f}s" '
                f'repeatCount="indefinite" calcMode="discrete"/></rect>'
            )

        # pigeon: outer group walks the grid, inner group bobs while flying
        pts, ts = [], []
        for i in range(steps):
            r, c = path[i]
            pts.append(f"{PAD_L + c * STEP},{PAD_T + r * STEP}")
            ts.append(base + i * DT)
        vals, times = keytrack(pts, ts, total)
        out.append(
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="{vals}" keyTimes="{times}" dur="{total:.3f}s" '
            f'repeatCount="indefinite" calcMode="discrete"/>'
        )
        out.append(
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="0,0;0,-1.6;0,0;0,1.2;0,0" keyTimes="0;0.25;0.5;0.75;1" '
            f'dur="1.1s" repeatCount="indefinite" calcMode="spline" '
            f'keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1"/>'
        )
        out.append(f'<g transform="rotate(-6 55 48)">')
        out.append(bird_markup(theme))
        out.append("</g></g></g>")
        out.append("</g>")
        out.append("</g>")

    # ---- legend ----
    lx = PAD_L + GRID_W - 130
    ly = PAD_T + GRID_H + 16
    out.append(f'<g fill="{text_c}" font-size="10">')
    out.append(f'<text x="{lx}" y="{ly + 9}">Less</text>')
    for i, col in enumerate(C.LEVELS[theme]):
        out.append(
            f'<rect x="{lx + 32 + i * STEP}" y="{ly}" width="{CELL}" height="{CELL}" '
            f'rx="2" fill="{col}"/>'
        )
    out.append(f'<text x="{lx + 32 + 5 * STEP + 4}" y="{ly + 9}">More</text>')
    out.append("</g>")
    out.append("</svg>")
    return "".join(out)


def main():
    if "--print-ascii" in sys.argv:
        print_ascii()
    for theme in ("light", "dark"):
        out = os.path.join(C.ASSETS, f"snake-{theme}.svg")
        C.save_svg(out, build(theme))


if __name__ == "__main__":
    main()
