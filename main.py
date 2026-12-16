#!/usr/bin/env python3
"""Sofa Fluff Denial: a proud golden retriever, an exploded cushion,
and a completely innocent face. Stdlib-only PNG cartoon, 1024x1024.

Drawn at 2x and box-downsampled for smooth editorial-cartoon edges.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)

INK = (74, 44, 20)
CREAM = (255, 243, 214)
FLUFF = (255, 252, 245)
FLUFF_SH = (214, 222, 235)
GOLD = (232, 168, 62)
GOLD_D = (196, 124, 38)
GOLD_L = (250, 205, 120)
TEAL = (46, 111, 115)
TEAL_D = (32, 82, 88)
TEAL_L = (84, 150, 150)


def put(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    x0, x1 = max(0, x0), min(CW - 1, x1)
    if x1 < x0 or not (0 <= y < CH):
        return
    i = (y * CW + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * SS), int(y1 * SS)):
        span(y, int(x0 * SS), int(x1 * SS), c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, int((cx - dx) * SS), int((cx + dx) * SS), c)


def disc(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        disc(cx, cy, r, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i] * SS), int(xs[i + 1] * SS), c)


def line(x0, y0, x1, y1, w, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def ring(cx, cy, rx, ry, w, c):
    arc(cx, cy, rx, ry, 0, 360, w, c)


def cloud(cx, cy, s, seed=0):
    """One puff of cushion fluff: shadowed cluster of white balls."""
    blobs = [(-0.55, 0.12, 0.42), (-0.2, -0.22, 0.5), (0.22, -0.18, 0.46),
             (0.55, 0.14, 0.4), (0.0, 0.18, 0.48), (-0.35, 0.3, 0.34),
             (0.38, 0.32, 0.34)]
    for dx, dy, r in blobs:
        disc(cx + dx * s + 3, cy + dy * s + 5, r * s, FLUFF_SH)
    for dx, dy, r in blobs:
        disc(cx + dx * s, cy + dy * s, r * s, FLUFF)
    arc(cx - 0.18 * s, cy - 0.05 * s, 0.3 * s, 0.22 * s, 200, 320, 3,
        (226, 232, 242))


FONT = {
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "a": ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
    "s": ["00000", "00000", "01111", "10000", "01110", "00001", "11110"],
    "n": ["00000", "00000", "10110", "11001", "10001", "10001", "10001"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "t": ["00100", "00100", "01110", "00100", "00100", "00101", "00010"],
    "m": ["00000", "00000", "11010", "10101", "10101", "10101", "10101"],
    "e": ["00000", "00000", "01110", "10001", "11111", "10000", "01110"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00000", "00100"],
    " ": ["00000"] * 7,
}


def text(x, y, s, scale, c):
    for ch in s:
        glyph = FONT[ch]
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(x + col_i * scale, y + row_i * scale,
                         x + (col_i + 1) * scale, y + (row_i + 1) * scale, c)
        x += 6 * scale


def background():
    for y in range(CH):
        t = y / CH
        if y < 760 * SS:
            c = (int(250 - 26 * t), int(231 - 34 * t), int(196 - 40 * t))
        else:
            c = (176, 122, 74)
        span(y, 0, CW - 1, c)
    rect(0, 748, 1024, 764, (140, 92, 52))          # skirting board
    for x in range(60, 1024, 150):                  # floorboards
        line(x, 764, x - 90, 1024, 4, (150, 100, 58))
    line(0, 850, 1024, 850, 4, (150, 100, 58))
    line(0, 945, 1024, 945, 4, (150, 100, 58))
    # crooked picture frame, knocked sideways by the blast
    poly([(782, 92), (952, 128), (928, 268), (758, 232)], INK)
    poly([(792, 108), (938, 140), (918, 252), (772, 220)], (198, 226, 232))
    disc(852, 168, 26, (250, 205, 90))
    poly([(780, 224), (846, 164), (884, 200), (916, 176), (922, 246)],
         (110, 168, 120))
    # rug
    ellipse(512, 905, 445, 112, INK)
    ellipse(512, 900, 438, 106, (172, 70, 62))
    ellipse(512, 900, 380, 86, (196, 92, 76))
    ellipse(512, 900, 300, 62, (222, 170, 110))


def sofa():
    # backrest
    rrect(118, 292, 906, 648, 56, INK)
    rrect(128, 302, 896, 640, 50, TEAL)
    rrect(150, 324, 494, 620, 40, TEAL_L)
    rrect(530, 324, 874, 620, 40, TEAL_L)
    for cx in (322, 702):                            # tufting buttons
        for cy in (410, 510):
            disc(cx, cy, 11, TEAL_D)
    # seat cushions
    rrect(150, 600, 500, 742, 34, INK)
    rrect(158, 608, 492, 734, 30, (62, 132, 136))
    rrect(524, 600, 874, 742, 34, INK)
    rrect(532, 608, 866, 734, 30, (62, 132, 136))
    # the crime scene: right cushion ripped open where everyone can see it
    poly([(700, 630), (748, 606), (776, 644), (824, 612), (850, 652),
          (884, 636), (868, 696), (812, 676), (778, 720), (734, 686),
          (698, 706), (712, 664)], INK)
    poly([(712, 634), (750, 620), (776, 650), (820, 626), (844, 658),
          (870, 648), (856, 686), (810, 668), (776, 704), (738, 676),
          (712, 692), (722, 662)], (245, 240, 228))
    line(736, 632, 792, 694, 7, TEAL_D)              # torn fabric flaps
    line(852, 644, 796, 700, 7, TEAL_D)
    # a matching rip on the left cushion, for symmetry of guilt
    poly([(196, 648), (238, 628), (262, 660), (300, 640), (306, 686),
          (258, 676), (232, 706), (204, 682)], INK)
    poly([(208, 650), (238, 640), (258, 662), (290, 650), (292, 678),
          (256, 668), (234, 692), (214, 676)], (245, 240, 228))
    # arms
    for x0, x1 in ((58, 216), (808, 966)):
        rrect(x0, 452, x1, 790, 52, INK)
        rrect(x0 + 10, 462, x1 - 10, 782, 46, TEAL)
        ellipse((x0 + x1) / 2, 512, 58, 40, TEAL_L)
    rect(150, 742, 874, 776, TEAL_D)                 # sofa base shadow
    for x in (180, 820):
        rect(x, 776, x + 26, 812, INK)               # stubby legs


def dog():
    # tail sweeping out to the right, fluff stuck to the tip
    arc(660, 850, 190, 90, -30, 95, 56, INK)
    arc(660, 850, 190, 90, -30, 95, 42, GOLD_D)
    # haunches + body, sitting upright and very proud
    ellipse(352, 842, 118, 104, INK)
    ellipse(672, 842, 118, 104, INK)
    ellipse(352, 838, 108, 96, GOLD)
    ellipse(672, 838, 108, 96, GOLD)
    ellipse(512, 698, 218, 252, INK)
    ellipse(512, 694, 208, 244, GOLD)
    ellipse(512, 726, 128, 190, GOLD_L)              # chest
    ellipse(512, 700, 92, 150, CREAM)
    # front legs planted either side of the evidence
    for cx in (424, 600):
        rrect(cx - 44, 700, cx + 44, 922, 40, INK)
        rrect(cx - 36, 706, cx + 36, 916, 34, GOLD)
        ellipse(cx, 928, 62, 34, INK)
        ellipse(cx, 924, 56, 30, GOLD_L)
        line(cx - 20, 906, cx - 20, 936, 5, INK)     # toes
        line(cx + 18, 906, cx + 18, 936, 5, INK)
    # floppy ears behind the head
    ellipse(340, 428, 66, 138, INK)
    ellipse(684, 428, 66, 138, INK)
    ellipse(342, 424, 56, 128, GOLD_D)
    ellipse(682, 424, 56, 128, GOLD_D)
    arc(342, 430, 34, 92, 90, 270, 6, (160, 96, 30))
    arc(682, 430, 34, 92, 270, 450, 6, (160, 96, 30))
    # head, chin up
    ellipse(512, 374, 192, 172, INK)
    ellipse(512, 370, 182, 163, GOLD)
    ellipse(512, 300, 120, 66, GOLD_L)               # forehead shine
    # muzzle
    ellipse(512, 452, 112, 80, INK)
    ellipse(512, 448, 104, 74, CREAM)
    ellipse(512, 420, 44, 30, INK)                   # nose
    ellipse(496, 410, 15, 9, (255, 255, 255))
    line(512, 448, 512, 474, 6, INK)
    arc(478, 462, 36, 24, 15, 150, 7, INK)           # smug little smirk
    arc(548, 462, 36, 24, 30, 165, 7, INK)
    for dx, dy in ((-66, 446), (-52, 462), (66, 446), (52, 462)):
        disc(512 + dx, dy, 4, INK)                   # whisker dots
    ellipse(414, 452, 34, 20, (244, 160, 130))       # blush of innocence
    ellipse(610, 452, 34, 20, (244, 160, 130))
    # eyes sliding sideways, away from the cushion
    for cx in (440, 584):
        ellipse(cx, 356, 37, 42, INK)
        ellipse(cx, 354, 32, 37, (255, 255, 255))
        disc(cx - 15, 360, 17, INK)                  # pupils look left
        disc(cx - 20, 352, 6, (255, 255, 255))
        arc(cx, 338, 38, 30, 180, 360, 9, GOLD)      # heavy innocent lids
    # eyebrows: one raised in outrage at the accusation
    arc(440, 300, 46, 26, 195, 345, 11, INK)
    arc(584, 282, 46, 26, 195, 345, 11, INK)
    # tilted halo, naturally
    ring(566, 176, 92, 26, 13, INK)
    ring(566, 176, 92, 26, 8, (250, 205, 70))


def fluff_storm():
    # airborne explosion around the sofa
    for cx, cy, s in ((150, 300, 62), (880, 320, 70), (760, 210, 52),
                      (250, 190, 46), (120, 560, 58), (905, 580, 62),
                      (700, 560, 54), (330, 580, 44), (512, 120, 40)):
        cloud(cx, cy, s)
    # piles on the seat and floor
    for cx, cy, s in ((250, 740, 66), (150, 850, 92),
                      (880, 860, 96), (300, 950, 84), (730, 955, 88),
                      (512, 975, 70), (90, 720, 56), (940, 730, 58)):
        cloud(cx, cy, s)
    # small drifting bits and feathers
    for cx, cy in ((210, 420), (820, 450), (640, 250), (390, 240),
                   (180, 660), (860, 660), (470, 150), (600, 640)):
        cloud(cx, cy, 26)
    # the damning evidence: fluff on head, ear, nose and paw
    cloud(452, 216, 44)
    cloud(660, 330, 34)
    cloud(600, 905, 40)
    disc(560, 404, 13, FLUFF)
    disc(548, 394, 9, FLUFF)


def speech():
    poly([(300, 168), (392, 262), (268, 196)], INK)  # bubble tail
    poly([(298, 166), (378, 250), (272, 190)], (255, 255, 255))
    ellipse(196, 118, 178, 86, INK)
    ellipse(196, 116, 170, 79, (255, 255, 255))
    text(38, 96, "Wasn't me.", 5.3, INK)


def bursts():
    for cx, cy in ((96, 180), (930, 170), (880, 800)):
        for a in range(0, 360, 45):
            r0, r1 = 16, 34
            line(cx + r0 * math.cos(math.radians(a)),
                 cy + r0 * math.sin(math.radians(a)),
                 cx + r1 * math.cos(math.radians(a)),
                 cy + r1 * math.sin(math.radians(a)), 6, (240, 170, 60))


def render():
    background()
    sofa()
    cloud(806, 600, 42)                              # burst from the tear
    dog()
    fluff_storm()
    bursts()
    speech()


def write_png(path):
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            o = (y * W + x) * 3
            for ch in range(3):
                total = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * CW + x * SS) * 3 + ch
                    for dx in range(SS):
                        total += px[base + dx * 3]
                out[o + ch] = total // (SS * SS)
    raw = b"".join(b"\x00" + bytes(out[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    print(f"wrote {path} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
