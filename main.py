#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone — ronde 3.

Draws a fake iPhone lock screen: it is 11:47 AM and everything has already
gone wrong — 12 missed calls from Mom, a job interview that started 2 hours
ago, the boss asking WHERE ARE YOU, a bank balance of $0.37, a 3:12 AM
"u up?" from the ex, and 1% battery.

Pure stdlib (no Pillow, no system fonts): a hand-made 5x7 bitmap font is
rasterised onto an RGB canvas and the canvas is written out as a PNG with
per-row filters and zlib level 9. The output is fully deterministic:
running this program twice produces byte-identical files.

Writes /output/entry.png (768x1024, well under the 1 MiB / 1024x1024 gate).
"""

import hashlib
import os
import struct
import zlib

W, H = 768, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits, '1' = ink. Hand-made, kept small on purpose.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
}

WHITE = (255, 255, 255)
DIM = (235, 235, 245)          # slightly dimmed white for secondary text
RED = (255, 69, 58)            # low-battery red
GREEN = (52, 199, 89)          # phone / messages green
BLUE = (0, 122, 255)           # iMessage blue
PURPLE = (175, 82, 222)        # ex purple
CALRED = (255, 59, 48)         # calendar red
DARK = (28, 28, 30)            # wallet icon


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = rgb

    def blend(self, x, y, rgb, a):
        """Paint rgb over the pixel with opacity a (0..1)."""
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            i = (y * self.w + x) * 3
            if a >= 1:
                self.px[i], self.px[i + 1], self.px[i + 2] = rgb
            else:
                for c in range(3):
                    self.px[i + c] = int(rgb[c] * a + self.px[i + c] * (1 - a))

    def fill_rect(self, x0, y0, x1, y1, rgb, a=1.0):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.blend(x, y, rgb, a)

    def fill_circle(self, cx, cy, r, rgb, a=1.0):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.blend(x, y, rgb, a)

    def fill_rounded_rect(self, x0, y0, x1, y1, r, rgb, a=1.0):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                dx = max(x0 + r - x, 0, x - (x1 - r - 1))
                dy = max(y0 + r - y, 0, y - (y1 - r - 1))
                if dx * dx + dy * dy <= r * r:
                    self.blend(x, y, rgb, a)

    def outline_rounded_rect(self, x0, y0, x1, y1, r, rgb, a=1.0, t=2):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                dx = max(x0 + r - x, 0, x - (x1 - r - 1))
                dy = max(y0 + r - y, 0, y - (y1 - r - 1))
                d = (dx * dx + dy * dy) ** 0.5
                if d <= r and d >= r - t:
                    self.blend(x, y, rgb, a)

    def fill_poly(self, pts, rgb, a=1.0):
        """Scanline fill for a simple polygon (list of (x, y))."""
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for k in range(n):
                x1, y1 = pts[k]
                x2, y2 = pts[(k + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(xs[k])), min(self.w, int(xs[k + 1]) + 1)):
                    self.blend(x, y, rgb, a)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def _draw_glyph_bits(cv, x, y, ch, scale, rgb, bold=False):
    """Stamp one glyph's inked pixels onto a canvas (no anti-aliasing)."""
    shift = max(1, scale // 3) if bold else 0
    glyph = FONT.get(ch, FONT["?"])
    for row in range(7):
        bits = glyph[row]
        for col in range(5):
            if bits[col] == "1":
                for dx in range(scale):
                    for dy in range(scale):
                        cv.set(x + col * scale + dx, y + row * scale + dy, rgb)
                        if shift:
                            cv.set(x + col * scale + dx + shift,
                                   y + row * scale + dy, rgb)


def draw_text(cv, x, y, s, scale, rgb, bold=False):
    """Draw text with 2x supersampling, so edges look smooth like a real
    phone font instead of blocky pixels. Returns the x just past the text."""
    tw = text_width(s, scale)
    th = 7 * scale
    tmp = Canvas(tw * 2 + 4, th * 2 + 4)
    cx = 0
    for ch in s:
        _draw_glyph_bits(tmp, cx, 0, ch, scale * 2, WHITE, bold=bold)
        cx += 12 * scale
    for oy in range(th):
        for ox in range(tw):
            cov = 0
            for dy in range(2):
                base = ((oy * 2 + dy) * tmp.w + ox * 2) * 3
                for dx in range(2):
                    i = base + dx * 3
                    if tmp.px[i] or tmp.px[i + 1] or tmp.px[i + 2]:
                        cov += 1
            if cov:
                cv.blend(x + ox, y + oy, rgb, cov / 4.0)
    return x + tw


def draw_text_centered(cv, cx, y, s, scale, rgb, bold=False):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, rgb, bold)


