"""Mumbai in 28.8 seconds. Render with python -m series.mumbai --help."""

import argparse
import random
import subprocess
from functools import lru_cache
from math import cos, sin
from pathlib import Path

import skia as sk
from . import art as a
from .art import ellipse as oval, fade, line, path, poly, pose, rect
from .market import ease, punch
from .render import encode_frames, mux_and_check

FPS, FRAMES = 30, 864
SALARY, RATE, AREA = 50000, 14948, 1000
YEARS = AREA * RATE / SALARY / 12
INK, TEAL, GOLD, PAPER, RED = "0b1d30", "117b80", "ffcc58", "fff4dc", "f95437"
TITLE, BODY = "Oswald", "DM Sans"


@lru_cache(None)
def font(face, size):
    tf = sk.Typeface.MakeFromName(face, sk.FontStyle.Bold())
    if not tf or not tf.unicharToGlyph(ord("₹")):
        tf = sk.Typeface.MakeFromName("DejaVu Sans", sk.FontStyle.Bold())
    f = sk.Font(tf, size)
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    f.setHinting(sk.FontHinting.kNone)
    return f


def txt(s, y, size, col=PAPER, x=180, face=BODY, limit=310):
    f = font(face, size)
    w = f.measureText(s)
    with pose(x, y, min(1, limit / max(w, 1)), sy=1):
        a.c.drawString(s, -w / 2, 0, f, a.paint(col))


def head(s, y, size, t, col=GOLD):
    with pose(180, y - size * 0.4, 0.82 + 0.18 * punch(t * 1.9)):
        txt(s, size * 0.4, size, col, 0, TITLE, 298)


def light(x, y, r, col):
    oval(x, y, r * 2, r * 2, "30" + col)
    oval(x, y, r, r, col)


def water(t, y):
    fade(0, y, 360, 640 - y, "287684", INK)
    rng = random.Random(45)
    for i in range(160):
        z = rng.random() ** 2 * 145
        x = rng.uniform(-10, 370) + sin(t * 2 + i) * 6
        line(
            x,
            y + z,
            x + 2 + z * 0.12,
            y + z,
            "93ffad63" if abs(x - 240) < 22 + z * 0.3 else "4042c5c2",
            0.4 + z * 0.009,
        )


def tower(x, base, w, h, shade, front, seed, office=False):
    rng = random.Random(seed)
    with pose(x, base - h):
        rect(w * 0.15, -5, w * 0.58, 8, shade)
        if seed % 3 == 0:
            line(w * 0.4, 0, w * 0.4, -15, shade, 1)
            light(w * 0.4, -15, 1, RED)
        rect(0, 0, w, h, shade)
        rect(0, 0, w * 0.72, h, front)
        step = 10 if office else 6
        for j in range(3, int(h) - 3, step):
            if office:
                rect(2, j, w * 0.72 - 4, step - 2, "8031aab6" if j % 3 else "60ffe4ac")
                rect(w * 0.74, j, w * 0.24, step - 2, "4027baca")
            else:
                for u in range(2, int(w) - 2, 5):
                    if rng.random() < 0.4:
                        rect(
                            u,
                            j,
                            2.5,
                            2.8,
                            rng.choice(["65fc9f60", "99ffdb87", "687acfcd"]),
                        )
            if j % 4 == 3:
                line(0, j - 1, w, j - 1, shade, 0.7)
        if office:
            for u in range(0, int(w * 0.72), 10):
                line(u, 0, u, h, shade, 1)
            poly(
                [
                    (0, h * 0.3),
                    (w * 0.72, h * 0.1),
                    (w * 0.72, h * 0.35),
                    (0, h * 0.55),
                ],
                "24fffed7",
            )


