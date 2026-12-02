"""Generate the contribution-panel snake animation (WELCOME -> SDWYC).

Pure stdlib: emits an animated SVG driven by SMIL, no JS, no external assets.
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
H = PAD_T + GRID_H + 34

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

DT = 0.045          # seconds per grid step
GAP_MS = 1.0        # pause between the two words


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


def build(theme):
    levels = C.LEVELS[theme]
    text_c = C.TEXT[theme]
    empty, food = levels[0], levels[2]
    body_c, head_c = levels[3], levels[4]
    if theme == "dark":
        head_c = "#7ee787"

    path = serpentine()
    steps = len(path)
    d1 = steps * DT
    s2 = d1 + GAP_MS
    total = s2 + d1 + GAP_MS
    k = lambda t: max(0.0, min(1.0, t / total))

    out = [C.svg_open(W, H, "Contribution snake spelling WELCOME and SDWYC")]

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
        out.append(
            f'<text x="0" y="{PAD_T + row * STEP + CELL - 2}">{label}</text>'
        )
    out.append("</g>")

    # ---- one animated group per message ----
    for idx, msg in enumerate(MESSAGES):
        cells = rasterize(msg)
        base = 0.0 if idx == 0 else s2
        out.append(f'<g id="msg{idx + 1}">')

        # food cells disappear when the snake head reaches them
        out.append(f'<g fill="{food}">')
        for (r, c) in sorted(cells):
            te = base + path.index((r, c)) * DT
            x = PAD_L + c * STEP
            y = PAD_T + r * STEP
            if idx == 0:
                vals = "1;1;0;0"
                times = f"0;{k(te):.5f};{k(te + 0.001):.5f};1"
            else:
                vals = "0;0;1;1;0;0"
                times = (f"0;{k(base):.5f};{k(base + 0.001):.5f};"
                         f"{k(te):.5f};{k(te + 0.001):.5f};1")
            out.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" opacity="0">'
                f'<animate attributeName="opacity" values="{vals}" keyTimes="{times}" '
                f'dur="{total:.3f}s" repeatCount="indefinite" calcMode="linear"/></rect>'
            )
        out.append("</g>")

        # snake (head + body), stepping cell by cell
        out.append(f'<g opacity="0">')
        if idx == 0:
            ovals, otimes = "1;1;0;0", f"0;{k(d1 - 0.001):.5f};{k(d1):.5f};1"
        else:
            ovals = "0;0;1;1;0;0"
            otimes = (f"0;{k(s2):.5f};{k(s2 + 0.001):.5f};"
                      f"{k(s2 + d1 - 0.001):.5f};{k(s2 + d1):.5f};1")
        out.append(
            f'<animate attributeName="opacity" values="{ovals}" keyTimes="{otimes}" '
            f'dur="{total:.3f}s" repeatCount="indefinite"/>'
        )
        for seg in range(5):
            pts, times = [], []
            for i in range(steps):
                r, c = path[max(0, i - seg)]
                pts.append(f"{PAD_L + c * STEP},{PAD_T + r * STEP}")
                times.append(f"{k(base + i * DT):.5f}")
            pts.append(pts[-1])
            times.append("1")
            color = head_c if seg == 0 else body_c
            op = "1" if seg == 0 else "0.85"
            out.append(
                f'<g opacity="{op}"><rect width="{CELL}" height="{CELL}" rx="2" fill="{color}"/>'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="{";".join(pts)}" keyTimes="{";".join(times)}" '
                f'dur="{total:.3f}s" repeatCount="indefinite" calcMode="discrete"/>'
                f"</g>"
            )
        out.append("</g>")
        out.append("</g>")

    # ---- legend ----
    lx = PAD_L + GRID_W - 130
    ly = PAD_T + GRID_H + 14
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
    print_ascii()
    for theme in ("light", "dark"):
        out = os.path.join(C.ASSETS, f"snake-{theme}.svg")
        C.save_svg(out, build(theme))


if __name__ == "__main__":
    main()
