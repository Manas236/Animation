"""Vector drawing vocabulary for the recurring cast, in 360 x 640 stage units."""

import os
import random
from contextlib import contextmanager
from functools import lru_cache
from math import cos, pi, sin

import skia as sk

INK = "271c27"
MILK = "fff6df"
CREAM = "fff1cf"
SKIN = "ffe1af"
GOLD = "ffc83c"
RED = "d84238"
TEAL = "167f82"
# Each worker process owns its canvas. Set the current surface before drawing.
c: sk.Canvas | None = None
TAU = pi * 2


def color(s):
    return int(("ff" if len(s) == 6 else "") + s, 16)


@lru_cache(4096)
def paint(s, w=0):
    a = sk.Paint(Color=color(s), AntiAlias=True)
    if w:
        a.setStyle(sk.Paint.kStroke_Style)
        a.setStrokeWidth(w)
        a.setStrokeCap(sk.Paint.kRound_Cap)
        a.setStrokeJoin(sk.Paint.kRound_Join)
    return a


@contextmanager
def pose(x=0, y=0, s=1, a=0, sy=None):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s if sy is None else sy)
    try:
        yield
    finally:
        c.restore()


def pen(fn, args, fill, edge, w):
    if fill:
        fn(*args, paint(fill))
    if edge and w:
        fn(*args, paint(edge, w))


def rect(x, y, w, h, col, edge=None, n=2, r=0):
    pen(c.drawRoundRect, (sk.Rect.MakeXYWH(x, y, w, h), r, r), col, edge, n)


def ellipse(x, y, w, h, col, edge=None, n=2):
    pen(c.drawOval, (sk.Rect.MakeLTRB(x - w, y - h, x + w, y + h),), col, edge, n)


def path(seq, fill=None, edge=INK, n=2, close=False):
    p = sk.Path()
    p.moveTo(*seq[0])
    for pt in seq[1:]:
        if len(pt) == 2:
            p.lineTo(*pt)
        elif len(pt) == 4:
            p.quadTo(*pt)
        else:
            p.cubicTo(*pt)
    if close:
        p.close()
    pen(c.drawPath, (p,), fill, edge, n)


def poly(seq, fill, edge=None, n=2):
    path(seq, fill, edge, n, True)


def line(x, y, u, v, col=INK, w=2):
    c.drawLine(x, y, u, v, paint(col, w))


def fade(x, y, w, h, top, bottom):
    p = sk.Paint()
    p.setShader(
        sk.GradientShader.MakeLinear([(x, y), (x, y + h)], [color(top), color(bottom)])
    )
    c.drawRect(sk.Rect.MakeXYWH(x, y, w, h), p)


@lru_cache(48)
def font(size):
    face = os.getenv("MARKET_FONT", "")
    f = (
        sk.Typeface.MakeFromFile(face)
        if face
        else sk.Typeface.MakeFromName("DejaVu Sans", sk.FontStyle.Bold())
    )
    return sk.Font(f, size)


def text(word, x, y, size, fill=MILK, edge=INK, w=4):
    f = font(size)
    left = x - f.measureText(word) / 2
    if edge:
        c.drawString(word, left, y, f, paint(edge, w))
    c.drawString(word, left, y, f, paint(fill))


def sunburst(x, y, t, r, col):
    with pose(x, y, 1, t * 12):
        for i in range(20):
            c.rotate(18)
            poly([(0, 0), (r, -r * 0.072), (r, r * 0.072)], col)


def cloud(x, y, s):
    with pose(x, y, s):
        path(
            [
                (-69, 0),
                (-64, -15, -45, -12),
                (-33, -41, -3, -29),
                (23, -68, 51, -24),
                (86, -24, 89, 0),
            ],
            "cefff9dc",
            None,
        )