def city(t, y=366):
    fade(0, 0, 360, y, "152943", "ff8155")
    fade(0, y - 155, 360, 155, "00ff7545", "ffffce77")
    for r, al in [(98, "16"), (77, "20"), (54, "ff")]:
        oval(242, y - 88, r, r, al + "ffe395")
    for j in range(9):
        x = (117 * j + 14 * t) % 490 - 95
        rect(x, y - 185 + j * 12, 38 + j * 5, 1.6 + j * 0.3, "44ffca9c", r=2)
    for i in range(6):
        with pose(
            38 + i * 14 + 15 * t,
            y - 140 - 15 * sin(i * 1.2) + 3 * cos(t + i),
            0.5 + i * 0.07,
        ):
            z = -5 - 3 * sin(5 * t + i)
            path([(-8, z), (-2, -3, 0, 0), (2, -3, 8, z + 1)], None, INK, 1.4)
    for k in range(2):
        rng = random.Random(k + 9)
        with pose(-t * (2 + 3 * k), 0):
            for i in range(23):
                h = rng.uniform(23, 108 if k == 0 else 80)
                x = i * 21 - 45
                if k == 0:
                    rect(x, y - h, 28, h, "a9635664")
                else:
                    tower(x, y, 23, h, "263548", "415169", i)
    water(t, y)
    for j in range(23):
        x = (j * 71) % 360
        light(x, y - 3, 1.2, GOLD)
        line(x, y + 4, x, y + 8 + (j % 5) * 3, "60ffaf63", 1)


def bridge(t):
    with pose(-8 * t, 0):
        for x in range(0, 461, 45):
            rect(x, 392, 6, 28, INK)
            poly([(x - 4, 397), (x + 10, 397), (x + 5, 406), (x + 1, 406)], INK)
        for x, h in [(112, 158), (319, 120)]:
            for d in [-1, 1]:
                for i in range(1, 13):
                    line(
                        x + d * 4,
                        390 - h + 2 * i,
                        x + d * (11 + i * 7.4),
                        392,
                        "ede0bc",
                        0.68,
                    )
                poly(
                    [
                        (x + d * 16, 408),
                        (x + d * 8, 390 - h),
                        (x + d * 2, 390 - h),
                        (x + d * 9, 408),
                    ],
                    INK,
                )
                line(x + d * 15, 391, x + d * 8, 390 - h, "ffd696", 1.5)
                light(x + d * 6, 390 - h, 1.5, RED)
            line(x - 9, 353, x + 9, 353, INK, 5)
            line(x - 6, 390 - h + 9, x + 6, 390 - h + 9, INK, 4)
        rect(0, 391, 480, 7, INK)
        line(0, 391, 475, 391, "ffc072", 1)
        for i in range(25):
            x = (47 * i + (1 if i % 2 else -1) * t * 40) % 470
            rect(x, 388, 8, 3, INK, r=1)
            light(x, 389, 1, RED if i % 2 else PAPER)


def cab(x, y, t):
    with pose(x, y):
        oval(0, 1, 70, 5, "77000000")
        poly(
            [
                (-64, -9),
                (-62, -28),
                (-44, -32),
                (-27, -52),
                (19, -52),
                (40, -32),
                (61, -26),
                (66, -9),
            ],
            "101825",
        )
        poly([(-46, -31), (-28, -54), (19, -54), (43, -31)], "ffb42c")
        for pts in [
            [(-39, -34), (-26, -50), (-9, -50), (-9, -34)],
            [(-6, -34), (-6, -50), (17, -50), (35, -34)],
        ]:
            poly(pts, "33475b")
        rect(-14, -59, 22, 6, GOLD, r=2)
        txt("TAXI", -54.5, 5, INK, -3)
        rect(-47, -30, 90, 1.6, GOLD)
        rect(-34, -26, 7, 2, "c5c4af")
        rect(-2, -26, 7, 2, "c5c4af")
        light(60, -21, 3, PAPER)
        light(-60, -21, 3, RED)
        for u in [-41, 40]:
            with pose(u, -11, 1, t * 490):
                oval(0, 0, 12, 12, "08101e")
                oval(0, 0, 7, 7, "97a4a4")
                oval(0, 0, 5, 5, INK)
                for i in range(5):
                    line(0, 0, 5, 0, "b5bec0", 1.2)
                    a.c.rotate(72)


def opening(t):
    city(t)
    bridge(t)
    rect(0, 455, 360, 190, INK)
    for j in range(9):
        x = (j * 55 - 95 * t) % 475 - 55
        rect(x, 463, 31, 3, "e5c193")
        rect(x, 423, 3, 33, INK)
    line(0, 425, 360, 425, INK, 4)
    cab(-44 + 144 * t, 457, t)
    txt("M U M B A I", 78, 16)
    head(f"₹{SALARY:,}", 166, 87, t)
    txt("MONTHLY SALARY", 193, 13)
    if t > 1.65:
        with pose(180, 222, punch((t - 1.65) * 1.6), -4):
            rect(-76, -15, 152, 30, RED, r=2)
            txt("Kitna ghar milega?", 6, 15, PAPER, 0)


