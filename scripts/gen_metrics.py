"""Seed SVG for the metrics embed (lowlighter/metrics style).

The real card is produced by .github/workflows/metrics.yml with
lowlighter/metrics and committed to assets/metrics-{light,dark}.svg.
This generator only fills the slot when that file is missing, so a daily
build never clobbers the authentic output. Use --force to overwrite.

Usage:  python3 gen_metrics.py [--force]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

W, H = 830, 176


def group(out, x, y, title, rows, theme):
    title_c = "#57606a" if theme == "light" else "#7d8590"
    label_c = "#57606a" if theme == "light" else "#9198a1"
    value_c = "#1f2328" if theme == "light" else "#e6edf3"
    out.append(
        f'<text x="{x}" y="{y}" font-size="10" font-weight="700" letter-spacing="1.3" '
        f'fill="{title_c}" font-family="{C.FONT}">{title}</text>'
    )
    yy = y + 22
    for label, value in rows:
        out.append(
            f'<text x="{x}" y="{yy}" font-size="11.5" fill="{label_c}" '
            f'font-family="{C.FONT}">{C.esc(label)}</text>'
        )
        out.append(
            f'<text x="{x + 236}" y="{yy}" font-size="12" font-weight="600" fill="{value_c}" '
            f'text-anchor="end" font-family="{C.MONO}">{C.esc(value)}</text>'
        )
        yy += 21


def build(theme):
    prof = C.load_json(os.path.join(C.DATA, "profile.json")) or {}
    contrib = C.load_json(os.path.join(C.DATA, "contributions.json")) or {}
    totals = prof.get("totals", {})
    langs = prof.get("languages", [])[:3]

    bg = "#ffffff" if theme == "light" else "#0d1117"
    border = "#d1d9e0" if theme == "light" else "#30363d"
    muted = "#57606a" if theme == "light" else "#7d8590"
    title_c = "#1f2328" if theme == "light" else "#e6edf3"

    out = [C.svg_open(W, H, "GitHub metrics for sdwyc")]
    out.append(
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{bg}" '
        f'stroke="{border}"/>'
    )
    out.append(f'<path d="M8 0.5 H0.5 V{H - 0.5} H8 Z" fill="#a371f7"/>')
    out.append(
        f'<text x="22" y="32" font-size="15.5" font-weight="600" fill="{title_c}" '
        f'font-family="{C.FONT}">Metrics for {prof.get("login", "sdwyc")}</text>'
    )
    out.append(
        f'<text x="{W - 18}" y="31" font-size="10.5" fill="{muted}" text-anchor="end" '
        f'font-family="{C.FONT}">user metrics · refreshed daily</text>'
    )
    out.append(f'<path d="M0.5 46 H{W - 0.5}" stroke="{border}"/>')

    group(out, 22, 70, "BASE", [
        ("Repositories", str(totals.get("repos", "—"))),
        ("Stars earned", str(totals.get("stars", "—"))),
        ("Forks", str(totals.get("forks", "—"))),
    ], theme)
    group(out, 300, 70, "ACTIVITY", [
        ("Contributions", str(contrib.get("total", "—"))),
        ("Commits", str(contrib.get("commits", "—"))),
        ("Longest streak", f'{contrib.get("longest_streak", "—")} d'),
    ], theme)
    group(out, 578, 70, "CODE", [
        (lang["name"], f'{lang["pct"]:.1f}%') for lang in langs
    ], theme)

    out.append(
        f'<text x="22" y="{H - 14}" font-size="9.5" fill="{muted}" font-family="{C.FONT}">'
        f'Live snapshot of the GitHub API · replaced daily by the Metrics workflow</text>'
    )
    out.append(
        f'<text x="{W - 18}" y="{H - 14}" font-size="9.5" fill="{muted}" text-anchor="end" '
        f'font-family="{C.MONO}">github.com/sdwyc</text>'
    )
    out.append("</svg>")
    return "".join(out)


def main():
    force = "--force" in sys.argv
    for theme in ("light", "dark"):
        path = os.path.join(C.ASSETS, f"metrics-{theme}.svg")
        if os.path.exists(path) and not force:
            print(f"  kept {os.path.relpath(path, C.ROOT)} (already present)")
            continue
        C.save_svg(path, build(theme))


if __name__ == "__main__":
    main()