def house(x, y, s, wall, roof, shade):
    with pose(x, y, s):
        rect(-52, 0, 104, 184, wall)
        poly([(52, 0), (72, 25), (72, 184), (52, 184)], shade)
        rect(-52, 0, 104, 17, shade)
        rect(-55, 77, 109, 7, shade)
        rect(27, -58, 14, 49, wall)
        rect(25, -60, 19, 6, shade)
        poly([(-59, 3), (-30, -34), (37, -34), (62, 3)], roof)
        for j in range(3):
            line(-56 + 8 * j, -1 - 10 * j, 59 - 7 * j, -1 - 10 * j, "55ffe6b2", 1.4)
        for x0 in [-34, 0, 34]:
            rect(x0 - 9, 24, 18, 36, shade, None, 0, 7)
            rect(x0 - 7, 26, 14, 32, "5d5964", None, 0, 6)
            rect(x0 - 7, 36, 14, 21, "59787b")
            line(x0, 28, x0, 59, wall, 1.5)
            line(x0 - 8, 40, x0 + 8, 40, wall, 1.5)
            rect(x0 - 12, 58, 24, 4, "fff0c2")
        rect(-33, 96, 66, 88, "59424a", None, 0, 22)
        for j in range(4):
            rect(18 + 6 * (j % 2), 111 + j * 5, 11, 3, shade)


def booth(x, y, s, red):
    with pose(x, y, s):
        for a in (-82, 82):
            rect(a, -113, 7, 142, "985632", "563637", 1.6)
        rect(-80, -78, 160, 96, "5a3b39")
        for k in range(14):
            rect(-79 + 12 * k, -78, 3, 90, "442e2f")
        for i in range(9):
            col = red if i % 2 == 0 else "ffedc5"
            x0 = i * 22 - 99
            poly(
                [
                    (x0 * 0.89, -130),
                    ((x0 + 22) * 0.89, -130),
                    (x0 + 22, -87),
                    (x0, -87),
                ],
                col,
                "693829",
                0.7,
            )
            path([(x0, -87), (x0, -64, x0 + 22, -87)], col, "694237", 1.3)
        for i in range(3):
            for j in range(7):
                ellipse(
                    -71 + i * 50 + j * 7,
                    -23 - 8 * sin(j / 6 * pi),
                    6,
                    6,
                    ["ffa32b", "db453b", "a5bb52"][i],
                    "9a4f2c",
                    0.8,
                )
        rect(-85, -22, 170, 50, "ae6544", "703b36", 2)
        for k in range(12):
            line(-80 + k * 14, -20, -80 + k * 14, 24, "7d4937", 1)
        rect(-90, -21, 180, 9, "ebaf63", "653b2c", 1.7)


def street(sunset=False):
    rng = random.Random(71)
    fade(
        -1000,
        0,
        2360,
        270,
        "67366a" if sunset else "64bdd9",
        "ffb669" if sunset else "ffedba",
    )
    ellipse(248, 153, 57, 57, "fff5c2")
    for i in range(-4, 6):
        cloud(i * 135 + 12, rng.randrange(93, 210), rng.uniform(0.55, 1.2))
    for i in range(-12, 15):
        x = i * 60
        house(x, rng.randint(208, 249), 0.60, "e4b889", "c87858", "c49c80")
    for i in range(-6, 9):
        house(
            i * 106 + 6,
            rng.randint(150, 215),
            1.04,
            rng.choice(["f3bf7a", "ffe1a1", "f4ad73"]),
            "c25940",
            "c88862",
        )
    rect(-900, 337, 2150, 1090, "e6b67f")
    y = 337
    while y < 795:
        h = min(67, (y - 300) * 0.15)
        w = h * 2.45
        start = -720 + rng.random() * w
        for k in range(int(1920 / w) + 1):
            x = start + k * w
            rect(
                x,
                y,
                w - 1.3,
                h - 1.3,
                rng.choice(["edc38d", "f3cd95", "f2ca94", "efc68e", "f7d199"]),
                None,
                0,
                h * 0.17,
            )
            line(x + 3, y + 1, x + w - 4, y + 1, "68fff0c4", 1)
        y += h
    for i in range(-3, 6):
        x = 170 * i + 10
        poly([(x - 81, 355), (x + 62, 355), (x + 115, 397), (x - 37, 397)], "35553437")
        booth(x, 338, 0.82, "c54739" if i % 2 else "288484")
    for i in range(-2, 4):
        with pose(i * 310 - 60, 75):
            path([(0, 0), (155, 102, 310, 0)], None, "653e3b", 1.6)
            for j in range(10):
                f = (j + 0.5) / 10
                with pose(f * 310, 204 * f * (1 - f), 1, 32 * (1 - 2 * f)):
                    poly(
                        [(-11, 0), (11, 0), (0, 25)],
                        ["cf4935", "ffbf41", "fff0d2", "148b91"][j % 4],
                        "8a5240",
                        0.8,
                    )
    if sunset:
        rect(-930, -450, 2190, 1650, "58c33e24")