def mat(t):
    fade(0, 0, 360, 640, "164d51", "2c8d83")
    with pose(180, 314, 1 + 0.08 * t):
        rect(-136, -350, 272, 360, INK)
        rect(-129, -350, 258, 353, "ad512e")
        rect(-120, -350, 240, 353, "64332d")
        for j in range(12):
            rect(-117 + j * 19.5, -340, 18.7, 343, "834030" if j % 3 else "8c4830")
        for x in [-104, 8]:
            rect(x, -275, 96, 245, "663226", "bd7145", 2, 3)
            rect(x + 6, -270, 84, 232, "894731", "4c2726", 2, 3)
        rect(91, -132, 14, 43, "3c292b", GOLD, 0.7, 3)
        line(98, -120, 70, -120, GOLD, 5)
        oval(98, -101, 2, 3, INK)
        fade(-200, 5, 400, 345, "d4a577", "fff0bb")
        for x in range(-500, 501, 62):
            line(x, 5, x * 3, 330, "4b77422a", 1)
        for y in [32, 67, 117, 187, 281]:
            line(-200, y, 200, y, "6672422b", 1)
        rect(-138, 0, 276, 8, INK)
        rect(-135, 8, 270, 6, "925438")
        poly([(-180, 6), (180, 6), (180, 100), (-180, 27)], "380b1d30")
        # A coir mat drops into the measured outline.
        with pose(0, 78, 1, -1, sy=0.73):
            rect(-106, -68, 212, 136, "3affd246", PAPER, 2, 5)
            if t > 1.82:
                v = max(0, 1 - (t - 1.82) * 3.3)
                rect(-103, -63, 212, 136, "660a1022", r=5)
                with pose(0, -400 * v * v, 1 + 0.4 * v, 20 * v):
                    rect(-106, -62, 212, 136, "5f291a", r=5)
                    rect(-106, -68, 212, 136, "da8a39", "452619", 2, 5)
                    rng = random.Random(43)
                    for i in range(740):
                        x, y = rng.uniform(-104, 101), rng.uniform(-66, 65)
                        line(
                            x, y, x + 2, y - 1, rng.choice(["50ffdf8e", "60683420"]), 1
                        )
                    for m in (0, 5):
                        rect(
                            -98 + m,
                            -60 + m,
                            196 - 2 * m,
                            120 - 2 * m,
                            None,
                            "552e1c",
                            2,
                            2,
                        )
                    txt("WELCOME", 13, 36, "502d1d", 0, TITLE)
                    for y in [-35, 34]:
                        for x in range(-64, 65, 16):
                            poly(
                                [(x - 3, y), (x, y - 4), (x + 3, y), (x, y + 4)],
                                "572f1f",
                            )
        # Glazed pot, leaves and contact shadow.
        with pose(-134, 40):
            oval(5, 1, 30, 8, "660c1822")
            poly([(-23, -44), (-16, 0), (15, 0), (23, -44)], "a03d25")
            rect(-25, -48, 50, 10, "ed7740", r=2)
            for i in range(7):
                with pose(0, -46, 1, -60 + 20 * i + 2 * sin(i + t * 4)):
                    h = 48 + 30 * sin(i * 1.4) ** 2
                    path(
                        [(0, 0), (-18, -30, 0, -h), (18, -34, 0, 0)],
                        "0f4338" if i % 2 else "297551",
                        None,
                    )
                    line(0, -2, 0, 5 - h, "709858", 1)
    fade(0, 0, 360, 270, "fc0b1d30", "000b1d30")
    txt("MUMBAI   /   MARKET AVERAGE", 69, 12)
    txt(f"₹{RATE:,} per sq ft", 98, 21)
    head(f"≈ {SALARY/RATE:.1f} SQ FT", 185, 65, t)
    txt("Knight Frank India   •   Jan–Jun 2026", 215, 12)


