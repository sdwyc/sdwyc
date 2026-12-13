"""Generate placeholder GIFs for the interests grid.

The four tiles are meant to be replaced by real clips later; these are
composed procedurally so the grid never shows a broken image on the profile.
Pure stdlib: a tiny raster canvas plus a GIF89a encoder (real LZW, with a
compact palette) - no Pillow, no ImageMagick.

Usage:  python3 gen_interests.py
"""

import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

WD, HT = 320, 180
OUT_DIR = os.path.join(C.ASSETS, "interests")

BG = (20, 24, 31)
DOT = (30, 36, 45)
EDGE = (48, 54, 61)
ACCENT = (163, 113, 247)
ACCENT2 = (201, 163, 255)
DIM = (90, 98, 112)
LABEL = (139, 148, 158)
WHITE = (230, 237, 243)

# 5x7 bitmap font, only the letters the labels need
FONT = {
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    " ": ["00000"] * 7,
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = [bg] * (w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = color

    def rect(self, x, y, w, h, color):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.set(xx, yy, color)

    def hline(self, x1, x2, y, color):
        for x in range(int(min(x1, x2)), int(max(x1, x2)) + 1):
            self.set(x, y, color)

    def vline(self, x, y1, y2, color):
        for y in range(int(min(y1, y2)), int(max(y1, y2)) + 1):
            self.set(x, y, color)

    def line(self, x1, y1, x2, y2, color, thick=1):
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        dx, dy = abs(x2 - x1), -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        while True:
            for ox in range(thick):
                for oy in range(thick):
                    self.set(x1 + ox, y1 + oy, color)
            if x1 == x2 and y1 == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x1 += sx
            if e2 <= dx:
                err += dx
                y1 += sy

    def disc(self, cx, cy, r, color):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def ring(self, cx, cy, r, color, thick=1.6):
        inner = (r - thick) ** 2
        outer = r * r
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                d = (x - cx) ** 2 + (y - cy) ** 2
                if inner <= d <= outer:
                    self.set(x, y, color)

    def arc(self, cx, cy, r, a0, a1, color, step=0.02, thick=1):
        import math
        a = a0
        while a <= a1:
            for t in range(thick):
                x = cx + math.cos(a) * (r - t)
                y = cy + math.sin(a) * (r - t)
                self.set(int(round(x)), int(round(y)), color)
            a += step

    def text(self, x, y, s, color, scale=2, spacing=2):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch)
            if glyph:
                for r, row in enumerate(glyph):
                    for c, bit in enumerate(row):
                        if bit == "1":
                            self.rect(cx + c * scale, y + r * scale, scale, scale, color)
            cx += (5 + spacing) * scale


def frame(topic, pulse):
    cv = Canvas(WD, HT, BG)
    # dotted backdrop
    for y in range(12, HT - 12, 18):
        for x in range(12, WD - 12, 18):
            cv.rect(x, y, 2, 2, DOT)
    # dashed frame
    step, dash = 12, 7
    for x in range(6, WD - 6, step):
        cv.hline(x, min(x + dash, WD - 7), 6, EDGE)
        cv.hline(x, min(x + dash, WD - 7), HT - 7, EDGE)
    for y in range(6, HT - 6, step):
        cv.vline(6, y, min(y + dash, HT - 7), EDGE)
        cv.vline(WD - 7, y, min(y + dash, HT - 7), EDGE)

    cx, cy = WD // 2, 80
    accent = ACCENT2 if pulse else ACCENT

    if topic == "offroad-navigation":
        # rolling terrain + rover
        pts = [(cx - 78, cy + 22), (cx - 52, cy + 2), (cx - 28, cy + 14),
               (cx - 2, cy - 10), (cx + 24, cy + 6), (cx + 50, cy - 6), (cx + 78, cy + 18)]
        for a, b in zip(pts, pts[1:]):
            cv.line(a[0], a[1], b[0], b[1], accent, thick=3)
        cv.line(cx - 2, cy - 10, cx - 14, cy - 30, accent, thick=3)
        cv.line(cx - 14, cy - 30, cx + 2, cy - 34, accent, thick=3)
        cv.disc(cx - 12, cy - 34, 3, ACCENT2)
        cv.disc(cx - 20, cy + 6, 4, DIM)
        cv.disc(cx + 12, cy + 4, 4, DIM)
    elif topic == "slam":
        cv.disc(cx, cy + 26, 5, accent)
        for r in (16, 28, 40):
            cv.arc(cx, cy + 26, r, -2.45, -0.69, accent if r % 16 else ACCENT2, thick=2)
        cv.line(cx, cy + 26, cx + 34, cy - 14, ACCENT2, thick=2)
        cv.disc(cx + 34, cy - 14, 4, ACCENT2)
    elif topic == "3d-reconstruction":
        w, h = 46, 26
        top = [(cx, cy - 38), (cx + w, cy - 24), (cx, cy - 10), (cx - w, cy - 24)]
        for i in range(4):
            a, b = top[i], top[(i + 1) % 4]
            cv.line(a[0], a[1], b[0], b[1], accent, thick=2)
        for p in (top[0], top[1], top[2], top[3]):
            cv.line(p[0], p[1], p[0], p[1] + h + 14, accent if p in (top[1], top[2]) else DIM,
                    thick=2)
        for i in (1, 2, 3):
            cv.line(top[i][0], top[i][1] + h + 14, top[(i + 1) % 4][0],
                    top[(i + 1) % 4][1] + h + 14, accent if i < 3 else DIM, thick=2)
    else:  # path-planning
        span = 30
        for gy in range(-1, 2):
            cv.hline(cx - span, cx + span, cy + gy * span, DOT)
        for gx in range(-1, 2):
            cv.vline(cx + gx * span, cy - span, cy + span, DOT)
        path = [(cx - span, cy + span), (cx - span, cy), (cx, cy), (cx, cy - span),
                (cx + span, cy - span)]
        for a, b in zip(path, path[1:]):
            cv.line(a[0], a[1], b[0], b[1], accent, thick=3)
        cv.disc(path[0][0], path[0][1], 4, DIM)
        cv.disc(path[-1][0], path[-1][1], 5, ACCENT2)

    # label
    label = {"offroad-navigation": "OFFROAD", "slam": "SLAM",
             "3d-reconstruction": "3D", "path-planning": "PATH"}[topic]
    tw = (len(label) * 7 - 2) * 2
    cv.text(WD // 2 - tw // 2, 132, label, LABEL, scale=2, spacing=2)
    # corner pulse dot
    cv.disc(WD - 26, 26, 5, accent)
    return cv


# ---- GIF encoding --------------------------------------------------------
class BitWriter:
    def __init__(self):
        self.buf = bytearray()
        self.cur = 0
        self.nbits = 0

    def write(self, code, size):
        self.cur |= code << self.nbits
        self.nbits += size
        while self.nbits >= 8:
            self.buf.append(self.cur & 0xFF)
            self.cur >>= 8
            self.nbits -= 8

    def flush(self):
        if self.nbits:
            self.buf.append(self.cur & 0xFF)
            self.cur, self.nbits = 0, 0
        return bytes(self.buf)


def lzw(indices, min_code_size):
    clear = 1 << min_code_size
    end = clear + 1
    out = BitWriter()
    size = min_code_size + 1
    table = {(i,): i for i in range(clear)}
    nxt = end + 1
    out.write(clear, size)
    word = ()
    for k in indices:
        cand = word + (k,)
        if cand in table:
            word = cand
        else:
            out.write(table[word], size)
            if nxt < 4096:
                table[cand] = nxt
                nxt += 1
                if nxt > (1 << size) and size < 12:
                    size += 1
            else:
                out.write(clear, size)
                table = {(i,): i for i in range(clear)}
                nxt = end + 1
                size = min_code_size + 1
            word = (k,)
    if word:
        out.write(table[word], size)
    out.write(end, size)
    return out.flush()


def sub_blocks(data):
    out = bytearray()
    for i in range(0, len(data), 255):
        chunk = data[i:i + 255]
        out.append(len(chunk))
        out += chunk
    out.append(0)
    return bytes(out)


def gif_bytes(frames, delay=60):
    colors, index = {}, {}
    for cv in frames:
        for c in cv.px:
            if c not in colors:
                colors[c] = len(colors)
    n = 1
    while (1 << n) < len(colors):
        n += 1
    n = max(2, n)
    pal = [colors and (0, 0, 0)] * (1 << n)
    pal = [(0, 0, 0)] * (1 << n)
    for c, i in colors.items():
        pal[i] = c

    out = bytearray(b"GIF89a")
    out += struct.pack("<HHBBB", WD, HT, 0xF0 | (n - 1), 0, 0)
    for r, g, b in pal:
        out += bytes((r, g, b))
    out += b"\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00"

    for cv in frames:
        data = [colors[c] for c in cv.px]
        out += b"\x21\xF9\x04" + bytes((0x04, delay & 0xFF, delay >> 8, 0, 0))
        out += b"\x2C" + struct.pack("<HHHH", 0, 0, WD, HT) + b"\x00"
        out.append(max(2, n))
        out += sub_blocks(lzw(data, max(2, n)))
    out += b"\x3B"
    return bytes(out)


TOPICS = ["offroad-navigation", "slam", "3d-reconstruction", "path-planning"]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    force = "--force" in sys.argv
    for topic in TOPICS:
        path = os.path.join(OUT_DIR, f"{topic}.gif")
        if os.path.exists(path) and not force:
            print(f"  kept {os.path.relpath(path, C.ROOT)} (already present)")
            continue
        data = gif_bytes([frame(topic, False), frame(topic, True)])
        with open(path, "wb") as fh:
            fh.write(data)
        print(f"  wrote {os.path.relpath(path, C.ROOT):<46}{len(data) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
