"""Build every asset: fetch data (optional) then regenerate all SVGs."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def run(script):
    print(f"\n▶ {script}")
    subprocess.run([sys.executable, os.path.join(HERE, script)], check=True)


def main():
    offline = "--offline" in sys.argv
    if not offline:
        run("fetch_github.py")
    else:
        print("▶ fetch_github.py (skipped, --offline)")
    for script in (
        "gen_snake.py",
        "gen_lang_trophy.py",
        "gen_contributions.py",
        "gen_repo_cards.py",
        "gen_interests.py",
        "gen_metrics.py",
        "gen_star_history.py",
    ):
        run(script)
    total = 0
    for name in sorted(os.listdir(os.path.join(ROOT, "assets"))):
        total += os.path.getsize(os.path.join(ROOT, "assets", name))
    print(f"\n✓ done — {total / 1024:.0f} KB of assets in assets/")


if __name__ == "__main__":
    main()