def flat(t):
    fade(0, 0, 360, 640, "075967", "102a40")
    for i in range(65):
        line(0, i * 10, 360, i * 10, "196dd7d9", 0.6)
        line(i * 10, 0, i * 10, 640, "196dd7d9", 0.6)
    with pose(180, 292, 1 + 0.32 * (1 - ease(t * 1.8)), 4 * (1 - ease(t * 1.6))):
        with pose(-133, -106, 1.33):
            # 200 by 160 plan in half-foot units
            rect(0, 0, 200, 160, "156c75", PAPER, 3)
            for x, y, w, h in [
                (0, 0, 85, 84),
                (0, 84, 85, 76),
                (148, 0, 52, 68),
                (85, 0, 36, 53),
            ]:
                rect(x, y, w, h, "135562", PAPER, 2)
            for y in [9, 94]:
                rect(8, y, 46, 56, "8ed4c5", PAPER, 1, 2)
                for x in [10, 32]:
                    rect(x, y + 2, 19, 11, PAPER, r=2)
                line(8, y + 18, 54, y + 18, TEAL, 1)
                rect(59, y, 18, 11, None, PAPER, 1)
                oval(68, y + 5, 3, 3, GOLD)
            for x, y in [(85, 62), (85, 107), (148, 45), (121, 29)]:
                line(x, y, x, y + 15, "156c75", 3)
                line(x, y, x - 13, y + 7, PAPER, 1)
                path([(x - 13, y + 7), (x - 10, y + 15, x, y + 15)], None, PAPER, 0.6)
            rect(153, 5, 42, 13, None, PAPER, 0.9)
            rect(182, 18, 13, 45, None, PAPER, 0.9)
            for x in (163, 175):
                oval(x, 11, 4, 4, None, PAPER, 0.7)
            rect(160, 90, 35, 62, "258388", PAPER, 1, 3)
            for y in [93, 112, 131]:
                rect(162, y, 24, 17, "86cbbf", PAPER, 0.7, 2)
            rect(135, 103, 16, 36, None, PAPER, 1, 5)
            rect(94, 6, 19, 25, None, PAPER, 0.8)
            oval(102, 40, 5, 7, None, PAPER, 0.7)
            for x in [16, 48, 161]:
                line(x, 160, x + 16, 160, TEAL, 4)
                line(x, 160, x + 16, 160, PAPER, 1)
            rect(110, 149, 4.4, 3, GOLD)
            oval(112, 150, 4 + (t * 15) % 12, 4 + (t * 15) % 12, None, GOLD, 0.8)
            line(0, -10, 200, -10, "87dfd4", 0.7)
            for x in [0, 200]:
                line(x, -13, x, -7, PAPER, 0.7)
    txt("AT THE MARKET AVERAGE", 67, 12)
    head("1,000 SQ FT", 141, 61, t, PAPER)
    if t > 0.48:
        with pose(180, 439, punch((t - 0.48) * 1.6), -3):
            rect(-113, -25, 226, 51, GOLD, r=2)
            txt(f"≈ ₹{RATE*AREA/1e7:.2f} CRORE", 14, 35, INK, 0, TITLE)


def years(t):
    city(t, 426)
    u = ease(t / 2.36)
    with pose(180, 457, 1 + (0.018 * (1 - u))):
        rect(-96, -270, 192, 280, INK)
        rect(-67, -283, 134, 13, "243649")
        rect(-41, -294, 50, 11, INK)
        line(-52, -280, -52, -309, INK, 2)
        light(-52, -309, 2, RED)
        for j in range(25):
            y = -16 - j * 10.1
            rect(-100, y - 2, 200, 1.2, "4b5360")
            for i in range(12):
                x = -89 + i * 15
                rect(
                    x,
                    y,
                    11,
                    6.4,
                    GOLD if j * 12 + i < round(AREA * RATE / SALARY * u) else "294055",
                )
                line(x + 5, y, x + 5, y + 6, INK, 0.8)
        rect(-110, -5, 220, 22, INK)
    fade(0, 0, 360, 180, "ff0b1d30", "000b1d30")
    txt("₹50,000 SAVED EVERY MONTH", 63, 12)
    head(f"≈ {round(YEARS*u)} SAAL", 136, 64, t, GOLD)
    rect(65, 422, 230, 36, RED, r=3)
    txt("₹0 spent   •   Fixed price & salary", 445, 12)
    if t > 2.35:
        for i in range(9):
            a.spark(
                100 + i * 19,
                190 + 50 * sin(i + t * 3),
                0.48 * abs(sin(i + t * 6)),
                PAPER,
            )


