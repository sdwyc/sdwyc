"""Shared helpers for the profile asset generators (stdlib only)."""

import json
import os
import urllib.error
import urllib.request

USER = "sdwyc"
API = "https://api.github.com"
GRAPHQL = "https://api.github.com/graphql"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
ASSETS = os.path.join(ROOT, "assets")

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


def token():
    return os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""


def _request(url, data=None, headers=None):
    hdrs = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "sdwyc-profile-builder",
    }
    tok = token()
    if tok:
        hdrs["Authorization"] = ("bearer " if data else "token ") + tok
    if headers:
        hdrs.update(headers)
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=hdrs)
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode())


def get(url, headers=None):
    return _request(url, None, headers)


def graphql(query):
    return _request(GRAPHQL, {"query": query})


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def save_svg(path, svg):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(svg)
    size = len(svg.encode("utf-8"))
    print(f"  wrote {os.path.relpath(path, ROOT):<48} {size / 1024:6.1f} KB")
    return size


def esc(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def svg_open(width, height, label):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}" '
        f'font-family="{FONT}">'
    )


# GitHub-ish green scale, light / dark
LEVELS = {
    "light": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
    "dark": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
}
TEXT = {"light": "#57606a", "dark": "#7d8590"}
BORDER = {"light": "#d8dee4", "dark": "#30363d"}
PANEL = {"light": "#ffffff", "dark": "#0d1117"}

LANG_COLORS = {
    "C++": "#f34b7d",
    "C": "#555555",
    "Python": "#3572A5",
    "CMake": "#DA3434",
    "Lua": "#000080",
    "HTML": "#e34c26",
    "Java": "#b07219",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Shell": "#89e051",
    "MATLAB": "#e16737",
    "Makefile": "#427819",
    "Dockerfile": "#384d54",
    "Jupyter Notebook": "#DA5B0B",
    "TeX": "#3D6117",
}


def lang_color(name):
    return LANG_COLORS.get(name, "#8b949e")