def coin(x, y, r, turn=0):
    with pose(x, y, r / 18):
        w = 4 + 14 * abs(cos(turn))
        ellipse(0, 2, w, 18, "ce6a27", INK, 2.5)
        ellipse(0, -1, w, 18, "ffdb42", INK, 2.3)
        ellipse(0, -1, w * 0.73, 13, "f9ac20", "e88418", 1.8)
        poly(
            [(0, -13), (w * 0.41, -1), (0, 10), (-w * 0.41, -1)], "fff18a", "d77c13", 1
        )
        path([(-w * 0.8, -7), (-w * 0.6, -15, 0, -16)], None, "fff9cc", 2)


def crate(x, y, s=1, a=0):
    with pose(x, y, s, a):
        rect(-44, -43, 88, 52, "8e4829", INK, 3, 4)
        for i in range(5):
            u = (i - 2) * 15
            v = -44 - (i % 2) * 7
            ellipse(u, v, 10, 10, "ff8d16", "7f3e28", 1.6)
            ellipse(u - 3, v - 4, 2.8, 1.9, "ffe18c")
            path(
                [(u, v - 9), (u + 1, v - 17, u + 10, v - 15), (u + 9, v - 8, u, v - 9)],
                "5b9442",
                "38553b",
                1.1,
            )
        for j in range(3):
            v = -43 + j * 17
            rect(-46, v, 92, 17, "df9148" if j != 1 else "f2ac59", "502830", 2, 2)
            line(-43, v + 2, 43, v + 2, "ffce73", 1.5)
            for k in range(3):
                u = k * 23 - 32
                path(
                    [(u, v + 9), (u + 9, v + 5 + j * 2, u + 16, v + 9)],
                    None,
                    "ad5f39",
                    0.8,
                )
        for u in [-40, 40]:
            rect(u - 5, -44, 10, 53, "ffbd64", INK, 2, 2)
            for v in [-37, 2]:
                ellipse(u, v, 1.7, 1.7, INK)
        ellipse(0, -17, 12, 11, CREAM, INK, 1.6)
        ellipse(0, -15, 6, 6, "fc6e23", "b4401b", 1)
        path([(0, -21), (0, -26, 6, -25), (5, -21, 0, -21)], "499451", None)


def wheel(x, y, r, ang):
    with pose(x, y, r / 24, ang):
        ellipse(0, 0, 24, 24, "734031", INK, 3)
        ellipse(0, 0, 18, 18, "432e32", "eba04c", 2)
        for j in range(4):
            c.rotate(45)
            line(-18, 0, 18, 0, "dc8e48", 3.5)
        ellipse(0, 0, 7, 7, "ffcd67", INK, 2)
        ellipse(0, 0, 3, 3, "785641")


def cart(x, y, s, t, load=10):
    with pose(x, y, s):
        ellipse(0, 0, 117, 10, "523c2232")
        for index in range(load):
            i, j = index % 2, index // 2
            crate((i - 0.5) * 88, -43 - j * 63, 0.94, 1.7 * sin(t * 17 + index))
        path([(-91, -33), (-116, -116), (-139, -119)], None, INK, 13)
        path([(-91, -33), (-116, -116), (-139, -119)], None, "be6837", 7)
        rect(-102, -39, 204, 18, "ffb046", INK, 3, 4)
        rect(-99, -30, 198, 6, "be5a2c")
        for a in [-69, 69]:
            wheel(a, -23, 23, t * 540)