# ---------------------------------------------------------------- wallpaper
def paint_wallpaper(cv):
    # Dusk gradient: deep indigo -> violet -> magenta -> warm orange horizon.
    stops = [
        (0.00, (24, 18, 66)),
        (0.35, (76, 29, 149)),
        (0.62, (157, 23, 77)),
        (0.85, (217, 70, 60)),
        (1.00, (249, 115, 22)),
    ]
    for y in range(H):
        t = y / (H - 1)
        for k in range(len(stops) - 1):
            t0, c0 = stops[k]
            t1, c1 = stops[k + 1]
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0) if t1 > t0 else 0
                rgb = tuple(int(c0[i] + (c1[i] - c0[i]) * f) for i in range(3))
                break
        else:
            rgb = stops[-1][1]
        cv.fill_rect(0, y, W, y + 1, rgb)
    # Soft light blobs so the gradient feels like a photo wallpaper.
    blobs = [
        (150, 180, 260, (255, 190, 120), 0.20),
        (640, 420, 220, (255, 120, 180), 0.16),
        (330, 700, 300, (140, 120, 255), 0.14),
        (700, 900, 200, (255, 200, 90), 0.18),
    ]
    for cx, cy, r, rgb, a in blobs:
        for y in range(max(0, cy - r), min(H, cy + r)):
            for x in range(max(0, cx - r), min(W, cx + r)):
                d2 = ((x - cx) ** 2 + (y - cy) ** 2) / (r * r)
                if d2 < 1:
                    cv.blend(x, y, rgb, a * (1 - d2))


# ---------------------------------------------------------------- status bar
def paint_status_bar(cv):
    draw_text(cv, 40, 16, "9:41", 2, WHITE, bold=True)
    # Signal bars (4 ascending).
    bx = 560
    for k, bh in enumerate((6, 9, 12, 15)):
        cv.fill_rect(bx + k * 7, 30 - bh, bx + k * 7 + 4, 30, WHITE)
    # Wi-Fi: three arcs fanning up-right of the bars.
    import math
    wx, wy = 610, 30
    for r in (7, 12, 17):
        for deg in range(-50, 51, 4):
            a = math.radians(deg - 90)
            cv.fill_rect(int(wx + r * math.cos(a)) - 1, int(wy + r * math.sin(a)) - 1,
                         int(wx + r * math.cos(a)) + 1, int(wy + r * math.sin(a)) + 1,
                         WHITE)
    cv.fill_circle(wx, wy, 2, WHITE)
    # Low battery: red "1%" + outline with a sliver of red fill.
    draw_text(cv, 648, 16, "1%", 2, RED, bold=True)
    cv.outline_rounded_rect(688, 15, 726, 29, 4, WHITE, a=0.9, t=2)
    cv.fill_rect(690, 17, 693, 27, RED)
    cv.fill_rect(727, 19, 730, 25, WHITE)


# ---------------------------------------------------------------- lock + clock
def paint_lock_and_clock(cv):
    # Small padlock above the date.
    cx = W // 2
    cv.fill_rounded_rect(cx - 14, 66, cx + 14, 88, 5, WHITE)
    cv.fill_rect(cx - 2, 74, cx + 2, 82, (60, 30, 90))
    # Shackle: two verticals + top bar.
    cv.fill_rect(cx - 10, 56, cx - 5, 68, WHITE)
    cv.fill_rect(cx + 5, 56, cx + 10, 68, WHITE)
    cv.fill_rect(cx - 10, 54, cx + 10, 59, WHITE)
    draw_text_centered(cv, cx, 96, "Friday, December 6", 3, WHITE)
    draw_text_centered(cv, cx, 126, "11:47", 13, WHITE, bold=True)


