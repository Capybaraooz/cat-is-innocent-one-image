#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A prim orange cat sits with closed eyes and a tilted halo beside an
empty fishbowl -- while a teal fish tail still dangles from the corner
of its mouth and wet pawprints lead straight from the bowl to its paws.
Drawn with the Python standard library only; writes /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
img = bytearray(W * H * 3)

INK = (58, 42, 32)
WALL = (246, 231, 200)
WALL_SHADE = (238, 216, 178)
FLOOR = (46, 125, 116)
FLOOR_DARK = (37, 105, 98)
RUG = (214, 96, 77)
RUG_IN = (226, 122, 96)
ORANGE = (245, 155, 60)
ORANGE_DARK = (217, 116, 36)
CREAM = (255, 240, 214)
PINK = (244, 143, 160)
GOLD = (250, 197, 66)
RED = (200, 52, 58)
GLASS = (191, 232, 239)
WATER = (79, 179, 201)
WATER_DEEP = (52, 143, 170)
TEAL = (24, 160, 160)
TEAL_DARK = (16, 120, 128)
WOOD = (122, 79, 50)
WOOD_DARK = (96, 60, 38)
YELLOW = (252, 211, 77)
GREEN = (70, 160, 90)


def span(y, x1, x2, color):
    if y < 0 or y >= H:
        return
    x1 = max(0, int(round(x1)))
    x2 = min(W - 1, int(round(x2)))
    if x2 < x1:
        return
    row = y * W * 3
    img[row + x1 * 3: row + (x2 + 1) * 3] = bytes(color) * (x2 - x1 + 1)


def rect(x1, y1, x2, y2, color):
    for y in range(int(y1), int(y2) + 1):
        span(y, x1, x2, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], color)


def thick_line(points, width, color):
    r = width / 2
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for s in range(steps + 1):
            t = s / steps
            ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color)


def arc(cx, cy, rx, ry, a1, a2, width, color, tilt=0.0):
    pts = []
    steps = 60
    for i in range(steps + 1):
        a = a1 + (a2 - a1) * i / steps
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * math.cos(tilt) - y * math.sin(tilt),
                    cy + x * math.sin(tilt) + y * math.cos(tilt)))
    thick_line(pts, width, color)


def outlined_ellipse(cx, cy, rx, ry, fill, width=11):
    ellipse(cx, cy, rx, ry, INK)
    ellipse(cx, cy, rx - width, ry - width, fill)


def pawprint(cx, cy, scale, color):
    ellipse(cx, cy, 26 * scale, 20 * scale, color)
    for dx, dy in ((-30, -22), (0, -32), (30, -22)):
        ellipse(cx + dx * scale, cy + dy * scale, 11 * scale, 14 * scale, color)


