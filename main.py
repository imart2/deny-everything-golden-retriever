"""Deny Everything: a golden retriever in an exploded sofa cushion.

One deterministic, standard-library-only program that draws a single
1024x1024 editorial cartoon: a golden retriever sits bolt upright and
proud in the white crater of a sofa cushion that has burst apart,
chin high, eyes half closed and looking pointedly elsewhere, one paw
raised in a talk-to-the-paw denial while the other paw presses the
torn seam shut. A trail of paw prints in the fluff leads straight to
him. He has seen nothing. Nothing happened here.

The scene is rasterised by hand at double resolution (filled
polygons, ellipses and thick strokes with alpha blending), box
downsampled for anti-aliased edges, and encoded as a PNG with
zlib/struct, so it runs anywhere Python does.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = color
        elif alpha > 0.0:
            buf[i] = int(buf[i] * (1 - alpha) + color[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * (1 - alpha) + color[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * (1 - alpha) + color[2] * alpha)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(top, bottom):
    for y in range(CH):
        c = mix(top, bottom, y / CH)
        buf[y * CW * 3:(y + 1) * CW * 3] = bytes(c) * CW


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            blend(x, y, color, alpha)


def polygon(points, color, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, color, alpha)


def smooth(points, closed=True):
    """Catmull-Rom through points, for blobby organic outlines."""
    out = []
    n = len(points)
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = points[(i - 1) % n] if closed else points[max(i - 1, 0)]
        p1, p2 = points[i % n], points[(i + 1) % n]
        p3 = points[(i + 2) % n] if closed else points[min(i + 2, n - 1)]
        for s in range(14):
            t = s / 14
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3)
                for k in range(2)))
    return out


def blob(points, color, alpha=1.0):
    polygon(smooth(points), color, alpha)


def stroke(points, width, color, alpha=1.0):
    pts = smooth(points, closed=False) if len(points) > 2 else points
    r = width / 2
    steps = []
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        d = max(1, int(math.hypot(x2 - x1, y2 - y1) / 3))
        steps += [(x1 + (x2 - x1) * s / d, y1 + (y2 - y1) * s / d)
                  for s in range(d)]
    steps.append(pts[-1])
    for x, y in steps:
        ellipse(x, y, r, r, color, alpha)


def rrect(x, y, w, h, r, color, alpha=1.0):
    polygon([(x + r, y), (x + w - r, y), (x + w, y + r), (x + w, y + h - r),
             (x + w - r, y + h), (x + r, y + h), (x, y + h - r),
             (x, y + r)], color, alpha)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)]:
        ellipse(cx, cy, r, r, color, alpha)


# Palette: cream wall, deep teal sofa, coral cushion, golden dog.
CREAM = (252, 238, 210)
PEACH = (246, 205, 158)
FLOOR = (176, 118, 72)
FLOOR_DARK = (140, 90, 52)
TEAL = (24, 104, 110)
TEAL_DARK = (14, 72, 80)
TEAL_LIGHT = (52, 140, 142)
TEAL_PALE = (96, 172, 166)
CORAL = (232, 92, 70)
CORAL_DARK = (188, 62, 48)
CORAL_LIGHT = (248, 132, 104)
FLUFF = (255, 253, 248)
FLUFF_SHADE = (226, 224, 214)
FLUFF_DEEP = (198, 200, 196)
GOLD = (232, 164, 72)
GOLD_LIGHT = (250, 198, 110)
GOLD_DARK = (196, 122, 44)
GOLD_DEEP = (160, 92, 32)
CREAM_FUR = (253, 232, 190)
INK = (52, 36, 28)
PINK = (244, 150, 138)


def room():
    vgrad((255, 242, 214), (248, 206, 158))
    # One crooked picture frame: the blast reached the wall.
    for dx, dy, col in [(0, 10, (160, 104, 60))]:
        polygon([(128 + dx, 96 + dy), (300 + dx, 74 + dy),
                 (316 + dx, 222 + dy), (144 + dx, 246 + dy)], col)
    polygon([(150, 112), (282, 94), (294, 206), (164, 226)],
            (196, 226, 214))
    ellipse(222, 138, 30, 26, (255, 214, 110))
    blob([(156, 222), (210, 166), (252, 196), (294, 172), (296, 208),
          (166, 228)], (110, 168, 130))
    # Floor and rug.
    polygon([(0, 842), (1024, 842), (1024, 1024), (0, 1024)], FLOOR)
    polygon([(0, 842), (1024, 842), (1024, 864), (0, 864)], FLOOR_DARK)
    for fx in range(40, 1024, 170):
        stroke([(fx, 880), (fx - 50, 1024)], 5, FLOOR_DARK, 0.4)
    ellipse(512, 946, 430, 66, (206, 96, 78), 0.9)
    ellipse(512, 946, 372, 50, (226, 128, 96), 0.9)
    ellipse(512, 946, 300, 36, (240, 170, 120), 0.8)


def sofa():
    ellipse(512, 880, 440, 40, (120, 70, 40), 0.3)
    # Backrest: three panels, the middle one slumped behind the crater.
    rrect(96, 318, 832, 380, 70, TEAL_DARK)
    rrect(112, 302, 800, 380, 66, TEAL)
    for px in (128, 368, 608):
        rrect(px, 330, 224, 300, 44, TEAL_LIGHT)
        stroke([(px+18,360),(px+18,600)],6,TEAL_DARK,0.35)
    # Buttons on the surviving back cushions.
    for bx, by in [(240, 470), (720, 470), (240, 560), (720, 560)]:
        ellipse(bx, by, 12, 12, TEAL_DARK)
    # Arms: fat rolled ends.
    for ax in (96, 800):
        rrect(ax, 470, 128, 360, 56, TEAL_DARK)
        rrect(ax + 8, 458, 112, 360, 52, TEAL)
        ellipse(ax + 64, 500, 58, 46, TEAL_LIGHT)
        ellipse(ax + 64, 492, 40, 30, TEAL_PALE, 0.7)
    # Seat base and the two intact seat cushions.
    rrect(150, 700, 724, 150, 40, TEAL_DARK)
    rrect(196, 652, 230, 108, 34, TEAL_LIGHT)
    rrect(598, 652, 230, 108, 34, TEAL_LIGHT)
    rrect(212, 664, 198, 40, 20, TEAL_PALE, 0.55)
    rrect(614, 664, 198, 40, 20, TEAL_PALE, 0.55)
    # Short wooden feet.
    for fx in (190, 790):
        polygon([(fx, 838), (fx + 44, 838), (fx + 36, 884),
                 (fx + 8, 884)], FLOOR_DARK)


def fluff_ball(cx, cy, r, shade=False):
    base = FLUFF_SHADE if shade else FLUFF
    for ox, oy, rr in [(-0.55, 0.18, 0.62), (0.55, 0.18, 0.62),
                       (0, -0.34, 0.72), (-0.3, -0.05, 0.66),
                       (0.32, -0.02, 0.66), (0, 0.28, 0.7)]:
        ellipse(cx + ox * r, cy + oy * r, rr * r, rr * r * 0.86, base)
    ellipse(cx - r * 0.22, cy - r * 0.42, r * 0.34, r * 0.2, FLUFF, 0.9)
    ellipse(cx + r * 0.3, cy + r * 0.44, r * 0.42, r * 0.22,
            FLUFF_DEEP, 0.35)


def crater():
    # The exploded middle cushion: coral fabric petals peeled outward
    # around a white crater of stuffing the dog is planted in.
    petals = [
        [(330, 700), (228, 596), (292, 532), (398, 612), (404, 706)],
        [(694, 700), (796, 596), (732, 532), (626, 612), (620, 706)],
        [(392, 756), (300, 760), (268, 820), (392, 836), (440, 790)],
        [(632, 756), (724, 760), (756, 820), (632, 836), (584, 790)],
    ]
    for p in petals:
        blob([(x, y + 10) for x, y in p], CORAL_DARK)
        blob(p, CORAL)
        blob([(x * 0.35 + 512 * 0.65, y * 0.35 + 720 * 0.65)
              for x, y in p], CORAL_LIGHT, 0.7)
    # Stuffing mound: layered drifts, deepest in the middle.
    ellipse(512, 790, 330, 108, FLUFF_DEEP)
    ellipse(512, 766, 318, 104, FLUFF_SHADE)
    for cx, cy, r in [(268, 742, 74), (756, 742, 74), (356, 706, 82),
                      (668, 706, 82), (512, 724, 96), (300, 800, 66),
                      (724, 800, 66), (420, 792, 78), (604, 792, 78)]:
        fluff_ball(cx, cy, r)
    fluff_ball(512, 756, 104)
    # Burst seam: a jagged dark tear with stitch dashes, front centre,
    # where one paw will press it shut.
    stroke([(438, 812), (478, 786), (512, 812), (546, 786), (586, 812)],
           13, CORAL_DARK)
    for sx in range(448, 584, 24):
        stroke([(sx, 826), (sx + 10, 842)], 6, (255, 240, 214))
    # The torn cushion cover itself, peeled down across the front of
    # the crater like a burst wrapper: jagged top edge, stitching,
    # stuffing spilling over it. This is the wreckage he denies.
    blob([(286, 826), (340, 778), (392, 818), (448, 772), (512, 820),
          (576, 772), (632, 818), (684, 778), (738, 826), (700, 872), (620, 852), (540, 880),
          (460, 852), (380, 878), (308, 860)], CORAL_DARK)
    blob([(286, 816), (340, 768), (392, 808), (448, 762), (512, 810),
          (576, 762), (632, 808), (684, 768), (738, 816), (700, 862), (620, 842), (540, 870),
          (460, 842), (380, 868), (308, 850)], CORAL)
    blob([(330, 830), (470, 800), (620, 806), (700, 836), (640, 866),
          (390, 866)], CORAL_LIGHT, 0.65)
    for sx in range(336, 700, 34):
        stroke([(sx, 850), (sx + 16, 850)], 6, (255, 240, 214), 0.9)
    for cx, cy, r in [(356, 800, 40), (512, 792, 46), (668, 800, 40)]:
        fluff_ball(cx, cy, r)


def dog_body():
    # Tail thumping out to the right, feathered and pleased with itself.
    blob([(612, 720), (714, 668), (822, 690), (846, 742), (760, 800),
          (640, 790)], GOLD_DARK)
    blob([(636, 722), (726, 688), (814, 706), (756, 772), (652, 768)],
         GOLD)
    blob([(748, 706), (820, 694), (840, 736), (782, 784), (736, 754)],
         GOLD_LIGHT, 0.8)
    stroke([(856, 664), (886, 700), (862, 740)], 10, GOLD_DEEP, 0.45)
    stroke([(884, 700), (906, 732), (886, 768)], 10, GOLD_DEEP, 0.35)
    # Haunches spread wide in the crater, sitting like he owns it.
    blob([(356, 806), (366, 668), (452, 606), (572, 606), (658, 668),
          (668, 806), (580, 846), (444, 846)], GOLD)
    blob([(392, 790), (402, 682), (470, 628), (512, 628), (512, 846),
          (444, 846), (392, 820)], GOLD_LIGHT, 0.55)
    # Cream chest, puffed out with pride.
    blob([(446, 826), (442, 680), (478, 600), (546, 600), (582, 680),
          (578, 826), (512, 850)], CREAM_FUR)
    for fy in (664, 718, 772):
        stroke([(466, fy), (488, fy + 30), (466, fy + 52)], 8,
               (238, 204, 150), 0.85)
        stroke([(558, fy), (536, fy + 30), (558, fy + 52)], 8,
               (238, 204, 150), 0.85)
    # Hind paws poking out of the fluff either side.
    for px in (372, 652):
        ellipse(px, 830, 56, 30, GOLD_DARK)
        ellipse(px, 822, 56, 28, GOLD_LIGHT)
        for tx in (-26, 0, 26):
            stroke([(px + tx, 806), (px + tx, 828)], 6, GOLD_DEEP, 0.7)
    # Right front leg planted straight down, paw pressing the seam.
    stroke([(584, 656), (566, 776)], 72, GOLD_DARK)
    stroke([(584, 656), (566, 776)], 58, GOLD)
    ellipse(560, 800, 48, 32, GOLD_LIGHT)
    for tx in (-24, 0, 24):
        stroke([(560 + tx, 782), (560 + tx, 806)], 6, GOLD_DEEP, 0.7)


def raised_paw():
    # Left front leg raised beside his head: talk to the paw.
    stroke([(446, 660), (330, 580), (262, 470)], 64, GOLD_DARK)
    stroke([(446, 660), (330, 580), (262, 470)], 50, GOLD)
    # Paw pad facing the viewer, toes up.
    ellipse(252, 412, 60, 68, GOLD_DARK)
    ellipse(252, 405, 60, 68, GOLD_LIGHT)
    for tx, ty in [(-38, -52), (-13, -64), (13, -64), (38, -52)]:
        ellipse(252 + tx, 405 + ty, 18, 26, GOLD_LIGHT)
        ellipse(252 + tx, 405 + ty + 6, 10, 14, PINK)
    ellipse(252, 428, 30, 26, PINK)
    ellipse(252, 421, 30, 26, (250, 176, 164))


def dog_head():
    # Neck ruff connecting head to chest: a proud golden mane.
    blob([(420, 470), (604, 470), (640, 580), (576, 660), (512, 628),
          (448, 660), (384, 580)], GOLD_DARK)
    blob([(436, 486), (588, 486), (612, 576), (556, 640), (512, 612),
          (468, 640), (412, 576)], GOLD)
    blob([(468, 540), (556, 540), (576, 620), (512, 660), (448, 620)],
         CREAM_FUR)
    # Floppy ears first, darker than the face, feathered tips.
    blob([(398, 238), (322, 268), (306, 402), (352, 486), (416, 452),
          (428, 330)], GOLD_DEEP)
    blob([(626, 238), (702, 268), (718, 402), (672, 486), (608, 452),
          (596, 330)], GOLD_DEEP)
    blob([(392, 270), (340, 300), (334, 410), (372, 462), (410, 420),
          (414, 330)], GOLD_DARK)
    blob([(632, 270), (684, 300), (690, 410), (652, 462), (614, 420),
          (610, 330)], GOLD_DARK)
    # Head held high: broad skull, cream muzzle, chin up.
    blob([(512, 168), (622, 206), (650, 330), (606, 452), (512, 492),
          (418, 452), (374, 330), (402, 206)], GOLD)
    blob([(512, 168), (452, 188), (404, 300), (430, 430), (512, 492),
          (478, 330), (486, 210)], GOLD_LIGHT, 0.6)
    # Forehead tuft of fluff he has not noticed.
    fluff_ball(512, 158, 52)
    fluff_ball(452, 182, 34)
    # Muzzle.
    blob([(512, 356), (592, 386), (592, 452), (512, 492), (432, 452),
          (432, 386)], CREAM_FUR)
    ellipse(512, 392, 46, 34, INK)
    ellipse(496, 380, 16, 10, (120, 96, 84))
    stroke([(512, 424), (512, 446)], 8, INK, 0.75)
    # The mouth: a flat, smug, nothing-happened line, slid to one side.
    stroke([(468, 462), (512, 470), (562, 456)], 10, INK)
    stroke([(562, 456), (576, 446)], 9, INK)
    # Eyes half closed, pupils slid hard to his left: he is looking at
    # anything except the cushion, and except you.
    for ex in (448, 576):
        ellipse(ex, 322, 34, 30, FLUFF)
        ellipse(ex + 17, 328, 15, 17, INK)
        ellipse(ex + 22, 321, 5, 6, FLUFF)
        # Heavy lid of innocence across the top half.
        blob([(ex - 38, 322), (ex - 30, 288), (ex + 30, 288),
              (ex + 38, 322), (ex + 20, 310), (ex - 20, 310)], GOLD)
        stroke([(ex - 36, 314), (ex, 304), (ex + 36, 314)], 9, GOLD_DEEP)
    # Brows raised high: who, me?
    stroke([(408, 272), (448, 254), (490, 268)], 13, GOLD_DEEP)
    stroke([(534, 268), (576, 254), (616, 272)], 13, GOLD_DEEP)
    # Cheek blush of a dog with nothing to hide.
    ellipse(412, 408, 30, 18, PINK, 0.55)
    ellipse(612, 408, 30, 18, PINK, 0.55)
    # One incriminating wisp of stuffing stuck to his cheek.
    fluff_ball(628, 430, 30)
    fluff_ball(404, 452, 24)


def scatter():
    # Fluff drifts and single tufts across the floor and sofa arms.
    for cx, cy, r in [(150, 520, 40), (874, 520, 40), (238, 668, 44),
                      (786, 668, 44), (168, 902, 58), (856, 902, 58),
                      (300, 946, 46), (724, 946, 46)]:
        fluff_ball(cx, cy, r, shade=True)
    for cx, cy, r in [(120, 350, 26), (904, 350, 26), (210, 806, 34),
                      (814, 806, 34), (512, 958, 40)]:
        fluff_ball(cx, cy, r)
    # Airborne tufts still settling from the explosion.
    for cx, cy, r in [(238, 300, 30), (786, 282, 34), (330, 196, 24),
                      (700, 176, 26), (150, 640, 28), (880, 640, 28)]:
        fluff_ball(cx, cy, r)
    # Paw prints in the floor fluff, leading straight to the crater.
    for px, py, s in [(392, 972, 1.0), (452, 934, 0.9), (404, 898, 0.8),
                      (470, 868, 0.72)]:
        ellipse(px, py, 20 * s, 15 * s, FLUFF_DEEP, 0.85)
        for tx in (-20, -7, 7, 20):
            ellipse(px + tx * s, py - 20 * s, 7 * s, 9 * s,
                    FLUFF_DEEP, 0.85)


def main():
    room()
    sofa()
    crater()
    dog_body()
    raised_paw()
    dog_head()
    scatter()
    # Box-downsample SSxSS to 1024x1024, then PNG-encode.
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, "entry.png over the 1 MiB gate"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(png)


if __name__ == "__main__":
    main()
