#!/usr/bin/env python3
"""The World Today -- one-page newspaper for Friday 27 November 2026.

Draws a 1024x1024 front page with the Python standard library only and
writes it as a deterministic PNG. No network, no fonts on disk: every
letter comes from a small 5x7 bitmap table defined below.
"""

import os
import struct
import zlib

PAGE_W = 1024
PAGE_H = 1024

PAPER = (253, 248, 238)
INK = (24, 22, 20)
SOFT_INK = (74, 68, 62)
RED = (178, 34, 28)
GOLD = (198, 148, 32)
LINE = (24, 22, 20)
CARD = (255, 255, 255)

# ---------------------------------------------------------------- font
# Each glyph is seven rows of five bits, top row first. Bit 4 is the
# leftmost pixel. Lower-case letters reuse the upper-case drawing.
_G = {
    "A": (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "B": (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    "C": (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "D": (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    "E": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "F": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    "G": (0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    "H": (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "I": (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "J": (0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    "K": (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    "L": (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "M": (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    "N": (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "O": (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "P": (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    "Q": (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    "R": (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "S": (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "T": (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "U": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "V": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    "W": (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001),
    "X": (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    "Y": (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    "Z": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    "0": (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    "3": (0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    "4": (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    "6": (0b01110, 0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00001, 0b01110),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0b01100, 0b01100),
    ",": (0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    "'": (0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
    '"': (0b01010, 0b01010, 0, 0, 0, 0, 0),
    ":": (0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    ";": (0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000),
    "!": (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    "?": (0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100),
    "-": (0, 0, 0, 0b01110, 0, 0, 0),
    "+": (0, 0b00100, 0b00100, 0b01110, 0b00100, 0b00100, 0),
    "%": (0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    "(": (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ")": (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    "/": (0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    "&": (0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
    "$": (0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100),
    "=": (0, 0, 0b01110, 0, 0b01110, 0, 0),
    "<": (0b00010, 0b00100, 0b01000, 0b10000, 0b01000, 0b00100, 0b00010),
    ">": (0b01000, 0b00100, 0b00010, 0b00001, 0b00010, 0b00100, 0b01000),
    "_": (0, 0, 0, 0, 0, 0, 0b11111),
    "*": (0, 0b00100, 0b10101, 0b01110, 0b10101, 0b00100, 0),
}

CHAR_W = 5
CHAR_H = 7


def glyph_rows(ch):
    return _G.get(ch.upper(), _G.get(ch, (0, 0, 0, 0, 0, 0, 0)))


def text_width(text, scale):
    return len(text) * (CHAR_W + 1) * scale - scale


def wrap_words(text, max_w, scale):
    unit = (CHAR_W + 1) * scale
    out = []
    line = ""
    for word in text.split(" "):
        trial = word if not line else line + " " + word
        if len(trial) * unit - scale <= max_w or not line:
            line = trial
        else:
            out.append(line)
            line = word
    if line:
        out.append(line)
    return out


# ---------------------------------------------------------------- canvas
class Sheet:
    """A plain RGB pixel buffer with a handful of drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.paint(0, 0, w, h, bg)

    def dot(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = colour

    def paint(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                j = base + (xx - x0) * 3
                self.px[j], self.px[j + 1], self.px[j + 2] = colour

    def frame(self, x, y, w, h, colour, thick=2):
        self.paint(x, y, w, thick, colour)
        self.paint(x, y + h - thick, w, thick, colour)
        self.paint(x, y, thick, h, colour)
        self.paint(x + w - thick, y, thick, h, colour)

    def hline(self, x, y, length, colour, thick=1):
        self.paint(x, y, length, thick, colour)

    def vline(self, x, y, length, colour, thick=1):
        self.paint(x, y, thick, length, colour)

    def segment(self, x0, y0, x1, y1, colour, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.paint(x - thick // 2, y - thick // 2, thick, thick, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.dot(xx, yy, colour)

    def ring(self, cx, cy, r, colour, thick=2):
        for yy in range(cy - r - 1, cy + r + 2):
            for xx in range(cx - r - 1, cx + r + 2):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if abs(d - r) <= thick / 2.0:
                    self.dot(xx, yy, colour)

    def tri(self, ax, ay, bx, by, cx, cy, colour):
        top, bot = min(ay, by, cy), max(ay, by, cy)
        for yy in range(top, bot + 1):
            xs = []
            for (px, py), (qx, qy) in (((ax, ay), (bx, by)),
                                       ((bx, by), (cx, cy)),
                                       ((cx, cy), (ax, ay))):
                if py == qy:
                    continue
                if min(py, qy) <= yy < max(py, qy) or yy == bot and yy in (py, qy):
                    t = (yy - py) / (qy - py)
                    xs.append(px + t * (qx - px))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self.dot(xx, yy, colour)

    def glyph(self, ch, x, y, scale, colour):
        for row, bits in enumerate(glyph_rows(ch)):
            for col in range(CHAR_W):
                if bits >> (CHAR_W - 1 - col) & 1:
                    self.paint(x + col * scale, y + row * scale,
                               scale, scale, colour)

    def write(self, text, x, y, scale, colour):
        cx = x
        for ch in text:
            self.glyph(ch, cx, y, scale, colour)
            cx += (CHAR_W + 1) * scale

    def write_centred(self, text, cx, y, scale, colour):
        self.write(text, cx - text_width(text, scale) // 2, y, scale, colour)

    def write_wrapped(self, text, x, y, max_w, scale, colour, leading):
        lines = wrap_words(text, max_w, scale)
        for i, line in enumerate(lines):
            self.write(line, x, y + i * leading, scale, colour)
        return len(lines)


# ---------------------------------------------------------------- pictograms
def icon_drone(s, cx, cy, c):
    s.paint(cx - 34, cy - 6, 68, 12, c)
    s.paint(cx - 6, cy - 14, 12, 30, c)
    for sx in (-34, 34):
        s.segment(cx + sx, cy, cx + sx, cy - 16, c, 3)
        s.segment(cx + sx - 12, cy - 18, cx + sx + 12, cy - 18, c, 3)
    s.disc(cx, cy + 2, 5, GOLD)
    s.segment(cx - 52, cy + 18, cx - 40, cy + 26, RED, 3)
    s.segment(cx + 52, cy + 18, cx + 40, cy + 26, RED, 3)


def icon_ship(s, cx, cy, c):
    s.tri(cx - 46, cy - 2, cx + 46, cy - 2, cx + 34, cy + 20, c)
    s.paint(cx - 46, cy - 4, 92, 6, c)
    s.vline(cx, cy - 34, 34, c, 4)
    s.tri(cx, cy - 34, cx, cy - 16, cx + 26, cy - 24, RED)
    for wy in (cy + 26, cy + 32):
        s.segment(cx - 52, wy, cx - 20, wy, c, 2)
        s.segment(cx - 8, wy, cx + 24, wy, c, 2)
        s.segment(cx + 36, wy, cx + 54, wy, c, 2)


def icon_europe(s, cx, cy, c):
    s.ring(cx, cy, 22, c, 3)
    for k in range(12):
        import math
        a = k * math.pi / 6.0
        s.disc(int(cx + 22 * math.cos(a)), int(cy + 22 * math.sin(a)), 3, GOLD)
    s.disc(cx, cy, 5, GOLD)


def icon_shield(s, cx, cy, c):
    s.paint(cx - 24, cy - 24, 48, 30, (38, 90, 180))
    s.tri(cx - 24, cy + 6, cx + 24, cy + 6, cx, cy + 30, (242, 196, 32))
    s.frame(cx - 24, cy - 24, 48, 54, c, 2)
    s.paint(cx - 3, cy - 24, 6, 54, CARD)


def icon_storm(s, cx, cy, c):
    s.disc(cx - 22, cy - 6, 14, c)
    s.disc(cx, cy - 12, 17, c)
    s.disc(cx + 22, cy - 6, 14, c)
    s.paint(cx - 34, cy - 6, 70, 14, c)
    s.segment(cx + 6, cy + 8, cx - 6, cy + 26, GOLD, 4)
    s.segment(cx - 6, cy + 26, cx + 4, cy + 26, GOLD, 4)
    s.segment(cx + 4, cy + 26, cx - 6, cy + 38, GOLD, 4)
    s.segment(cx - 34, cy + 30, cx - 28, cy + 38, c, 2)
    s.segment(cx + 30, cy + 30, cx + 36, cy + 38, c, 2)


def icon_chart(s, cx, cy, c):
    s.vline(cx - 46, cy - 26, 56, c, 3)
    s.hline(cx - 46, cy + 30, 96, c, 3)
    for bx, bh in ((-34, 14), (-12, 24), (10, 34)):
        s.paint(cx + bx, cy + 30 - bh, 16, bh, c)
    s.segment(cx - 44, cy - 8, cx - 4, cy - 22, RED, 4)
    s.segment(cx - 4, cy - 22, cx + 44, cy - 34, RED, 4)
    s.tri(cx + 44, cy - 34, cx + 30, cy - 34, cx + 44, cy - 20, RED)


def icon_scales(s, cx, cy, c):
    s.vline(cx, cy - 28, 52, c, 4)
    s.hline(cx - 34, cy - 28, 68, c, 4)
    s.hline(cx - 22, cy + 26, 44, c, 4)
    for sx in (-34, 34):
        s.segment(cx + sx, cy - 28, cx + sx, cy - 6, c, 2)
        s.tri(cx + sx - 14, cy - 6, cx + sx + 14, cy - 6, cx + sx, cy + 12, GOLD)
    s.disc(cx, cy - 30, 4, c)


def icon_globe(s, cx, cy, c):
    s.ring(cx, cy, 26, c, 3)
    s.hline(cx - 26, cy, 52, c, 2)
    s.hline(cx - 22, cy - 14, 44, c, 2)
    s.hline(cx - 22, cy + 14, 44, c, 2)
    s.vline(cx, cy - 26, 52, c, 2)
    s.segment(cx - 18, cy - 20, cx - 14, cy + 22, c, 2)
    s.segment(cx + 18, cy - 20, cx + 14, cy + 22, c, 2)


ICONS = {
    "drone": icon_drone,
    "ship": icon_ship,
    "europe": icon_europe,
    "shield": icon_shield,
    "storm": icon_storm,
    "chart": icon_chart,
    "scales": icon_scales,
    "globe": icon_globe,
}

STORIES = [
    {"tag": "KUWAIT", "colour": (178, 34, 28), "icon": "drone",
     "head": "DRONE ATTACK KILLS TWO IN KUWAIT",
     "body": "Two Italian technicians are killed in a drone attack. "
             "Italy and Kuwait blame Iran. Iran denies it."},
    {"tag": "GULF OF OMAN", "colour": (24, 68, 128), "icon": "ship",
     "head": "US DISABLES SHIP IN IRAN BLOCKADE",
     "body": "US forces disable the Palau-flagged Pacific Archer as it "
             "tries to run the Iran port blockade. Crew safe."},
    {"tag": "EUROPE", "colour": (38, 90, 180), "icon": "europe",
     "head": "EU SUMMIT ENDS WITH NO BUDGET DEAL",
     "body": "The EU summit ends with no deal on the 2028-2034 budget "
             "or the 45bn-euro loan for Ukraine."},
    {"tag": "UKRAINE", "colour": (198, 148, 32), "icon": "shield",
     "head": "ZELENSKY: PUTIN CAN'T BE A FRIEND",
     "body": "Zelensky tells the BBC Putin \"can't be a friend\" and warns "
             "US Patriot delays are costing lives."},
    {"tag": "UNITED STATES", "colour": (16, 110, 110), "icon": "storm",
     "head": "THANKSGIVING STORM CUTS POWER TO 1M",
     "body": "A Thanksgiving storm cuts power to nearly 1m customers. "
             "The 100th Macy's parade moves to Saturday."},
    {"tag": "MARKETS", "colour": (26, 128, 58), "icon": "chart",
     "head": "CHINA STOCKS SOAR MOST IN TWO YEARS",
     "body": "Chinese stocks jump the most in two years: Shanghai +3.7%, "
             "CSI 300 +4.2%, STAR 50 +15%."},
    {"tag": "KENYA", "colour": (122, 74, 24), "icon": "scales",
     "head": "CULT LEADER GUILTY OVER 123 DEATHS",
     "body": "Doomsday cult leader Paul Mackenzie is found guilty of the "
             "manslaughter of 123 followers."},
    {"tag": "UNITED NATIONS", "colour": (104, 52, 140), "icon": "globe",
     "head": "UN WARNS HUNGER TO WORSEN IN 16 HOTSPOTS",
     "body": "The FAO and WFP warn hunger will worsen in 16 hotspots, "
             "with famine risk in Sudan and South Sudan."},
]


# ---------------------------------------------------------------- page
def build_page():
    s = Sheet(PAGE_W, PAGE_H, PAPER)
    s.frame(10, 10, PAGE_W - 20, PAGE_H - 20, INK, 3)
    s.hline(10, 14, PAGE_W - 20, GOLD, 2)

    s.write_centred("THE WORLD TODAY", PAGE_W // 2, 30, 7, INK)
    s.hline(60, 92, PAGE_W - 120, INK, 2)
    s.write_centred("ONE DAY. THE WHOLE WORLD. IN ONE PAGE.",
                    PAGE_W // 2, 100, 2, SOFT_INK)

    # Red date ribbon.
    s.paint(212, 122, 600, 34, RED)
    s.write_centred("FRIDAY 27 NOVEMBER 2026", PAGE_W // 2, 131, 3, CARD)
    s.write_centred("EIGHT STORIES FROM AROUND THE WORLD",
                    PAGE_W // 2, 162, 2, SOFT_INK)

    grid_x, grid_y = 24, 188
    cell_w, cell_h, gap_x, gap_y = 480, 196, 16, 6
    for idx, story in enumerate(STORIES):
        col, row = idx % 2, idx // 2
        x = grid_x + col * (cell_w + gap_x)
        y = grid_y + row * (cell_h + gap_y)
        colour = story["colour"]
        s.paint(x, y, cell_w, cell_h, CARD)
        s.frame(x, y, cell_w, cell_h, LINE, 2)
        s.paint(x, y, cell_w, 6, colour)
        s.write(story["tag"], x + 14, y + 14, 2, colour)
        s.disc(x + cell_w - 26, y + 22, 11, colour)
        s.write_centred(str(idx + 1), x + cell_w - 26, y + 15, 2, CARD)
        ICONS[story["icon"]](s, x + cell_w // 2, y + 56, colour)
        s.write_wrapped(story["head"], x + 14, y + 88, cell_w - 28, 3,
                        INK, 24)
        s.write_wrapped(story["body"], x + 14, y + 140, cell_w - 28, 2,
                        SOFT_INK, 15)

    s.write_centred("THE WORLD TODAY  -  FRIDAY 27 NOVEMBER 2026",
                    PAGE_W // 2, 1004, 1, SOFT_INK)
    return s


# ---------------------------------------------------------------- png
def _chunk(kind, payload):
    out = struct.pack(">I", len(payload)) + kind + payload
    out += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    return out


def encode_png(sheet):
    raw = bytearray()
    stride = sheet.w * 3
    for yy in range(sheet.h):
        raw.append(0)
        raw += sheet.px[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", sheet.w, sheet.h, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += _chunk(b"IHDR", ihdr)
    blob += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += _chunk(b"IEND", b"")
    return blob


def main():
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(dest_dir, exist_ok=True)
    data = encode_png(build_page())
    with open(os.path.join(dest_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