def coast(t):
    fade(0, 0, 360, 640, "143851", "028392")
    for i in range(12):
        x = (i * 47 + 8 * t) % 400 - 30
        y = 155 + i * 29
        path(
            [(x, y), (x + 5, y - 4, x + 10, y), (x + 15, y - 4, x + 20, y)],
            None,
            "6588ded5",
            1,
        )
    # Schematic peninsula and harbour, from the north-west suburbs to Colaba.
    with pose(177, 315, 0.80 + 0.026 * t):
        with pose(-176, -300):
            land = [
                (119, 119),
                (135, 146),
                (128, 169),
                (140, 189),
                (131, 208),
                (136, 253),
                (148, 269),
                (140, 285),
                (152, 292),
                (162, 288),
                (160, 299),
                (146, 303),
                (149, 318),
                (139, 331),
                (148, 344),
                (145, 361),
                (129, 373),
                (118, 372),
                (115, 396),
                (109, 408),
                (120, 409),
                (139, 398),
                (144, 406),
                (124, 433),
                (120, 451),
                (129, 443),
                (154, 417),
                (165, 398),
                (167, 374),
                (181, 362),
                (177, 343),
                (189, 323),
                (202, 315),
                (215, 322),
                (237, 306),
                (239, 287),
                (216, 277),
                (229, 251),
                (221, 231),
                (231, 202),
                (242, 171),
                (263, 146),
                (236, 101),
                (167, 92),
            ]
            with pose(3, 6):
                poly(land, "06354b", INK, 1)
            poly(land, "eec67b", PAPER, 2)
            p = sk.Path()
            p.addPoly(land, True)
            with pose():
                a.c.clipPath(p)
                for i in range(40):
                    line(50, 100 + i * 11, 310, 190 + i * 11, "88fffde0", 2)
                    line(90 + i * 9, 120, 10 + i * 9, 460, "88fffde0", 1)
                rng = random.Random(70)
                for j in range(188):
                    x = rng.uniform(110, 260)
                    y = rng.uniform(140, 430)
                    h = (5 + rng.random() * 10) * ease((t - 0.8 - j * 0.006) * 3)
                    if h > 0:
                        rect(x, y - h, 5, h, "aa6243")
                        rect(x, y - h, 3, h, "df8652")
                        rect(x, y - h, 5, 2, PAPER)
                poly(
                    [(192, 127), (237, 138), (225, 212), (188, 187), (167, 191)],
                    "69a173",
                )
            poly(
                [
                    (324, 187),
                    (295, 190),
                    (306, 219),
                    (279, 251),
                    (273, 277),
                    (286, 292),
                    (277, 339),
                    (296, 357),
                    (286, 374),
                    (270, 429),
                    (295, 456),
                    (303, 504),
                    (427, 503),
                    (427, 131),
                ],
                "58b8a4",
                PAPER,
                1,
            )
            for j in range(7):
                x = 108 + 5 * cos(t * 3 + j) - j * 1.5
                line(x, 193 + 22 * j, x + 12, 193 + 22 * j, GOLD, 1.5)
                poly(
                    [
                        (x + 12, 189 + 22 * j),
                        (x + 16, 193 + 22 * j),
                        (x + 12, 197 + 22 * j),
                    ],
                    GOLD,
                )
            txt("ARABIAN", 269, 12, PAPER, 52)
            txt("SEA", 284, 12, PAPER, 52)
            for x, y, s in [
                (143, 245, "Juhu"),
                (175, 289, "BKC"),
                (140, 419, "Colaba"),
            ]:
                line(x, y, 244, y - 17, INK, 1)
                oval(x, y, 4, 4, RED, PAPER, 1.5)
                rect(232, y - 29, 60, 21, INK, r=2)
                txt(s, y - 14, 11, PAPER, 262)
    fade(0, 0, 360, 225, "ff0b1d30", "000b1d30")
    head("ITNA MEHENGA" if t < 1.08 else "LIMITED LAND", 98, 43, t)
    if t < 1.08:
        txt("KYUN?", 140, 38, PAPER, face=TITLE)
    else:
        txt("Mumbai   /   Schematic map", 123, 12)


