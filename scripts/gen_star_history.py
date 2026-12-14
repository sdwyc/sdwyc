"""Generate one combined star-history curve for every public repository.

star-history.com draws a line per repository; this plots the single cumulative
curve instead, from the cached `starred_at` timestamps in data/star_history.json.
"""

import datetime as dt
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

W, H = 742, 268
X0, X1 = 58, W - 22
Y0, Y1 = 42, H - 46

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LINE = {"light": "#8250df", "dark": "#a371f7"}


def nice_step(total):
    raw = max(total / 4.0, 1.0)
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag


def build(theme):
    data = C.load_json(os.path.join(C.DATA, "star_history.json"))
    prof = C.load_json(os.path.join(C.DATA, "profile.json")) or {}
    if not data or not data.get("repos"):
        raise SystemExit("data/star_history.json missing — run fetch_github.py first")

    per_day = {}
    for repo in data["repos"]:
        for stamp in repo["starred_at"]:
            day = dt.date.fromisoformat(stamp[:10])
            per_day[day] = per_day.get(day, 0) + 1

    total = sum(per_day.values())
    if not per_day:
        raise SystemExit("no stargazer timestamps available")

    start = min(per_day)
    today = dt.date.today()
    end = max(today, max(per_day))
    if (end - start).days < 30:
        start = end - dt.timedelta(days=30)

    step = nice_step(total)
    y_max = max(step, int(math.ceil(total / step) * step))

    span = max(1, (end - start).days)

    def px(day):
        return X0 + (day - start).days / span * (X1 - X0)

    def py(n):
        return Y1 - n / y_max * (Y1 - Y0)

    text_c = C.TEXT[theme]
    strong = "#1f2328" if theme == "light" else "#e6edf3"
    grid = "#eaeef2" if theme == "light" else "#21262d"
    line_c = LINE[theme]
    repos = len(data["repos"])

    out = [C.svg_open(
        W, H,
        f"Cumulative star history across {repos} public repositories")]

    # ---- header ----
    out.append(
        f'<text x="{X0}" y="16" font-size="11" font-weight="700" letter-spacing="1.4" '
        f'fill="{text_c}" font-family="{C.FONT}">STAR HISTORY</text>'
    )
    out.append(
        f'<text x="{X1}" y="16" font-size="11" fill="{text_c}" text-anchor="end" '
        f'font-family="{C.FONT}">'
        f'<tspan font-weight="700" font-size="14" fill="{strong}">{total}</tspan>'
        f' stars · {repos} repositories</text>'
    )

    # ---- grid + y labels ----
    n = int(y_max // step)
    for i in range(n + 1):
        v = step * i
        y = py(v)
        out.append(
            f'<path d="M{X0} {y:.1f} H{X1}" stroke="{grid}" stroke-width="1"/>'
        )
        out.append(
            f'<text x="{X0 - 10}" y="{y + 3.5:.1f}" font-size="10" text-anchor="end" '
            f'fill="{text_c}" font-family="{C.FONT}">{int(v)}</text>'
        )

    # ---- x labels: years, or months for a short history ----
    first_year, last_year = start.year, end.year
    if last_year - first_year >= 2:
        for year in range(first_year, last_year + 1):
            day = max(start, dt.date(year, 1, 1))
            x = max(px(day), X0 + 14)
            out.append(
                f'<text x="{x:.1f}" y="{Y1 + 18}" font-size="10" '
                f'text-anchor="middle" fill="{text_c}" '
                f'font-family="{C.FONT}">{year}</text>'
            )
    else:
        cursor = dt.date(first_year, 1, 1)
        while cursor <= end:
            if start <= cursor and (cursor.month - 1) % 2 == 0:
                out.append(
                    f'<text x="{px(cursor):.1f}" y="{Y1 + 18}" font-size="10" '
                    f'text-anchor="middle" fill="{text_c}" font-family="{C.FONT}">'
                    f'{MONTHS[cursor.month - 1]}</text>'
                )
            cursor = dt.date(cursor.year + (cursor.month == 12),
                             cursor.month % 12 + 1, 1)
    out.append(f'<path d="M{X0} {Y1} H{X1}" stroke="{grid}" stroke-width="1"/>')

    # ---- cumulative step curve ----
    d = [f"M{X0:.1f} {Y1:.1f}"]
    length = 0.0
    cur = 0
    last_x = X0
    for day in sorted(per_day):
        cur += per_day[day]
        x, y = px(day), py(cur)
        d.append(f"H{x:.1f}")
        length += abs(x - last_x)
        d.append(f"V{y:.1f}")
        length += abs(py(cur - per_day[day]) - y)
        last_x = x
    d.append(f"H{X1:.1f}")
    length += abs(X1 - last_x)
    path_d = " ".join(d)
    area_d = f"{path_d} V{Y1:.1f} H{X0:.1f} Z"
    end_y = py(total)

    out.append(
        f'<path d="{area_d}" fill="{line_c}" opacity="0.14">'
        f'<animate attributeName="opacity" from="0" to="0.14" begin="0.9s" dur="0.8s" '
        f'fill="freeze"/></path>'
    )
    out.append(
        f'<path d="{path_d}" fill="none" stroke="{line_c}" stroke-width="2" '
        f'stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{length:.0f}" '
        f'stroke-dashoffset="{length:.0f}">'
        f'<animate attributeName="stroke-dashoffset" from="{length:.0f}" to="0" '
        f'dur="1.5s" begin="0s" fill="freeze" calcMode="spline" '
        f'keySplines=".33 0 .2 1" keyTimes="0;1"/></path>'
    )
    # head marker, lands when the line finishes drawing
    out.append(
        f'<circle cx="{X1:.1f}" cy="{end_y:.1f}" r="3.4" fill="{line_c}" opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" begin="1.45s" dur="0.25s" '
        f'fill="freeze"/></circle>'
    )

    # ---- footer ----
    out.append(
        f'<text x="{X0}" y="{H - 12}" font-size="10" fill="{text_c}" '
        f'font-family="{C.FONT}">cumulative across all public repositories · '
        f'{start.isoformat()} → {end.isoformat()}</text>'
    )
    out.append(
        f'<text x="{X1}" y="{H - 12}" font-size="10" fill="{text_c}" text-anchor="end" '
        f'font-family="{C.FONT}">{prof.get("totals", {}).get("forks", 0)} forks</text>'
    )
    out.append("</svg>")
    return "".join(out)


def main():
    for theme in ("light", "dark"):
        C.save_svg(os.path.join(C.ASSETS, f"star-history-{theme}.svg"), build(theme))


if __name__ == "__main__":
    main()
