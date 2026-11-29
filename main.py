#!/usr/bin/env python3
"""The World in One Day - 29 November 2026.

Writes one 1024x1024 PNG front page summing up the world's news of
Sunday 29 November 2026. Python 3.13 standard library only, no network,
no image libraries: a hand-written PNG writer and a hand-drawn bitmap
font. Deterministic: the same bytes on every run.

Layout: newspaper-collage front page - cream paper, dark ink, orange
accent, halftone texture, big bold display headlines.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# Palette: cream paper, dark ink, orange accent.
PAPER = (244, 234, 211)
PAPER_LT = (248, 241, 222)
PAPER_DK = (232, 220, 192)
INK = (26, 26, 28)
INK_SOFT = (58, 54, 48)
ORANGE = (232, 90, 36)
ORANGE_LT = (245, 140, 70)
BLACK = (20, 20, 28)
WHITE = (248, 244, 232)
GREY = (120, 112, 96)

# ---------------------------------------------------------------- PNG writer


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, px):
    """px: list of H rows, each a list of W (r, g, b) tuples."""
    raw = bytearray()
    for row in px:
        raw.append(0)  # filter: None
        for (r, g, b) in row:
            raw += bytes((r, g, b))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += _chunk(b"IHDR", ihdr)
    data += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


# ---------------------------------------------------------------- canvas


class Canvas:
    def __init__(self):
        self.px = [[PAPER for _ in range(W)] for _ in range(H)]

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        for yy in range(y0, y1):
            row = self.px[yy]
            for xx in range(x0, x1):
                row[xx] = color

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def frame(self, x, y, w, h, color, t=1):
        self.hline(x, y, w, color, t)
        self.hline(x, y + h - t, w, color, t)
        self.vline(x, y, h, color, t)
        self.vline(x + w - t, y, h, color, t)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            if yy < 0 or yy >= H:
                continue
            for xx in range(cx - r, cx + r + 1):
                if xx < 0 or xx >= W:
                    continue
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.px[yy][xx] = color

    def line(self, x0, y0, x1, y1, color, t=1):
        # Bresenham, square brush of width t.
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy


# ------------------------------------------------------------- bitmap font
# 5x7 glyphs, each 7 strings of 5 chars ('1' = ink). Hand-drawn here:
# capitals, lowercase (for sentence-case body text), digits, punctuation.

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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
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
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}

ADV = 6  # advance per glyph, in font units (5 glyph + 1 gap)


def text_w(s, scale):
    return len(s) * ADV * scale - scale


def draw_text(cv, x, y, s, scale, color, bold=False):
    """Draw s at (x, y); y is the top. Returns the x just past the text."""
    ox = 0 if not bold else max(1, scale // 3)
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            x += ADV * scale
            continue
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == "1":
                    cv.rect(x + c * scale, y + r * scale, scale, scale, color)
                    if bold:
                        cv.rect(x + c * scale + ox, y + r * scale,
                                scale, scale, color)
        x += ADV * scale
    return x


def wrap(s, scale, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, lines, scale, color, leading, bold=False):
    for ln in lines:
        draw_text(cv, x, y, ln, scale, color, bold=bold)
        y += 7 * scale + leading
    return y


# ------------------------------------------------------------ texture bits


def _lcg(seed):
    state = seed & 0xFFFFFFFF

    def nxt():
        nonlocal state
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        return state

    return nxt


def speckle(cv, x, y, w, h, n, seed, color):
    """Deterministic paper speckle inside a rectangle."""
    rnd = _lcg(seed)
    for _ in range(n):
        px = x + rnd() % w
        py = y + rnd() % h
        cv.px[py][px] = color


def halftone_strip(cv, x, y, w, h, color, step=9):
    """Rows of dots, offset on alternate rows, like a print screen."""
    row = 0
    yy = y + 4
    while yy < y + h - 2:
        off = (step // 2) if row % 2 else 0
        xx = x + 5 + off
        while xx < x + w - 4:
            cv.disc(xx, yy, 2, color)
            xx += step
        yy += step
        row += 1


def halftone_field(cv, x, y, w, h, color, step=13, r0=2, r1=4):
    """Dot field that grows denser toward the bottom of the box."""
    rnd = _lcg(29)
    yy = y + 6
    while yy < y + h - 4:
        frac = (yy - y) / max(1, h)
        r = r0 + int(frac * (r1 - r0))
        xx = x + 7
        while xx < x + w - 5:
            if rnd() % 5:
                cv.disc(xx, yy, r, color)
            xx += step
        yy += step


def torn_card(cv, x, y, w, h, fill):
    """Paper block with a jagged torn top edge and a thin ink frame."""
    rnd = _lcg(x * 31 + y * 7 + 5)
    cv.rect(x, y + 4, w, h - 4, fill)
    # torn top: small triangles of fill above the straight edge
    xx = x
    while xx < x + w - 8:
        d = 2 + rnd() % 4
        for i in range(8):
            cv.rect(xx + i, y + 4 - (d * (4 - abs(i - 4)) // 4), 1, 10, fill)
        xx += 8
    cv.frame(x, y + 4, w, h - 4, INK, 2)
    cv.hline(x, y + 4, w, INK, 2)


# ------------------------------------------------------------------ content
# All facts and numbers come from NEWS.md only. Headlines in caps, body
# text in sentence case.

HERO = {
    "kicker": "MADRID - SNAP ELECTION",
    "headline": "SPAIN VOTES IN SNAP ELECTION, FAR RIGHT IN REACH OF POWER",
    "body": ("Spaniards voted on Sunday in a snap election for 350 deputies "
             "and 209 senators. Most polls put the People's Party first; "
             "its leader may need the far-right Vox party to govern."),
    "stat": "HOUSING AND IMMIGRATION LED THE CAMPAIGN",
}

STORIES = [
    {
        "kicker": "RIYADH - TROOPS ABROAD",
        "headline": "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
        "body": ("Pakistan's military said it deployed troops to Saudi "
                 "Arabia after a send-off ceremony on Saturday."),
    },
    {
        "kicker": "STRAIT OF HORMUZ - MINES AT SEA",
        "headline": "TWO TANKERS HIT MINES IN HORMUZ",
        "body": ("Two tankers hit mines in the Strait of Hormuz, Iran "
                 "said. The dollar passed 3 million rials, a record."),
    },
    {
        "kicker": "KYIV - WAR IN UKRAINE",
        "headline": "RUSSIA SAYS 1,246 DRONES DOWNED",
        "body": ("Russia said it shot down 1,246 Ukrainian drones "
                 "overnight. Russian strikes killed at least 10 people."),
    },
    {
        "kicker": "MYANMAR - AIRSTRIKES",
        "headline": "MYANMAR STRIKES KILL MORE THAN 60",
        "body": ("Four airstrikes in three days killed more than 60 "
                 "people, including at a wedding in Mobye."),
    },
    {
        "kicker": "KAMCHATKA - EARTHQUAKE",
        "headline": "MAGNITUDE 6.7 QUAKE HITS KAMCHATKA",
        "body": ("A magnitude 6.7 earthquake struck Kamchatka at a depth "
                 "of about 188 km. No tsunami threat was posed."),
    },
    {
        "kicker": "NEW YORK - PARADE",
        "headline": "MACY'S 100TH PARADE AFTER DELAY",
        "body": ("The parade ran two days late on wind and rain, the "
                 "first delay in its history, marking its centennial."),
    },
]


def draw_ballot(cv, x, y, w, h):
    """Ballot-box illustration for the hero art panel, drawn in code."""
    # halftone backdrop
    halftone_field(cv, x, y, w, h, PAPER_DK, step=14, r0=2, r1=3)
    cx = x + w // 2
    # ballot paper sliding into the box, with a check mark
    cv.rect(cx - 34, y + 34, 68, 74, WHITE)
    cv.frame(cx - 34, y + 34, 68, 74, INK, 3)
    cv.hline(cx - 24, y + 52, 48, INK_SOFT, 2)
    cv.hline(cx - 24, y + 64, 48, INK_SOFT, 2)
    cv.line(cx - 22, y + 84, cx - 8, y + 98, ORANGE, 5)
    cv.line(cx - 8, y + 98, cx + 24, y + 66, ORANGE, 5)
    # the box
    cv.rect(cx - 62, y + 108, 124, 96, INK)
    cv.rect(cx - 62, y + 108, 124, 10, ORANGE)
    cv.rect(cx - 18, y + 104, 36, 10, BLACK)
    draw_text(cv, cx - 30, y + 140, "VOTE", 4, WHITE, bold=True)
    cv.hline(cx - 46, y + 188, 92, ORANGE, 3)
    # two small stars
    for sx, sy in ((x + 26, y + 40), (x + w - 30, y + 60)):
        cv.line(sx - 8, sy, sx + 8, sy, ORANGE, 3)
        cv.line(sx, sy - 8, sx, sy + 8, ORANGE, 3)


# ------------------------------------------------------------------- layout


def build():
    cv = Canvas()
    speckle(cv, 0, 0, W, H, 2600, 1234, PAPER_DK)

    # double outer frame
    cv.frame(14, 14, W - 28, H - 28, INK, 3)
    cv.frame(22, 22, W - 44, H - 44, INK, 1)

    # ---- masthead
    title = "THE WORLD IN ONE DAY"
    draw_text(cv, (W - text_w(title, 8)) // 2, 36, title, 8, INK, bold=True)
    cv.hline(32, 116, W - 64, INK, 3)

    # ---- dateline
    draw_text(cv, 32, 128, "VOL. I - NO. 29", 2, INK_SOFT)
    date = "SUNDAY, 29 NOVEMBER 2026"
    draw_text(cv, (W - text_w(date, 2)) // 2, 128, date, 2, INK, bold=True)
    price = "PRICE: ONE DAY"
    draw_text(cv, W - 32 - text_w(price, 2), 128, price, 2, INK_SOFT)
    cv.hline(32, 152, W - 64, INK, 1)

    # ---- halftone rule
    halftone_strip(cv, 32, 158, W - 64, 14, INK)

    # ---- hero: black news block + art panel
    hy, hh = 180, 296
    hx, hw = 28, 624
    cv.rect(hx, hy, hw, hh, BLACK)
    cv.frame(hx, hy, hw, hh, INK, 2)
    # kicker with orange rule
    draw_text(cv, hx + 24, hy + 20, HERO["kicker"], 2, ORANGE, bold=True)
    cv.hline(hx + 24, hy + 40, 64, ORANGE, 3)
    # headline, 3 lines, display size
    lines = wrap(HERO["headline"], 4, hw - 48)
    draw_para(cv, hx + 24, hy + 54, lines, 4, WHITE, 10, bold=True)
    # body, sentence case
    blines = wrap(HERO["body"], 2, hw - 48)
    by = hy + 54 + len(lines) * (7 * 4 + 10) + 12
    draw_para(cv, hx + 24, by, blines, 2, WHITE, 8)
    # stat line at the bottom of the black block
    stat = HERO["stat"]
    draw_text(cv, hx + 24, hy + hh - 30, stat, 2, ORANGE_LT, bold=True)

    # art panel
    ax, aw = 664, 332
    cv.rect(ax, hy, aw, hh, PAPER_LT)
    cv.frame(ax, hy, aw, hh, INK, 2)
    draw_ballot(cv, ax + 8, hy + 8, aw - 16, hh - 52)
    cap = "SPAIN GOES TO THE POLLS"
    draw_text(cv, ax + (aw - text_w(cap, 2)) // 2, hy + hh - 30,
              cap, 2, INK, bold=True)

    # ---- story grid: 2 columns x 3 rows of torn paper cards
    gy = 490
    cw, chh, gap = 478, 164, 10
    for i, st in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = 28 + col * (cw + gap)
        y = gy + row * (chh + gap)
        torn_card(cv, x, y, cw, chh, PAPER_LT)
        # kicker
        draw_text(cv, x + 16, y + 16, st["kicker"], 2, ORANGE, bold=True)
        cv.hline(x + 16, y + 34, 40, ORANGE, 3)
        # headline, bold caps
        hl = wrap(st["headline"], 3, cw - 32)
        draw_para(cv, x + 16, y + 44, hl, 3, INK, 5, bold=True)
        # body, sentence case
        bl = wrap(st["body"], 2, cw - 32)
        byy = y + 44 + len(hl) * (7 * 3 + 5) + 6
        draw_para(cv, x + 16, byy, bl, 2, INK_SOFT, 6)

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    write_png(os.path.join(out_dir, "entry.png"), cv.px)


if __name__ == "__main__":
    main()