def walker(x, y, s, t, i):
    swing = sin(t * 8 + i * 2)
    with pose(x, y, s):
        oval(0, 0, 16, 2, "5522171c")
        y0 = -30 + abs(swing) * 2
        for d in [-1, 1]:
            k = d * swing
            foot = 12 * k
            lift = 5 * max(0, d * cos(t * 8 + i * 2))
            path(
                [
                    (0, y0),
                    (foot * 0.57 + lift * 0.88, -15 - lift * 0.4),
                    (foot, -3 - lift),
                ],
                None,
                INK,
                5,
            )
            line(foot, -2 - lift, foot + 4, -2 - lift, INK, 3)
        with pose(0, y0):
            c = [PAPER, RED, GOLD, "49b6ab", "657198"][i % 5]
            rect(-6, -22, 13, 23, c, r=3)
            line(1, -21, 2, -25, "aa5835", 5)
            oval(2, -29, 5, 6, "b9633b")
            oval(1, -32, 6, 4, INK)
            if i % 2:
                oval(-4, -28, 4, 6, INK)
                oval(-5, -33, 3, 3, INK)
            rect(-11, -19, 7, 17, INK, r=3)
            path([(0, -18), (-5 * swing, -8), (-10 * swing, -2)], None, "ad5d38", 3.5)
            line(0, -18, -5 * swing, -9, c, 5)
            if i % 3 == 0:
                rect(-10 * swing - 6, 0, 15, 10, "6c3e29", INK, 1, 1)
                rect(-10 * swing - 2, -3, 6, 4, None, INK, 0.8, 1)


def offices(t):
    city(t, 427)
    with pose(-t * 15, 0):
        for i, (x, w, h) in enumerate(
            [
                (-15, 92, 181),
                (70, 110, 254),
                (171, 65, 216),
                (231, 100, 298),
                (330, 105, 187),
            ]
        ):
            tower(x, 418, w, h, "173347", "316077", i + 5, True)
        for j in range(7):
            x = 71 * j
            rect(x, 375, 64, 42, "102e44", "548396", 2)
            rect(x + 18, 381, 27, 38, "fda569")
            line(x + 31, 381, x + 31, 417, INK, 2)
        rect(0, 365, 440, 8, INK)
    fade(0, 418, 360, 222, "e98d58", INK)
    for i in range(8):
        line(i * 60 - 30, 420, i * 130 - 200, 500, "ad724f", 1)
    for j in range(3):
        for i in range(13):
            walker(
                (i * (37 + j * 11) + t * (35 + j * 16) + j * 29) % 560 - 70,
                422 + j * 27,
                0.82 + 0.34 * j,
                t + i,
                j + i,
            )
    fade(0, 0, 360, 213, "ff0b1d30", "000b1d30")
    head("OFFICE KE PAAS", 112, 43, t)
    txt("BANDRA KURLA COMPLEX", 65, 12)
    if t > 0.88:
        with pose(180, 240, punch((t - 0.88) * 1.6)):
            path(
                [
                    (0, 54),
                    (-7, 41, -38, 10, -38, -7),
                    (-38, -60, 38, -60, 38, -7),
                    (38, 12, 9, 39, 0, 54),
                ],
                RED,
                PAPER,
                2,
                True,
            )
            poly(
                [(-22, -8), (0, -27), (22, -8), (16, -8), (16, 9), (-16, 9), (-16, -8)],
                PAPER,
            )
            rect(-5, -4, 10, 13, RED)


def train(t):
    with pose(t * 231 - 75, 370):
        for i in range(6):
            with pose(-i * 173, 0):
                rect(-176, -49, 25, 39, INK)
                for x in [-133, -42]:
                    rect(x, -68, 23, 10, "45556a", r=2)
                    for d in [0, 12]:
                        oval(x + d, 1, 5, 5, INK)
                poly(
                    [
                        (-170, 0),
                        (-170, -62),
                        (-26, -62),
                        (-16, -59),
                        (-2, -26),
                        (-2, -6),
                        (-17, 0),
                    ],
                    "ede3ce",
                    INK,
                    1,
                )
                rect(-170, -52, 141, 27, "162d44")
                poly([(-26, -57), (-16, -56), (-4, -27), (-26, -27)], INK)
                rect(-170, -23, 165, 11, "1484c7")
                rect(-170, -12, 164, 4, "124279")
                for x in range(-165, -44, 23):
                    rect(x, -48, 19, 18, "87d4d6", r=2)
                    oval(x + 8, -38, 4, 4, INK)
                    rect(x + 2, -34, 13, 4, INK, r=1)
                for x in [-146, -66]:
                    rect(x, -55, 22, 52, "c4d5dc", INK, 1)
                    for d in [2, 12]:
                        rect(x + d, -49, 8, 22, "345574", r=2)
                    line(x + 11, -54, x + 11, -4, INK, 1)
                light(-7, -19, 2, PAPER)
                txt("METRO", -14, 7, PAPER, -96)


