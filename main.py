#!/usr/bin/env python3
"""THE DAILY GLOBE -- front page summing up Sunday 29 November 2026.

Draws a 1024x1024 newspaper front page with a hand-written 5x7 bitmap
font, using only the Python 3.13 standard library (no Pillow, no network).
Writes entry.png to $MAKEFUN_OUTPUT_DIR first; a local copy next to this
script is best-effort only and can never fail the run (the grader mounts
the repository read-only). Output is deterministic: two runs are
byte-identical.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (166, 43, 31)
BLUE = (31, 58, 95)
GREY = (110, 108, 100)
RULE = (201, 194, 176)
WHITE = (255, 255, 255)
SKY = (183, 207, 224)
SKY2 = (214, 228, 238)
SUN = (242, 208, 107)
BOX = (43, 72, 120)
BOXY = (240, 196, 40)
BOXR = (198, 60, 48)
GROUND = (201, 184, 150)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one glyph per character: 7 rows of 5 cells, '#' = ink.
FONT = {
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".####.", "....#", ".####", "#...#", ".###."),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".###."),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "###..", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".###.", "#...#", "#...#", ".###.", "..##."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ';': (".....", ".##..", ".....", ".##..", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".....", ".....", ".##..", ".....", ".##.."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        base = (yy * W + x) * 3
        for xx in range(w):
            i = base + xx * 3
            px[i], px[i + 1], px[i + 2] = c


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    rect(x, y, t, h, c)


def circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                set_px(cx + dx, cy + dy, c)


def text(x, y, s, c, scale=2):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT['?'])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '#':
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def text_w(s, scale=2):
    return len(s) * 6 * scale


def wrap(s, width, scale=2):
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if text_w(t, scale) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, c, scale=2, width=300, leading=18):
    yy = y
    for line in wrap(s, width, scale):
        text(x, yy, line, c, scale)
        yy += leading
    return yy


# ---------------------------------------------------------------- png
def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack('>I', len(data)) + kind + data
        return out + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))

# ---------------------------------------------------------------- page
def draw_page():
    rect(0, 0, W, H, PAPER)
    # masthead
    hline(0, 10, W, INK, 3)
    title = "THE DAILY GLOBE"
    text((W - text_w(title, 6)) // 2, 24, title, INK, 6)
    hline(0, 76, W, INK, 2)
    text(24, 86, "SUNDAY, 29 NOVEMBER 2026", INK, 2)
    right = "ONE PAGE, ALL THE NEWS"
    text(W - 24 - text_w(right, 2), 86, right, INK, 2)
    hline(0, 106, W, INK, 3)

    # ---- lead illustration: ballot box, Spain votes
    bx, by, bw, bh = 24, 118, 470, 268
    rect(bx, by, bw, bh, SKY2)
    rect(bx, by + 200, bw, 68, GROUND)
    circle(bx + 400, by + 52, 30, SUN)
    # ballot box
    rect(bx + 130, by + 108, 210, 140, BOX)
    rect(bx + 118, by + 92, 234, 18, BOX)
    rect(bx + 130, by + 108, 210, 14, BOXY)
    rect(bx + 130, by + 128, 210, 10, BOXR)
    rect(bx + 205, by + 92, 60, 6, INK)
    # ballot paper rising from the slot, with a check
    rect(bx + 208, by + 34, 54, 62, WHITE)
    rect(bx + 208, by + 34, 54, 62, WHITE)
    for i in range(4):
        rect(bx + 216, by + 42 + i * 10, 38, 3, RULE)
    # check mark
    for i in range(8):
        set_px(bx + 222 + i, by + 66 + i, RED)
        set_px(bx + 222 + i, by + 67 + i, RED)
    for i in range(12):
        set_px(bx + 230 + i, by + 74 - i, RED)
        set_px(bx + 230 + i, by + 75 - i, RED)
    # queue of voters: small figures
    for i, fx in enumerate((bx + 30, bx + 62, bx + 94)):
        circle(fx + 8, by + 222, 8, (INK if i % 2 == 0 else BLUE))
        rect(fx, by + 232, 16, 36, (INK if i % 2 == 0 else BLUE))
    # frame
    hline(bx, by, bw, INK, 2)
    hline(bx, by + bh - 2, bw, INK, 2)
    vline(bx, by, bh, INK, 2)
    vline(bx + bw - 2, by, bh, INK, 2)
    para(24, 394, "Spaniards queue to vote in Madrid as the country elects a new parliament.",
         GREY, 2, 470, 16)

    # ---- lead text
    lx = 518
    text(lx, 118, "SPAIN", RED, 2)
    yy = 142
    for line in wrap("SPAIN VOTES IN A SNAP ELECTION", 486, 4):
        text(lx, yy, line, INK, 4)
        yy += 34
    yy += 6
    yy = para(lx, yy,
              "Spaniards vote today in a snap election called after the minority "
              "government failed to pass emergency housing measures. Polls tip "
              "the conservatives to win, with the far right in line for its "
              "first role in government in half a century -- and eight years "
              "of left-wing rule at risk.",
              INK, 2, 486, 18)
    hline(0, 448, W, INK, 3)

    # ---- story grid, 3 columns x 2 rows
    cols = [24, 352, 680]
    cw = 312
    rows = [462, 700]
    stories = [
        ("THE GULF", "TANKER HITS MINE OFF HORMUZ",
         "Iran says a tanker struck a mine and caught fire east of the Strait "
         "of Hormuz, and claims it downed a recon drone, as a British maritime "
         "agency logs attacks on several ships."),
        ("UKRAINE", "DRONE WAR AT FULL TILT",
         "Russia says it downed 1,246 Ukrainian drones in a single night, near "
         "a record. Strikes kill at least 10 across Ukraine, and Kyiv curbs "
         "reporting on the damage."),
        ("MYANMAR", "AIRSTRIKES HIT WEDDING, SCHOOLS",
         "Junta jets strike a wedding and schools over three days. More than "
         "60 people are dead, many of them children, rescuers say."),
        ("ISRAEL", "NETANYAHU OFFERS RIVAL FIRST TURN",
         "The caretaker premier offers Gadi Eisenkot the first turn as prime "
         "minister in a rotation deal aimed at breaking the deadlock."),
        ("SPACE", "FCC CLEARS SPACEX ORBITAL AI NET",
         "The regulator approves up to one million satellites for Starmind, a "
         "space-based AI data-centre network."),
        ("BRITAIN", "CYBERATTACK HITS PENSIONS",
         "A hack forces the Department for Work and Pensions to take pension "
         "and benefits systems offline."),
    ]
    for idx, (kick, head, body) in enumerate(stories):
        x = cols[idx % 3]
        y = rows[idx // 3]
        text(x, y, kick, RED, 2)
        hy = y + 22
        for line in wrap(head, cw, 3):
            text(x, hy, line, INK, 3)
            hy += 26
        para(x, hy + 4, body, INK, 2, cw, 18)
    hline(0, 690, W, RULE, 1)

    # ---- also today + markets
    para(24, 940,
         "ALSO TODAY: California quake shakes Los Angeles -- OpenAI countersues "
         "Apple -- Beach Boys' Mike Love dies at 85.",
         GREY, 2, 976, 16)
    rect(0, 972, W, 34, BLUE)
    strip = "MARKETS: US GROWTH 4.3%  -  OPEC+ HOLDS OUTPUT  -  FRANCE IN RECESSION"
    text((W - text_w(strip, 2)) // 2, 981, strip, WHITE, 2)
    hline(0, 1012, W, INK, 2)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    draw_page()
    data = png_bytes()
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.png"), "wb") as f:
            f.write(data)
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "entry.png"), "wb") as f:
            f.write(data)
    except OSError:
        pass
    print("wrote entry.png", len(data), "bytes")


if __name__ == "__main__":
    main()
