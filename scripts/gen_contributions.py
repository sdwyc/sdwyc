"""Generate the contribution heatmap SVG from data/contributions.json."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

CELL, GAP = 11, 3
STEP = CELL + GAP
PAD_L, PAD_T = 32, 20
COLS, ROWS = 53, 7
W = PAD_L + COLS * STEP - GAP + 14
H = PAD_T + ROWS * STEP - GAP + 46

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def level(n):
    if n == 0:
        return 0
    if n <= 2:
        return 1
    if n <= 5:
        return 2
    if n <= 9:
        return 3
    return 4


def build(theme):
    data = C.load_json(os.path.join(C.DATA, "contributions.json"))
    prof = C.load_json(os.path.join(C.DATA, "profile.json"))
    if not data:
        raise SystemExit("data/contributions.json missing — run fetch_github.py first")
    levels = C.LEVELS[theme]
    text_c = C.TEXT[theme]
    strong = "#1f2328" if theme == "light" else "#e6edf3"

    days = data["days"]
    # split into weeks of 7, keeping the real weekday alignment
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]

    out = [C.svg_open(W, H, "Contribution heatmap of the last year")]
    out.append(f'<g fill="{text_c}" font-size="10">')
    last_month = -1
    last_x = -99
    for wi, week in enumerate(weeks):
        if not week:
            continue
        month = int(week[0]["date"][5:7]) - 1
        x = PAD_L + wi * STEP
        if month != last_month and x - last_x >= 3 * STEP:
            out.append(f'<text x="{x}" y="{PAD_T - 6}">{MONTHS[month]}</text>')
            last_month, last_x = month, x
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        out.append(f'<text x="0" y="{PAD_T + row * STEP + CELL - 2}">{label}</text>')
    out.append("</g>")

    for wi, week in enumerate(weeks):
        for di, day in enumerate(week):
            lv = level(day["contributionCount"])
            x = PAD_L + wi * STEP
            y = PAD_T + di * STEP
            delay = wi * 0.012
            out.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" '
                f'fill="{levels[lv]}" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" '
                f'dur="0.35s" fill="freeze"/></rect>'
            )

    # summary line
    sy = PAD_T + ROWS * STEP - GAP + 26
    out.append(
        f'<text x="{PAD_L}" y="{sy}" font-size="12" fill="{strong}">'
        f'<tspan font-weight="700">{data["total"]:,}</tspan> contributions in the last year'
        f'<tspan fill="{text_c}">   ·   </tspan>'
        f'<tspan font-weight="700">{data["commits"]:,}</tspan> commits'
        f'<tspan fill="{text_c}">   ·   </tspan>'
        f'<tspan font-weight="700">{prof["totals"]["repos"]}</tspan> public repos'
        f'<tspan fill="{text_c}">   ·   </tspan>'
        f'<tspan font-weight="700">{prof["totals"]["stars"]}</tspan> stars earned'
        f'</text>'
    )
    out.append(
        f'<text x="{W - 14}" y="{sy}" font-size="12" fill="{text_c}" text-anchor="end">'
        f'longest streak {data["longest_streak"]}d · current {data["current_streak"]}d</text>'
    )
    out.append("</svg>")
    return "".join(out)


def main():
    for theme in ("light", "dark"):
        C.save_svg(os.path.join(C.ASSETS, f"contributions-{theme}.svg"), build(theme))


if __name__ == "__main__":
    main()