def metro(t):
    city(t * 1.5, 425)
    for i in range(7):
        x = (95 * i - 67 * t) % 665 - 120
        rect(x, 382, 16, 88, "28415a")
        poly([(x - 13, 381), (x + 28, 381), (x + 16, 408), (x, 408)], INK)
        rect(x, 405, 4, 59, "996561")
    rect(0, 375, 360, 12, INK)
    line(0, 376, 360, 376, GOLD, 2)
    train(t)
    rect(0, 445, 360, 34, INK)
    for i in range(16):
        x = (37 * i - 100 * t) % 555 - 52
        rect(x, 432, 3, 14, INK)
    line(0, 433, 360, 433, INK, 3)
    fade(0, 0, 360, 272, "ff0b1d30", "000b1d30")
    txt("MUMBAI METRO   /   LINE 1", 68, 13)
    if t < 1.96:
        txt("71 MIN", 137, 46, PAPER, 92, TITLE, 117)
        txt("21 MIN", 137, 46, GOLD, 268, TITLE, 117)
        line(162, 119, 197, 119, GOLD, 3)
        path([(188, 110), (197, 119), (188, 128)], None, GOLD, 3)
        txt("Journey time   /   MMRDA", 166, 12)
        line(63, 202, 297, 202, INK, 6)
        line(63, 202, 63 + 234 * ease(t / 1.72), 202, GOLD, 5)
        for j in range(12):
            oval(63 + j * 234 / 11, 202, 6, 6, PAPER, INK, 2)
        light(63 + 234 * ease(t / 1.72), 202, 6, RED)
        txt("Versova", 231, 13, PAPER, 63)
        txt("Ghatkopar", 231, 13, PAPER, 291)
    else:
        head("+6–8%", 150, 75, t - 1.96)
        rect(29, 169, 302, 70, INK, r=4)
        txt("Assessed property values", 190, 15)
        txt("Within 1 km vs 1–3 km after opening", 209, 12, GOLD)
        txt("Suri & Cropper   •   2011–18 data", 227, 11, "a3d8d3")


def ending(t):
    with pose(180, 330, 1.16 - 0.15 * ease(t / 4.8)):
        with pose(-180, -330):
            city(t, 319)
            bridge(t)
            # The sun becomes a clock as the camera pulls back from the balcony.
            with pose(242, 231):
                z = ease((t - 1.6) / 0.8)
                if z:
                    with pose(0, 0, z):
                        for j in range(60):
                            line(
                                0,
                                -48,
                                0,
                                -42 if j % 5 == 0 else -46,
                                INK,
                                1.5 if j % 5 == 0 else 0.6,
                            )
                            a.c.rotate(6)
                        for theta, h in [(t * 12, 23), (t * 144, 37)]:
                            with pose(0, 0, 1, theta):
                                line(0, 5, 0, -h, INK, 3)
                        oval(0, 0, 3, 3, RED)
            for x in range(0, 376, 20):
                rect(x, 416, 2, 91, INK)
            rect(0, 410, 360, 7, INK)
            rect(0, 489, 360, 170, INK)
            # A family on the balcony. The child points towards the clock.
            with pose(109, 493, 1):
                for x in [-10, 11]:
                    line(x, 0, x, -69, INK, 15)
                path(
                    [
                        (-27, -65),
                        (-24, -128, -29, -139, -7, -143),
                        (11, -145, 24, -140, 26, -116),
                        (23, -64),
                    ],
                    INK,
                    None,
                )
                line(0, -135, 0, -157, INK, 17)
                oval(0, -162, 16, 20, INK)
                oval(-1, -171, 17, 15, INK)
                line(-21, -129, -32, -86, INK, 12)
                line(19, -131, 43, -86, INK, 11)
                path(
                    [(-27, -82), (-21, -131, -19, -132, -11, -138)], None, "b76945", 1.8
                )
            with pose(198, 493):
                path(
                    [
                        (-35, 0),
                        (-17, -73, -36, -122, -5, -126),
                        (24, -130, 15, -84, 33, 0),
                    ],
                    INK,
                    None,
                )
                oval(0, -142, 15, 20, INK)
                oval(5, -153, 13, 13, INK)
                oval(8, -163, 8, 8, INK)
                path([(13, -146), (30, -104, 6, -115, 24, -71)], None, INK, 12)
                line(-14, -113, -34, -82, INK, 11)
                path([(12, -123), (24, -115, 10, -88, 21, -68)], None, "c87947", 2)
            with pose(154, 494 - 2 * sin(t * 4)):
                for x in [-6, 6]:
                    line(x, 0, x, -41, INK, 8)
                rect(-13, -75, 26, 44, INK, r=6)
                oval(0, -83, 12, 14, INK)
                path([(-7, -67), (-20, -71, -28, -92)], None, INK, 7)
                with pose(8, -66, 1, -106 * ease((t - 1.65) / 1.1)):
                    line(0, 0, 33, 17, INK, 7)
                    line(33, 17, 42, 21, INK, 3)
            for x in [-4, 343]:
                rect(x, 0, 21, 513, INK)
    if t < 2.32:
        head("SQUARE FEET", 125, 56, t, PAPER)
    else:
        head("APNA WAQT", 125, 63, t - 2.32)
        txt("BHI.", 174, 41, PAPER, face=TITLE)


