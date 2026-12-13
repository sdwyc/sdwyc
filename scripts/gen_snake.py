"""Generate the contribution-panel animation: a purple snake spelling WELCOME -> SDWYC.

Pure stdlib: emits an animated SVG driven by SMIL, no JS, no external assets.
A purple snake crawls a serpentine path over a GitHub-style contribution grid
and eats the pixels that make up each word.

Usage:  python3 gen_snake.py [--print-ascii]
"""

import math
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

# ---- snake ---------------------------------------------------------------
# The snake is a chain of rounded cells: a head that turns to face the
# direction of travel plus a body that tapers and fades towards the tail.
SNAKE_LEN = 9                       # body segments behind the head

SNAKE = {
    "light": {"head": "#6e40c9", "body": "#8957e5", "tail": "#c9a8ff",
              "eye": "#ffffff", "pupil": "#2d1b4e", "tongue": "#e5534b"},
    "dark": {"head": "#a371f7", "body": "#8957e5", "tail": "#d2bcff",
             "eye": "#ffffff", "pupil": "#241640", "tongue": "#ff7b72"},
}


def mix(c1, c2, t):
    """Linear blend between two #rrggbb colours."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def head_markup(theme):
    """Head drawn in cell coordinates, facing +x; eyes and tongue in front."""
    p = SNAKE[theme]
    mid = CELL / 2
    return (
        f'<rect width="{CELL}" height="{CELL}" rx="3.2" fill="{p["head"]}"/>'
        # forked tongue, flicks out now and then
        f'<path d="M{CELL + 0.4} {mid} h2.2 M{CELL + 2.6} {mid - 1.2} l1.7 -1.5 '
        f'M{CELL + 2.6} {mid + 1.2} l1.7 1.5" stroke="{p["tongue"]}" '
        f'stroke-width="1" stroke-linecap="round" fill="none">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;.42;.5;.62;.7;1" dur="2.4s" repeatCount="indefinite"/></path>'
        # eyes on the leading half
        f'<circle cx="{CELL * .66:.1f}" cy="{CELL * .3:.1f}" r="1.75" fill="{p["eye"]}"/>'
        f'<circle cx="{CELL * .66:.1f}" cy="{CELL * .7:.1f}" r="1.75" fill="{p["eye"]}"/>'
        f'<circle cx="{CELL * .74:.1f}" cy="{CELL * .3:.1f}" r=".8" fill="{p["pupil"]}"/>'
        f'<circle cx="{CELL * .74:.1f}" cy="{CELL * .7:.1f}" r=".8" fill="{p["pupil"]}"/>'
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
        "A purple snake crawling over a contribution grid, eating the pixels "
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

        # food cells disappear the moment the snake crawls over them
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

        # ---- the snake: tapering body + head, stepping cell by cell ----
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

        pal = SNAKE[theme]

        # body: one segment per grid step of lag, furthest drawn first so the
        # head always paints on top. Segments shrink and lighten to the tail.
        for lag in range(SNAKE_LEN, 0, -1):
            size = max(6.0, CELL - 0.24 * lag)
            off = (CELL - size) / 2
            col = mix(pal["body"], pal["tail"], (lag - 1) / max(1, SNAKE_LEN - 1))
            pts, ts = [], []
            for i in range(steps):
                r, c = path[max(0, i - lag)]
                pts.append(f"{PAD_L + c * STEP + off:.2f},{PAD_T + r * STEP + off:.2f}")
                ts.append(base + i * DT)
            vals, times = keytrack(pts, ts, total)
            out.append(
                f'<rect width="{size:.2f}" height="{size:.2f}" rx="{size * .28:.2f}" '
                f'fill="{col}">'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="{vals}" keyTimes="{times}" dur="{total:.3f}s" '
                f'repeatCount="indefinite" calcMode="discrete"/></rect>'
            )

        # head: walks the grid and turns to face the direction of travel
        pts, ts, angs = [], [], []
        for i in range(steps):
            r, c = path[i]
            pts.append(f"{PAD_L + c * STEP},{PAD_T + r * STEP}")
            ts.append(base + i * DT)
            nr, nc = path[min(i + 1, steps - 1)]
            dx, dy = (nc - c) * STEP, (nr - r) * STEP
            if not dx and not dy:
                ang = angs[-1].split()[0] if angs else "0"
            else:
                ang = f"{math.degrees(math.atan2(dy, dx)):.0f}"
            angs.append(f"{ang} {CELL / 2:g} {CELL / 2:g}")
        vals, times = keytrack(pts, ts, total)
        avals, atimes = keytrack(angs, ts, total)
        out.append(
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="{vals}" keyTimes="{times}" dur="{total:.3f}s" '
            f'repeatCount="indefinite" calcMode="discrete"/>'
        )
        out.append(
            f'<g><animateTransform attributeName="transform" type="rotate" '
            f'values="{avals}" keyTimes="{atimes}" dur="{total:.3f}s" '
            f'repeatCount="indefinite" calcMode="discrete"/>'
        )
        out.append(head_markup(theme))
        out.append("</g></g>")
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
