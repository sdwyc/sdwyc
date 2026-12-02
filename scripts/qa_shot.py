"""Render an SVG at a given animation time to PNG (for visual QA only, not shipped).

Usage: python3 qa_shot.py <svg> <seconds> <width> <height> <out.png>
"""
import os
import re
import subprocess
import sys
import tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main():
    svg_path, t, w, h, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
    bg = sys.argv[6] if len(sys.argv) > 6 else "#fff"
    svg = open(svg_path, encoding="utf-8").read()
    svg = re.sub(r'^<\?xml[^>]*\?>', "", svg)
    html = f"""<!doctype html><html><body style="margin:0;background:{bg}">
{svg}
<script>
  window.onload = () => {{
    const s = document.querySelector('svg');
    s.pauseAnimations();
    s.setCurrentTime({t});
  }};
</script></body></html>"""
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.write(html)
    tmp.close()
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--force-device-scale-factor=2", f"--window-size={w},{h}",
         f"--screenshot={out}", "--virtual-time-budget=1500", tmp.name],
        check=True, capture_output=True,
    )
    os.unlink(tmp.name)
    print(out)


if __name__ == "__main__":
    main()