# Roman Hindi captions. The vertical bar separates lines in one beat.
CAPTIONS = [
    (0, "Mumbai mein|₹50,000 ki poori salary se"),
    (1.98, "kitna ghar milega?"),
    (3.35, "3.3 square feet."),
    (5.14, "Yaani…"),
    (5.86, "bas itna sa doormat!"),
    (7.30, "Ab 1,000 square feet|chahiye?"),
    (9.55, "Ek rupaya bhi|kharch mat karo."),
    (11.45, "Phir bhi 25 saal!"),
    (13.0, "Itna mehenga kyun?"),
    (14.18, "Samandar ki wajah se|zameen kam hai."),
    (16.24, "Aur office ke paas"),
    (17.53, "ghar sabko chahiye."),
    (19.10, "Metro ne safar|chhota kiya?"),
    (21.20, "Toh wahaan bhi|bhaav badh sakte hain."),
    (23.85, "Mumbai mein aap|square feet ke saath…"),
    (26.22, "apna waqt bhi|khareedte ho."),
]
SHOTS = [
    (0, opening),
    (3.35, mat),
    (7.30, flat),
    (9.55, years),
    (13, coast),
    (16.24, offices),
    (19.1, metro),
    (23.85, ending),
]


def frame(surface, t):
    a.c = surface.getCanvas()
    a.c.clear(a.color(INK))
    with pose(0, 0, surface.width() / 360):
        start, draw = next(v for v in reversed(SHOTS) if v[0] <= t)
        draw(t - start)
        fade(0, 448, 360, 50, "000b1d30", "fc0b1d30")
        rect(0, 498, 360, 142, INK)
        cue, words = next(v for v in reversed(CAPTIONS) if v[0] <= t)
        rows = words.split("|")
        for i, s in enumerate(rows):
            txt(
                s,
                530 + 25 * (i - (len(rows) - 1) / 2) + 5 * (1 - ease((t - cue) * 8)),
                21,
                GOLD if i == 1 or len(rows) == 1 else PAPER,
                limit=292,
            )
        line(43, 570, 317, 570, "273e4d", 1.5)
        line(43, 570, 43 + 274 * t * FPS / FRAMES, 570, GOLD, 1.5)
    return surface.makeImageSnapshot()


def render(folder, audio, width):
    folder.mkdir(exist_ok=True, parents=True)
    mix = folder / "mix.wav"
    if audio.resolve() != mix.resolve():
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                str(audio),
                "-map",
                "0:a:0",
                "-ar",
                "48000",
                str(mix),
            ],
            check=True,
        )
    surface = sk.Surface(width, width * 16 // 9)
    encode_frames(folder, width, (frame(surface, i / FPS) for i in range(FRAMES)))
    mux_and_check(folder, FRAMES, width)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--audio",
        type=Path,
        required=True,
        help="28.8 s voice/music mix or the finished MP4",
    )
    parser.add_argument("--out", type=Path, default=Path("outputs/mumbai"))
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    render(args.out, args.audio, 360 if args.preview else 1080)