def chair(x, y, s, t, parts=0):
    with pose(x, y, s):
        for side in [-1, 1]:
            off = side * parts * 22
            line(side * 26 + off, -54 + parts * 20, side * 34 + off, -5, INK, 11)
            line(side * 26 + off, -54 + parts * 20, side * 34 + off, -5, "c8773a", 6)
            wheel(side * 34 + off, -9, 10 + parts * 6, t * 160)
        with pose(0, -49 + parts * 16, 1, parts * 22):
            rect(-39, -7, 78, 13, "e29844", INK, 3, 4)
            with pose(32, -4, 1, parts * 69):
                rect(-3, -63, 10, 66, "b96634", INK, 3, 4)
                rect(-22, -60, 35, 25, "ffac50", INK, 3, 5)


def spark(x, y, s, col="fff49a"):
    with pose(x, y, s):
        poly(
            [(0, -15), (3, -3), (11, 0), (3, 3), (0, 15), (-3, 3), (-11, 0), (-3, -3)],
            col,
            "bc662c",
            1,
        )


def impact(x, y, s):
    with pose(x, y, s):
        for i in range(3):
            line(0, -8, 0, -24, INK, 6)
            line(0, -8, 0, -24, "fff6b1", 3)
            c.rotate(33)


def limb(start, end, w, fill):
    line(*start, *end, INK, w + 5)
    line(*start, *end, fill, w)


# shirt, shade, belt, hair, size. Keys match story.PEOPLE.
OUTFITS = {
    "r": ("ef5040", "b33332", "ffce55", "4a2728", 1),
    "n": ("1da4a3", "106471", "ffeea7", "302233", 1),
    "m": ("ba4562", "802c50", "ffc659", "302233", 1),
    "a": ("f7b733", "c97f1f", "fff6df", "33222c", 0.84),
    "d": ("8aa668", "5f7a48", "fff1cf", "e9e4dc", 0.97),
    "b": ("44536f", "2c3852", "d84238", "3a2b2e", 1.05),
}


