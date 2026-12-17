#!/usr/bin/env python3
"""Halo askew, paw on ENTER, already sent to the boss.

A close-up orange tabby caught sitting on a keyboard: one paw raised in a
flat "stop, wasn't me" gesture, the other still planted on a glowing red
ENTER key, side-eyeing the monitor where three lines of gibberish have
already been SENT to the boss. Pure-stdlib cartoon renderer: shapes drawn
at 2x and box-downsampled, 1024x1024 PNG written with zlib/struct.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

INK = (43, 32, 54)
BG_TOP = (38, 36, 82)
BG_BOT = (20, 20, 48)
GLOW = (70, 110, 150)
FRAME = (30, 34, 58)
SCREEN = (196, 240, 244)
SCREEN_D = (160, 220, 232)
TEAL_TXT = (24, 92, 104)
RED = (232, 62, 62)
RED_D = (190, 40, 48)
ORANGE = (248, 156, 62)
ORANGE_D = (214, 108, 36)
ORANGE_L = (255, 190, 104)
CREAM = (255, 240, 214)
PINK = (250, 138, 152)
PINK_D = (226, 96, 116)
WHITE = (255, 255, 252)
GREEN = (64, 170, 110)
GOLD = (252, 204, 74)
KEY = (226, 233, 246)
KEY_D = (176, 190, 216)
BOARD = (52, 58, 92)
BOARD_D = (36, 40, 70)
BLUE = (140, 210, 250)
BLUSH = (252, 178, 140)


def _row(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _row(y, int(x0 * SS), int(x1 * SS), col)


def ellipse(cx, cy, rx, ry, col):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        dy = (yy / SS - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        _row(yy, int((cx - dx) * SS), int((cx + dx) * SS), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def poly(pts, col):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for i in range(len(p)):
            x1, y1 = p[i]
            x2, y2 = p[(i + 1) % len(p)]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(y, int(xs[i]), int(xs[i + 1]), col)


def poly_out(pts, col, grow=9):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    big = []
    for x, y in pts:
        d = math.hypot(x - cx, y - cy) or 1
        big.append((x + (x - cx) / d * grow, y + (y - cy) / d * grow))
    poly(big, INK)
    poly(pts, col)


def line(x0, y0, x1, y1, width, col):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, col)


def curve(pts, width, col):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], width, col)


def rrect(x0, y0, x1, y1, r, col):
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, col)


FONT = {
    'A': "01110 10001 10001 11111 10001 10001 10001",
    'B': "11110 10001 10001 11110 10001 10001 11110",
    'C': "01110 10001 10000 10000 10000 10001 01110",
    'D': "11100 10010 10001 10001 10001 10010 11100",
    'E': "11111 10000 10000 11110 10000 10000 11111",
    'F': "11111 10000 10000 11110 10000 10000 10000",
    'G': "01110 10001 10000 10111 10001 10001 01111",
    'H': "10001 10001 10001 11111 10001 10001 10001",
    'I': "01110 00100 00100 00100 00100 00100 01110",
    'J': "00111 00010 00010 00010 00010 10010 01100",
    'K': "10001 10010 10100 11000 10100 10010 10001",
    'L': "10000 10000 10000 10000 10000 10000 11111",
    'M': "10001 11011 10101 10101 10001 10001 10001",
    'N': "10001 11001 10101 10011 10001 10001 10001",
    'O': "01110 10001 10001 10001 10001 10001 01110",
    'P': "11110 10001 10001 11110 10000 10000 10000",
    'Q': "01110 10001 10001 10001 10101 10010 01101",
    'R': "11110 10001 10001 11110 10100 10010 10001",
    'S': "01111 10000 10000 01110 00001 00001 11110",
    'T': "11111 00100 00100 00100 00100 00100 00100",
    'U': "10001 10001 10001 10001 10001 10001 01110",
    'V': "10001 10001 10001 10001 10001 01010 00100",
    'W': "10001 10001 10001 10101 10101 10101 01010",
    'X': "10001 01010 00100 00100 00100 01010 10001",
    'Y': "10001 10001 01010 00100 00100 00100 00100",
    'Z': "11111 00001 00010 00100 01000 10000 11111",
    ';': "00000 00100 00100 00000 00100 00100 01000",
    '!': "00100 00100 00100 00100 00100 00000 00100",
    ':': "00000 00100 00000 00000 00000 00100 00000",
    '?': "01110 10001 00001 00110 00100 00000 00100",
    ' ': "00000 00000 00000 00000 00000 00000 00000",
}


def text(x, y, s, scale, col):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split()
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale - 1, y + (gy + 1) * scale - 1, col)
        cx += 6 * scale
    return cx


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def scene():
    # room: deep indigo gradient with a screen-glow halo
    for y in range(H):
        rect(0, y, W, y + 1, mix(BG_TOP, BG_BOT, y / H))
    for r, t in ((520, 0.35), (430, 0.5), (340, 0.65)):
        ellipse(512, 300, r, r * 0.72, mix(BG_TOP, GLOW, t))

    # ---- monitor behind the cat, gibberish already sent ----
    rrect(62, 34, 962, 438, 26, INK)
    rrect(74, 46, 950, 426, 20, FRAME)
    rrect(96, 68, 928, 404, 12, SCREEN)
    rect(96, 300, 928, 404, SCREEN_D)
    for i, c in enumerate((RED, GOLD, GREEN)):
        circle(126 + i * 34, 92, 10, c)
    text(112, 122, "TO: BOSS", 5, TEAL_TXT)
    # red SENT pill, top right
    rrect(728, 78, 912, 140, 30, INK)
    rrect(734, 84, 906, 134, 24, RED)
    text(820 - text_w("SENT!", 6) // 2, 94, "SENT!", 6, WHITE)
    gibberish = ["ASDFGHJKL;;;;", "QWERTYUIOP;;", "ZXCVBNM,./;;;",
                 "HJKL;ASDFGHJ", ";;;;ASDF;;;;"]
    for i, row in enumerate(gibberish):
        text(112, 176 + i * 46, row, 5, TEAL_TXT)
    # the same gibberish spilling down the right of the screen, past the ear
    for i, row in enumerate(["ASDF;;", "HJKL;;", "QWER;;", ";;;;;;"]):
        text(726, 188 + i * 52, row, 5, TEAL_TXT)
    # monitor stand peeking beside the body
    poly([(880, 438), (940, 438), (968, 520), (852, 520)], FRAME)

    # ---- tail curling up on the left, striped, tip cream ----
    tail = [(150, 800), (84, 740), (58, 640), (66, 540), (104, 468)]
    curve(tail, 84, INK)
    curve(tail, 68, ORANGE)
    for x, y in ((72, 690), (60, 596), (76, 512)):
        line(x - 26, y + 10, x + 30, y - 14, 20, ORANGE_D)
    circle(104, 468, 34, CREAM)

    # ---- body sitting squarely on the keyboard ----
    ellipse(400, 712, 332, 272, INK)
    ellipse(400, 712, 320, 260, ORANGE)
    ellipse(392, 790, 196, 168, CREAM)
    for x, y, dx in ((150, 640, 66), (138, 716, 76), (648, 630, -66)):
        line(x, y, x + dx, y + 16, 22, ORANGE_D)

    # ---- ears: left up, right flopped flat in denial ----
    poly_out([(196, 330), (238, 96), (402, 216)], ORANGE)
    poly([(238, 300), (262, 158), (356, 224)], PINK)
    poly_out([(548, 206), (776, 262), (636, 392)], ORANGE)
    poly([(586, 242), (712, 278), (632, 348)], PINK)

    # ---- head ----
    ellipse(400, 436, 306, 262, INK)
    ellipse(400, 436, 294, 250, ORANGE)
    # forehead stripes
    for x in (322, 400, 478):
        line(x, 206, x + (x - 400) // 6, 272, 26, ORANGE_D)
    # cheek stripes
    line(132, 470, 206, 486, 20, ORANGE_D)
    line(140, 528, 210, 532, 20, ORANGE_D)
    line(668, 470, 594, 486, 20, ORANGE_D)
    line(660, 528, 590, 532, 20, ORANGE_D)
    # muzzle + blush
    ellipse(400, 566, 168, 104, CREAM)
    ellipse(212, 552, 52, 30, BLUSH)
    ellipse(588, 552, 52, 30, BLUSH)

    # raised brows: the innocent face
    for cx in (298, 502):
        pts = [(cx + 74 * math.cos(a), 330 + 34 * math.sin(a))
               for a in [math.pi + i * math.pi / 14 for i in range(15)]]
        curve(pts, 17, INK)
    # huge eyes, pupils slid up-right toward the SENT pill
    for cx in (298, 502):
        ellipse(cx, 434, 70, 86, INK)
        ellipse(cx, 434, 62, 78, WHITE)
        circle(cx + 30, 404, 34, GREEN)
        circle(cx + 32, 402, 19, INK)
        circle(cx + 42, 388, 10, WHITE)
        circle(cx + 18, 420, 5, WHITE)
    # nose + tiny "o" mouth, caught mid-denial
    poly_out([(368, 528), (432, 528), (400, 562)], PINK_D, grow=5)
    line(400, 562, 400, 584, 9, INK)
    ellipse(400, 612, 24, 30, INK)
    ellipse(400, 618, 13, 18, PINK_D)
    # whiskers
    for sx, sy, ex, ey in ((268, 548, 96, 512), (264, 584, 92, 592),
                           (532, 548, 704, 512), (536, 584, 708, 592)):
        line(sx, sy, ex, ey, 8, WHITE)

    # ---- raised paw: flat "stop, wasn't me" with toe beans ----
    line(196, 676, 138, 486, 118, INK)
    line(196, 676, 138, 486, 100, ORANGE)
    ellipse(128, 420, 86, 100, INK)
    ellipse(128, 420, 76, 90, ORANGE_L)
    ellipse(128, 448, 42, 36, PINK)
    for dx, dy in ((-52, -52), (-18, -70), (18, -70), (52, -52)):
        ellipse(128 + dx, 420 + dy, 16, 21, PINK)

    # ---- keyboard in the foreground ----
    poly([(36, 796), (988, 796), (1050, 1024), (-26, 1024)], INK)
    poly([(48, 806), (976, 806), (1034, 1024), (-14, 1024)], BOARD)
    rows = [(824, 876, 10), (888, 946, 9), (958, 1024, 7)]
    letters = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    for ri, (y0, y1, n) in enumerate(rows):
        spread = 26 * ri
        x_lo, x_hi = 78 - spread, 946 + spread
        kw = (x_hi - x_lo) / n
        for i in range(n):
            kx0 = x_lo + i * kw + 5
            kx1 = x_lo + (i + 1) * kw - 5
            if ri == 1 and i >= 7:
                continue  # ENTER lives here, under the paw
            rrect(kx0, y0, kx1, y1, 10, KEY_D)
            rrect(kx0, y0 - 6, kx1, y1 - 6, 10, KEY)
            ch = letters[ri][i]
            text((kx0 + kx1) / 2 - text_w(ch, 4) // 2, y0 + 8, ch, 4, BOARD_D)
    # the big red ENTER key, pressed flat, label peeking past the paw
    rrect(700, 896, 972, 982, 14, INK)
    rrect(706, 902, 966, 976, 12, RED_D)
    rrect(706, 896, 966, 968, 12, RED)
    text(902 - text_w("ENTER", 4) // 2, 932, "ENTER", 4, WHITE)

    # a hind foot sprawled over the left keys: fully seated on the board
    ellipse(196, 928, 118, 64, INK)
    ellipse(196, 928, 107, 54, ORANGE)
    for dx in (-52, 0, 52):
        line(196 + dx, 892, 196 + dx, 928, 10, ORANGE_D)
    ellipse(196, 958, 52, 20, ORANGE_L)

    # ---- planted paw, still on ENTER ----
    line(606, 668, 772, 830, 132, INK)
    line(606, 668, 772, 830, 114, ORANGE)
    line(668, 736, 724, 700, 24, ORANGE_D)
    ellipse(788, 864, 128, 86, INK)
    ellipse(788, 864, 116, 76, ORANGE)
    for dx in (-60, 0, 60):
        line(788 + dx, 814, 788 + dx, 856, 11, ORANGE_D)
    ellipse(788, 914, 62, 24, ORANGE_L)

    # keycaps flying off from the impact
    for cx, cy, ch, ang in ((700, 776, 'A', -0.4), (916, 742, ';', 0.5),
                            (806, 700, 'F', 0.2)):
        pts = []
        for dx, dy in ((-30, -30), (30, -30), (30, 30), (-30, 30)):
            pts.append((cx + dx * math.cos(ang) - dy * math.sin(ang),
                        cy + dx * math.sin(ang) + dy * math.cos(ang)))
        poly_out(pts, KEY, grow=6)
        text(cx - text_w(ch, 4) // 2, cy - 14, ch, 4, BOARD_D)
    for x0, y0, x1, y1 in ((648, 812, 676, 792), (952, 800, 934, 776),
                           (806, 646, 806, 664)):
        line(x0, y0, x1, y1, 9, GOLD)

    # sweat drops: the denial is not going well
    for cx, cy, s in ((724, 330, 1.0), (782, 420, 0.75), (92, 268, 0.8)):
        poly([(cx, cy - 44 * s), (cx - 24 * s, cy + 16 * s),
              (cx + 24 * s, cy + 16 * s)], BLUE)
        circle(cx, cy + 16 * s, 24 * s, BLUE)
        circle(cx - 8 * s, cy + 8 * s, 7 * s, WHITE)

    # ---- halo, knocked askew ----
    for width, col in ((30, INK), (19, GOLD)):
        pts = []
        for i in range(49):
            a = i * 2 * math.pi / 48
            ex, ey = 152 * math.cos(a), 40 * math.sin(a)
            tilt = -0.21
            pts.append((392 + ex * math.cos(tilt) - ey * math.sin(tilt),
                        128 + ex * math.sin(tilt) + ey * math.cos(tilt)))
        curve(pts, width, col)


def save(path):
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for c in range(3):
                s = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * SW + x * SS) * 3 + c
                    for dx in range(SS):
                        s += buf[base + dx * 3]
                out[i + c] = s // (SS * SS)
    raw = b''.join(b'\x00' + bytes(out[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    print(path, len(png))


if __name__ == '__main__':
    scene()
    save('/output/entry.png')