# ---------------------------------------------------------------- notifications
def paint_notification(cv, y, h, icon_rgb, icon_letter, label, when,
                       lines):
    """One iOS-style notification card. lines: list of (text, bold)."""
    x0, x1 = 24, W - 24
    cv.fill_rounded_rect(x0, y, x1, y + h, 26, (20, 16, 40), a=0.48)
    cv.outline_rounded_rect(x0, y, x1, y + h, 26, WHITE, a=0.22, t=2)
    # App icon: rounded square with a white letter.
    ix, iy = x0 + 20, y + 20
    cv.fill_rounded_rect(ix, iy, ix + 62, iy + 62, 14, icon_rgb)
    lw = text_width(icon_letter, 6)
    draw_text(cv, ix + (62 - lw) // 2, iy + 10, icon_letter, 6, WHITE, bold=True)
    # Label (left) + time (right).
    tx = ix + 78
    draw_text(cv, tx, y + 20, label, 3, DIM, bold=True)
    tw = text_width(when, 2)
    draw_text(cv, x1 - 20 - tw, y + 22, when, 2, DIM)
    # Message lines.
    ly = y + 50
    for text, bold in lines:
        draw_text(cv, tx, ly, text, 3, WHITE, bold=bold)
        ly += 28


def paint_notifications(cv):
    y = 246
    paint_notification(cv, y, 122, GREEN, "M", "MOM", "now", [
        ("12 missed calls", True),
        ("Call me back NOW.", False),
    ])
    y += 136
    paint_notification(cv, y, 122, CALRED, "6", "CALENDAR", "2h ago", [
        ("Job interview", True),
        ("Started 2 hours ago", False),
    ])
    y += 136
    paint_notification(cv, y, 122, BLUE, "B", "BOSS", "1h ago", [
        ("Meeting started.", False),
        ("WHERE ARE YOU??", True),
    ])
    y += 136
    paint_notification(cv, y, 122, DARK, "$", "BANK", "now", [
        ("Balance: $0.37", True),
        ("Payment declined.", False),
    ])
    y += 136
    paint_notification(cv, y, 96, PURPLE, "E", "EX", "3:12 AM", [
        ("u up?", True),
    ])


# ---------------------------------------------------------------- bottom
def paint_bottom(cv):
    # Flashlight (left) and camera (right) quick-action circles.
    for cx in (92, W - 92):
        cv.fill_circle(cx, 942, 32, (20, 16, 40), a=0.48)
        cv.fill_circle(cx, 942, 32, WHITE, a=0.0)
    # Flashlight bolt.
    bolt = [(88, 922), (98, 922), (92, 940), (100, 940), (84, 964),
            (90, 946), (82, 946)]
    cv.fill_poly(bolt, WHITE)
    # Camera: body + lens.
    ccx = W - 92
    cv.fill_rounded_rect(ccx - 15, 932, ccx + 15, 954, 5, WHITE)
    cv.fill_circle(ccx, 943, 7, (20, 16, 40))
    cv.fill_circle(ccx, 943, 4, WHITE)
    cv.fill_rect(ccx - 6, 928, ccx + 6, 933, WHITE)
    # Home indicator.
    cv.fill_rounded_rect(W // 2 - 67, 1000, W // 2 + 67, 1005, 3, WHITE)


# ---------------------------------------------------------------- PNG writer
def png_chunk(ctype, data):
    chunk = ctype + data
    return struct.pack(">I", len(data)) + chunk + struct.pack(
        ">I", zlib.crc32(chunk) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytes(cv.px)
    stride = W * 3
    prev = bytes(stride)
    out = bytearray()
    for y in range(H):
        row = raw[y * stride:(y + 1) * stride]
        # Candidate filters: 0 None, 1 Sub, 2 Up. Pick the smallest
        # sum of absolute signed-byte values (deterministic).
        cands = []
        cands.append(bytes(row))
        sub = bytes((row[i] - (row[i - 3] if i >= 3 else 0)) & 0xFF
                    for i in range(stride))
        cands.append(sub)
        up = bytes((row[i] - prev[i]) & 0xFF for i in range(stride))
        cands.append(up)
        best = min(range(3),
                   key=lambda f: sum(b if b < 128 else 256 - b
                                     for b in cands[f]))
        out.append(best)
        out += cands[best]
        prev = row
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr)
            + png_chunk(b"IDAT", zlib.compress(bytes(out), 9))
            + png_chunk(b"IEND", b""))


def main():
    cv = Canvas(W, H)
    paint_wallpaper(cv)
    paint_status_bar(cv)
    paint_lock_and_clock(cv)
    paint_notifications(cv)
    paint_bottom(cv)
    data = encode_png(cv)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    os.chmod(OUT, 0o644)
    print(f"wrote {OUT}: {len(data)} bytes, {W}x{H}")
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