def actor(
    who,
    x,
    y,
    s,
    t,
    mood="happy",
    look=1,
    run=0,
    carry=False,
    hold=False,
    sit=False,
    hammer=False,
    talk=0,
    tilt=0,
    tear=0,
    free_arm=False,
):
    ravi = who == "r"
    shirt, shade, belt, hair, size = OUTFITS[who]
    s *= size
    mum = who == "m"
    step = sin(t * 17) * run
    lift = abs(cos(t * 17)) * run
    bounce = lift * 12 + sin(t * 5) * 2
    with pose(x, y, s):
        ellipse(8, 0, 67 - lift * 8, 10, "593c2232")
        with pose(0, -bounce):
            for side in [] if sit else [-1, 1]:
                a = side * step
                u = side * 20 + a * 35
                v = -9 - min(0, -side * cos(17 * t)) * run * 15
                limb((side * 13, -63), (u, v - 2), 13, "513b46")
                with pose(u, v, 1, a * 23):
                    rect(-13, -7, 32, 16, "693c30", INK, 3, 7)
                    rect(-13, 3, 33, 7, CREAM, INK, 2.6, 3)
            with pose(0, -62, 1, 8 * run + 1.8 * sin(t * 4)):
                path(
                    [(-33, 8), (-28, -80, 0, -83), (30, -80, 36, 8), (10, 18, -33, 8)],
                    shirt,
                    INK,
                    3.6,
                )
                path(
                    [
                        (-30, 3),
                        (-29, -41, -19, -58),
                        (-23, -6, 32, 0),
                        (34, 7),
                        (0, 12, -30, 7),
                    ],
                    shade,
                    None,
                )
                path([(-30, 0), (0, 7, 33, 1)], None, INK, 4)
                path([(-21, -66), (-8, -40, 3, -38), (24, -64)], belt, INK, 2.6)
                if who == "b":
                    poly([(-13, -64), (0, -47), (13, -64)], "fff6df", INK, 2)
                    poly([(-5, -53), (5, -53), (8, -18), (0, -8), (-8, -18)], RED, INK, 2)
                if who == "d":
                    line(0, -40, 0, 2, "5f7a48", 2)
                    for v in (-32, -20, -8):
                        ellipse(0, v, 2, 2, "fff1cf")
                if mum:
                    path(
                        [(-27, -53), (7, -34, 24, -14), (34, 1), (11, -16, -32, -43)],
                        "ffae53",
                        INK,
                        1.8,
                    )
                    path([(-26, -44), (4, -26, 26, -6)], None, "ffe590", 2)
                for side in (-1, 1):
                    if free_arm == "both" or (free_arm and side == look):
                        continue
                    u = side * 41 - step * 26
                    v = -4 - abs(step) * 9
                    if carry:
                        u = side * 44
                        v = -35
                    elif hold and side == look:
                        u = side * 66
                        v = -49 + 5 * sin(5 * t)
                    elif sit and side == look:
                        u = side * 70
                        v = -52 + 5 * sin(6 * t)
                    elif hammer and side == look:
                        u = side * 61
                        v = -19 - 28 * cos(t * 17)
                    elif mood == "shock":
                        u = side * 52
                        v = -64
                    limb((side * 21, -47), (u, v), 12, shade)
                    ellipse(u, v, 10, 11, SKIN, INK, 2.9)
                    if hammer and side == look:
                        with pose(u, v, 1, 66 - 59 * cos(t * 17)):
                            rect(-3, -36, 7, 46, "cb8545", INK, 2, 2)
                            rect(-14, -42, 29, 13, "a5b6b5", INK, 2.5, 3)
                with pose(
                    0,
                    -119 + sin(t * 6) * 1.8,
                    1,
                    (-5 if mood == "smug" else 3) * look + step * 5 + tilt,
                ):
                    if mum:
                        ellipse(0, -13, 60, 58, hair, INK, 3)
                        ellipse(-20, -63, 31, 23, hair, INK, 3)
                        path([(-41, -51), (-13, -72, 4, -55)], None, GOLD, 4)
                    if who == "a":
                        for side in (-1, 1):
                            swing = 4 * sin(t * 5 + side) + 9 * run * sin(t * 17)
                            limb((side * 48, 6), (side * 66 + swing, 50), 15, hair)
                            ellipse(side * 66 + swing, 60, 8, 11, hair, INK, 2.6)
                            ellipse(side * 63 + swing, 46, 9, 6, RED, INK, 2.2)
                        ellipse(0, -12, 58, 55, hair, INK, 3)
                    for side in (-1, 1):
                        ellipse(side * 51, 12, 10, 13, "f6b97c", INK, 3)
                    ellipse(0, 0, 55, 54, SKIN, INK, 4)
                    ellipse(0, -5, 52, 47, "fff0cd")
                    for side in (-1, 1):
                        ellipse(side * 35, 18, 8.5, 4.5, "f7b395")
                    if mum:
                        path(
                            [
                                (-53, 3),
                                (-61, -54, -26, -60),
                                (23, -80, 52, -36),
                                (60, -12, 53, 1),
                                (37, -6, 30, -29),
                                (11, -12, -21, -26),
                                (-36, -25, -53, 3),
                            ],
                            hair,
                            INK,
                            3,
                        )
                        path([(-43, -27), (-28, -53, -4, -48)], None, "634151", 4)
                        path([(-39, -34), (-29, -53, -22, -51)], None, "ae8f89", 2)
                        ellipse(4 * look, -14, 3.4, 3.4, "b63635")
                        for side in (-1, 1):
                            ellipse(56 * side, 21, 4, 5, GOLD, INK, 1.5)
                            ellipse(
                                56 * side + sin(t * 4), 29, 5, 6, "ffca5b", INK, 1.6
                            )
                    elif ravi:
                        path(
                            [
                                (-51, -5),
                                (-59, -47, -33, -50),
                                (-1, -79, 45, -36),
                                (53, -22, 53, -7),
                                (31, -21, 18, -35),
                                (12, -26, -4, -24),
                                (0, -29, -1, -33),
                                (-25, -25, -39, -25),
                                (-44, -8, -51, -5),
                            ],
                            hair,
                            INK,
                            3,
                        )
                        path(
                            [
                                (-56, -25),
                                (-50, -82, 0, -68),
                                (37, -66, 49, -31),
                                (10, -43, -56, -25),
                            ],
                            shirt,
                            INK,
                            3.4,
                        )
                        path(
                            [(-49, -33), (-35, -65, -5, -64), (-27, -57, -29, -37)],
                            "ff7960",
                            None,
                        )
                        path([(-2, -68), (12, -58, 16, -37)], None, shade, 2)
                        ellipse(-8, -69, 7, 4, shade, INK, 2)
                        with pose(0, 0, look, 0, 1):
                            path(
                                [
                                    (-56, -27),
                                    (7, -48, 70, -29),
                                    (76, -24, 59, -19),
                                    (-12, -31, -51, -16),
                                    (-56, -17, -56, -27),
                                ],
                                RED,
                                INK,
                                3.2,
                            )
                            line(-38, -25, 7, -32, "ff9d66", 2.5)
                    elif who == "a":
                        path(
                            [
                                (-53, 2),
                                (-60, -50, -22, -60),
                                (24, -72, 48, -38),
                                (58, -16, 53, 2),
                                (47, -14, 34, -26),
                                (22, -13, 9, -27),
                                (-6, -12, -20, -27),
                                (-34, -12, -42, -22),
                                (-48, -12, -53, 2),
                            ],
                            hair,
                            INK,
                            3,
                        )
                        path([(-36, -38), (-20, -55, 4, -52)], None, "6b4a55", 4)
                    elif who == "d":
                        for side in (-1, 1):
                            path(
                                [
                                    (side * 40, -34),
                                    (side * 68, -36, side * 62, -6),
                                    (side * 66, 14, side * 50, 14),
                                    (side * 47, -8, side * 40, -34),
                                ],
                                hair,
                                INK,
                                2.8,
                            )
                        path([(-22, -44), (0, -52, 20, -45)], None, "e8c08a", 2.5)
                        path([(-17, -36), (0, -42, 16, -36)], None, "e8c08a", 2.2)
                    elif who == "b":
                        path(
                            [
                                (-52, 0),
                                (-62, -46, -30, -56),
                                (10, -70, 44, -44),
                                (58, -26, 52, 0),
                                (47, -18, 38, -32),
                                (0, -46, -34, -30),
                                (-46, -20, -52, 0),
                            ],
                            hair,
                            INK,
                            3,
                        )
                        path([(-30, -46), (0, -60, 26, -48)], None, "7b6263", 3)
                    else:
                        path(
                            [
                                (-51, 7),
                                (-74, -28, -45, -40),
                                (-59, -66, -19, -55),
                                (-8, -84, 12, -56),
                                (47, -70, 44, -43),
                                (69, -44, 51, 2),
                                (37, -8, 30, -29),
                                (11, -10, -13, -17),
                                (-4, -22, -4, -30),
                                (-24, -11, -42, -17),
                                (-46, 1, -51, 7),
                            ],
                            hair,
                            INK,
                            3.1,
                        )
                        path(
                            [(-44, -37), (-37, -51, -23, -45), (-5, -65, 4, -49)],
                            None,
                            "66404a",
                            4,
                        )
                        for side in (-1, 1):
                            ellipse(side * 22, -44, 17, 14, "a36831", INK, 3)
                            ellipse(side * 22, -45, 13, 10, "63b5ba", INK, 2.1)
                            line(side * 22 - 6, -41, side * 22 + 1, -50, "b7f9ef", 3)
                        line(-5, -45, 5, -45, INK, 4)
                    blink = (t + 0.29 * ravi) % 2.53 < 0.083
                    with pose(5 * look, 1):
                        for side in (-1, 1):
                            u = side * 20
                            if blink or mood == "relief":
                                path([(u - 8, 5), (u, -4, u + 8, 5)], None, INK, 3.2)
                            elif mood in ("shock", "worry"):
                                ellipse(u, 4, 13, 15, "fffdfa", INK, 2.7)
                                ellipse(u + look * 4, 5, 4, 6, INK)
                            elif mood == "tired":
                                path(
                                    [(u - 9, 3), (u + 7, 3), (u + 2, 12, u - 7, 7)],
                                    "fffdfa",
                                    INK,
                                    2.4,
                                )
                                ellipse(u + 2, 5, 2.5, 3, INK)
                                line(u - 5, 12, u + 2, 13, "bf7760", 1.7)
                            else:
                                ellipse(u + look * 3, 4, 5.4, 8, INK)
                                ellipse(u + look * 3 - 1.2, 1, 1.6, 2, "ffffff")
                            if mum and not blink:
                                path(
                                    [
                                        (u - 6, -1),
                                        (u, -7, u + 6, -1),
                                        (u + 9 * side, -4),
                                    ],
                                    None,
                                    INK,
                                    2,
                                )
                            if mood in ("sad", "brave") and not blink:
                                ellipse(u + 1, 8, 6, 1.8, "b99ddbe2")
                            if side == -look and tear > 0:
                                v = 12 + 28 * tear * tear
                                ellipse(u, v, 3, 5, "d176c4ed", "6197b1", 1)
                                ellipse(u - 1, v, 1, 2, "ffffff")
                            k = (
                                4
                                if mood == "angry"
                                else -5
                                if mood in ("worry", "tired", "sad", "brave")
                                else (-4 * side if mood == "curious" else -2)
                            )
                            by = -16 if mood == "shock" else -10
                            path(
                                [
                                    (u - side * 7, by + k),
                                    (u, by - 3, u + side * 7, by - k),
                                ],
                                None,
                                INK,
                                3.1,
                            )
                        if talk > 0.10:
                            width = 7 + 5 * abs(sin(t * 11.7))
                            ht = 1.3 + talk * 8
                            ellipse(0, 23, width, ht, "602633", INK, 2.3)
                            if ht > 4:
                                ellipse(
                                    0, 23 + ht * 0.52, width * 0.65, ht * 0.34, "ee7880"
                                )
                                if width > 9:
                                    line(
                                        -width * 0.55,
                                        23 - ht * 0.6,
                                        width * 0.55,
                                        23 - ht * 0.6,
                                        "fff6eb",
                                        2,
                                    )
                        elif mood in ("gentle", "brave"):
                            path([(-9, 22), (0, 29, 10, 21)], None, INK, 2.8)
                        elif mood == "curious":
                            ellipse(0, 24, 4, 5, "652431", INK, 2)
                        elif mood == "shock":
                            ellipse(1, 25, 9, 11, "582029", INK, 2.7)
                            ellipse(0, 30, 5, 3, "ef7871")
                        elif mood in ("tired", "angry", "worry", "sad"):
                            path([(-11, 27), (0, 19, 10, 25)], None, INK, 3)
                        elif mood == "smug":
                            path([(-8, 23), (2, 29, 13, 19)], None, INK, 3.4)
                        else:
                            path(
                                [(-14, 19), (0, 23, 15, 17), (6, 41, -10, 33, -14, 19)],
                                "7f3032",
                                INK,
                                2.8,
                            )
                            path(
                                [(-10, 21), (1, 23, 12, 20), (4, 28, -8, 26, -10, 21)],
                                "ffffff",
                                None,
                            )
                    if who == "d":
                        with pose(5 * look, 1):
                            for side in (-1, 1):
                                ellipse(side * 20, 5, 16, 15, "30bfe8f0", INK, 2.8)
                            line(-4, 4, 4, 4, INK, 2.8)
                            path(
                                [
                                    (0, 13),
                                    (-20, 11, -23, 22),
                                    (-10, 21, 0, 18),
                                    (10, 21, 23, 22),
                                    (20, 11, 0, 13),
                                ],
                                hair,
                                INK,
                                2.2,
                            )
                    if who == "b":
                        with pose(5 * look, 1):
                            path(
                                [
                                    (0, 13),
                                    (-13, 11, -16, 19),
                                    (0, 17, 16, 19),
                                    (13, 11, 0, 13),
                                ],
                                hair,
                                INK,
                                1.6,
                            )
                    if mood in ("worry", "tired") or (run and mood != "smug"):
                        for j in range(2):
                            with pose(
                                -look * (41 + j * 15),
                                -9 + ((t * 36 + 13 * j) % 27),
                                0.8 - j * 0.22,
                                look * 14,
                            ):
                                path(
                                    [
                                        (0, -11),
                                        (13, 9, 1, 12, 0, 10),
                                        (-10, 8, -5, 0, 0, -11),
                                    ],
                                    "76dbea",
                                    INK,
                                    2.4,
                                )
                    if mood == "shock":
                        impact(45, -49, 1.2)
                if carry:
                    crate(0, -15, 0.96, step * 2)
                    for side in (-1, 1):
                        ellipse(side * 41, -34, 10, 11, SKIN, INK, 3)