def draw():
    # Room: warm wall, teal floor, skirting, rug.
    rect(0, 0, W - 1, 724, WALL)
    for x in range(90, W, 180):
        rect(x, 0, x + 44, 724, WALL_SHADE)
    rect(0, 724, W - 1, H - 1, FLOOR)
    rect(0, 706, W - 1, 726, WOOD_DARK)
    for x in range(0, W, 170):
        thick_line([(x, 730), (x - 70, 1024)], 7, FLOOR_DARK)
    ellipse(512, 905, 470, 105, RUG)
    ellipse(512, 905, 405, 82, RUG_IN)

    # Framed picture of a fish on the wall: the victim, remembered.
    rect(700, 84, 936, 300, WOOD)
    rect(720, 104, 916, 280, (224, 242, 245))
    polygon([(792, 192), (738, 146), (738, 238)], TEAL)
    ellipse(826, 192, 54, 40, TEAL)
    ellipse(852, 182, 7, 7, INK)
    arc(862, 196, 12, 10, -1.2, 1.2, 6, TEAL_DARK)

    # ---- The empty fishbowl on its stand (right) ----
    polygon([(668, 742), (852, 742), (884, 800), (636, 800)], WOOD)
    polygon([(664, 800), (700, 800), (688, 928), (652, 928)], WOOD_DARK)
    polygon([(820, 800), (856, 800), (868, 928), (832, 928)], WOOD_DARK)
    rect(636, 788, 884, 806, WOOD_DARK)
    # Bowl glass, then the water that is left, then rim.
    outlined_ellipse(760, 560, 178, 178, GLASS, 12)
    # Water: lower portion with a wavy surface.
    wave = [(760 + 158 * math.cos(math.radians(a)),
             560 + 158 * math.sin(math.radians(a)))
            for a in range(18, 163, 6)]
    surface = [(x, 622 + 10 * math.sin((x - 610) / 34.0))
               for x in range(612, 909, 24)]
    polygon(surface + wave[::-1], WATER)
    ellipse(760, 700, 118, 34, WATER_DEEP)
    # Gravel, a lonely plant, bubbles -- but no fish.
    for gx, gy, gc in ((678, 696, GOLD), (716, 714, RUG), (758, 722, CREAM),
                       (800, 714, GOLD), (838, 694, PINK), (736, 700, TEAL)):
        ellipse(gx, gy, 17, 11, gc)
    thick_line([(700, 706), (688, 640), (700, 592)], 13, GREEN)
    thick_line([(724, 710), (736, 648), (726, 606)], 13, GREEN)
    for bx, by, br in ((806, 646, 10), (828, 612, 7), (792, 600, 6)):
        ellipse(bx, by, br, br, (235, 250, 252))
    ellipse(760, 398, 128, 30, INK)
    ellipse(760, 398, 116, 20, GLASS)
    ellipse(760, 398, 96, 13, WATER)
    # Glass highlight.
    arc(760, 560, 138, 138, math.radians(140), math.radians(196), 15,
        (240, 252, 253))
    # Drips down the outside of the bowl.
    for dx, dy in ((640, 520), (888, 548), (676, 636)):
        ellipse(dx, dy, 9, 15, WATER)

    # Puddle and wet pawprints leading from bowl to cat.
    ellipse(700, 952, 118, 24, WATER_DEEP)
    ellipse(700, 948, 94, 16, WATER)
    pawprint(742, 888, 0.9, TEAL_DARK)
    pawprint(660, 920, 0.9, TEAL_DARK)
    pawprint(586, 884, 0.9, TEAL_DARK)

    # Crime-scene evidence marker by the bowl.
    polygon([(872, 946), (952, 946), (938, 856), (886, 856)], INK)
    polygon([(880, 938), (944, 938), (934, 864), (890, 864)], YELLOW)
    thick_line([(906, 884), (916, 884), (916, 924)], 11, INK)
    thick_line([(902, 924), (930, 924)], 11, INK)

    # ---- The cat (left), sitting primly ----
    # Tail curled around the base, striped.
    arc(392, 806, 252, 108, math.radians(8), math.radians(196), 62, INK)
    arc(392, 806, 252, 108, math.radians(8), math.radians(196), 42, ORANGE)
    for a in (28, 62, 96, 130):
        x = 392 + 252 * math.cos(math.radians(a))
        y = 806 + 108 * math.sin(math.radians(a))
        thick_line([(x - 8, y - 24), (x + 8, y + 24)], 17, ORANGE_DARK)
    # Body and cream belly.
    outlined_ellipse(384, 646, 216, 238, ORANGE, 12)
    ellipse(384, 692, 128, 168, CREAM)
    # Side stripes.
    for sx, sy in ((206, 600), (196, 672), (562, 600), (572, 672)):
        thick_line([(sx, sy), (sx + (44 if sx < 384 else -44), sy + 16)],
                   18, ORANGE_DARK)
    # Front legs held neatly together, paws side by side.
    for lx in (330, 438):
        polygon([(lx - 42, 660), (lx + 42, 660), (lx + 42, 838),
                 (lx - 42, 838)], INK)
        polygon([(lx - 32, 668), (lx + 32, 668), (lx + 32, 830),
                 (lx - 32, 830)], ORANGE)
        outlined_ellipse(lx, 852, 58, 34, CREAM, 10)
        thick_line([(lx - 18, 834), (lx - 18, 862)], 7, INK)
        thick_line([(lx + 18, 834), (lx + 18, 862)], 7, INK)
    # Ears.
    for pts, inner in (
            ([(238, 300), (252, 128), (392, 232)], [(272, 272), (282, 178), (356, 238)]),
            ([(530, 300), (516, 128), (376, 232)], [(496, 272), (486, 178), (412, 238)])):
        polygon(pts, INK)
        cx = sum(p[0] for p in pts) / 3
        cy = sum(p[1] for p in pts) / 3
        polygon([(cx + (x - cx) * 0.88, cy + (y - cy) * 0.88) for x, y in pts],
                ORANGE)
        polygon(inner, PINK)
    # Head.
    outlined_ellipse(384, 382, 196, 178, ORANGE, 12)
    ellipse(384, 452, 118, 82, CREAM)
    # Forehead and cheek stripes.
    for sx in (322, 384, 446):
        thick_line([(sx, 224), (sx, 282)], 19, ORANGE_DARK)
    for sx, sy, ex in ((214, 398, 272), (554, 398, 496)):
        thick_line([(sx, sy), (ex, sy + 12)], 16, ORANGE_DARK)
    # Serenely closed eyes: far too calm.
    arc(300, 386, 44, 30, math.radians(15), math.radians(165), 13, INK)
    arc(468, 386, 44, 30, math.radians(15), math.radians(165), 13, INK)
    # Blush, nose, small prim mouth.
    ellipse(262, 452, 34, 18, PINK)
    ellipse(506, 452, 34, 18, PINK)
    polygon([(362, 438), (406, 438), (384, 464)], PINK)
    arc(362, 462, 23, 18, math.radians(0), math.radians(130), 9, INK)
    arc(406, 462, 23, 18, math.radians(50), math.radians(180), 9, INK)
    # Whiskers.
    for y1, y2 in ((430, 414), (452, 452), (474, 492)):
        thick_line([(292, y1), (168, y2)], 7, INK)
        thick_line([(476, y1), (600, y2)], 7, INK)
    # The giveaway: a forked fish tail dangling from the mouth's corner,
    # the rest of the fish already gone.
    polygon([(446, 440), (500, 454), (622, 366), (576, 470),
             (622, 574), (500, 488), (446, 500)], INK)
    polygon([(458, 452), (502, 464), (600, 392), (560, 470),
             (600, 548), (502, 478), (458, 488)], TEAL)
    thick_line([(520, 470), (584, 420)], 8, TEAL_DARK)
    thick_line([(520, 470), (584, 520)], 8, TEAL_DARK)
    # One droplet on the chin.
    ellipse(430, 528, 10, 16, WATER)
    # Red bow tie: dressed for the alibi.
    polygon([(384, 566), (300, 522), (300, 612)], INK)
    polygon([(384, 566), (468, 522), (468, 612)], INK)
    polygon([(380, 566), (312, 532), (312, 600)], RED)
    polygon([(388, 566), (456, 532), (456, 600)], RED)
    outlined_ellipse(384, 566, 27, 27, (224, 84, 84), 8)
    # Tilted halo, slipping.
    arc(384, 118, 118, 34, 0, 2 * math.pi, 21, INK, tilt=-0.16)
    arc(384, 118, 118, 34, 0, 2 * math.pi, 12, GOLD, tilt=-0.16)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(img[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    # Outputs must stay readable by the collector, a different user.
    os.chmod(path, 0o644)


if __name__ == "__main__":
    draw()
    write_png(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
