"""Hand-painted stage, props and special effects on a 360 by 640 canvas."""

from math import cos, sin

from .art import INK, SKIN, ellipse, fade, house, line, path, poly, pose, rect, spark


def room():
    # Worn plaster and a rain-lit kitchen window
    fade(-500, -200, 1400, 930, "292043", "c66e4c")
    for x in range(-300, 700, 42):
        rect(x, 0, 2, 430, "28793e45")
        for y in range(40, 390, 54):
            poly(
                [(x + 12, y), (x + 17, y + 8), (x + 12, y + 16), (x + 7, y + 8)],
                "1cde9171",
            )
    for x in [0, 340]:
        rect(x - 8, 40, 30, 487, "713744", INK, 2)
        rect(x + 6, 40, 11, 487, "9e5440")
    rect(-10, 40, 400, 21, "733d41", INK, 2)
    rect(-10, 61, 400, 6, "bd7657")
    rect(68, 98, 224, 224, "814649", INK, 4, 7)
    fade(77, 108, 206, 200, "12183c", "588faa")
    ellipse(215, 164, 28, 28, "ffeac1")
    ellipse(205, 154, 26, 26, "202d57")
    for j in range(23):
        ellipse(83 + (j * 71) % 194, 113 + (j * 47) % 88, 1.2, 1.2, "d8e6ff")
    for j in range(5):
        with pose(103 + 39 * j, 224 + 13 * sin(j * 3.4), 0.37):
            house(0, 0, 1, "37476b", "292943", "212546")
            for k in (0, 34):
                rect(
                    k - 7, 25, 14, 31, "ffc067" if (j + k) % 3 else "4c7a97", None, 0, 6
                )
    rect(74, 294, 213, 26, "714250", INK, 2)
    for x in (76, 180, 284):
        rect(x - 4, 99, 8, 206, "633840", INK, 1.7)
    rect(75, 197, 210, 9, "633840", INK, 1.7)
    rect(54, 302, 252, 16, "c68355", INK, 2, 3)
    for x, flip in ((57, 1), (303, -1)):
        with pose(x, 94, flip, 0, 1):
            path(
                [
                    (-5, 0),
                    (69, 0),
                    (62, 84, 26, 140),
                    (47, 178, 42, 229),
                    (5, 219, -14, 231),
                    (-1, 145),
                    (-5, 0),
                ],
                "287078",
                INK,
                2.5,
            )
            for j in range(3):
                path(
                    [
                        (11 + 21 * j, 5),
                        (18 + 11 * j, 81, 6 + 7 * j, 143),
                        (13 + 9 * j, 184, 0 + 15 * j, 220),
                    ],
                    None,
                    "184755",
                    4,
                )
            rect(-4, 134, 35, 11, "f79d57", INK, 2, 5)
    rect(34, 86, 293, 8, "c58c60", INK, 2, 4)
    for x in (30, 330):
        rect(x - 13, 319, 25, 28, "bc6347", INK, 2, 5)
        for j in (-1, 0, 1):
            with pose(x, 321, 0.75, 39 * j):
                path([(0, 0), (-20, -23, 0, -40), (17, -31, 0, 0)], "4d8b6b", INK, 2)
                line(0, -8, 0, -31, "83b185", 1.4)
    for j in range(10):
        rect(j * 51 - 65, 350, 50, 320, "9e5346", "613338", 1)
        rect(j * 51 - 65, 350, 49, 4, "c78358")
    for i in range(16, 0, -1):
        ellipse(180, 145, 13 * i, 16 * i, "06ffb33d")
    line(180, -32, 180, 63, INK, 5)
    ellipse(180, 100, 20, 23, "ffef9e", INK, 2.3)
    path(
        [
            (123, 97),
            (138, 58, 168, 59),
            (169, 50),
            (191, 50),
            (193, 59),
            (225, 63, 237, 97),
            (180, 109, 123, 97),
        ],
        "ce5637",
        INK,
        3,
    )
    path([(146, 83), (147, 74, 164, 68)], None, "ffb56b", 6)
    ellipse(180, 100, 56, 6, "ffd484", INK, 2.5)
    ellipse(180, 105, 15, 10, "fff7c4")
    for a in (-1, 1):
        poly(
            [(180 + a * 45, 103), (180 + a * 177, 448), (180, 448), (180, 103)],
            "0affda88",
        )


def rain(t):
    for j in range(46):
        x = 100 + (j * 77.41) % 163
        y = 112 + ((j * 43 + t * (142 + j * 3)) % 167)
        line(x, y, x - 4, y + 11, "7160bbff", 1.1)
    for j in range(12):
        x = (t * 9 + j * 39) % 330 + 15
        y = 143 + ((j * 47 - 8 * t) % 168)
        ellipse(x, y, 1.1, 1.1, "9affd67e")


def counter(home=True, y=371):
    rect(-270, y, 1000, 450, "a36646" if home else "d68a4c", INK, 3)
    for j in range(7):
        v = y + 22 + 31 * j + 4 * j * j
        line(-285, v, 700, v, "763940", 2)
        line(-280, v + 2, 700, v + 2, "a4ffd697", 1.2)
        for k in range(8):
            x = -99 + (k * 99 + j * 181) % 591
            path([(x, v - 12), (x + 17, v - 17, x + 47, v - 12)], None, "687a3837", 1.3)
            ellipse(x + 25, v - 8, 10, 1.5, "4f89422e")
    if home:
        fade(-260, y, 920, 270, "00ffc26b", "a329152b")


def bell(x, y, s, t, bounce=0):
    with pose(x, y, s):
        ellipse(2, 0, 49, 7, "6729172a")
        with pose(0, -6 - 7 * bounce, 1, sin(t * 47) * 15 * bounce):
            ellipse(0, -58, 9, 12, "df7e25", INK, 3)
            ellipse(0, -58, 4, 6, "793b2e", INK, 1.6)
            ellipse(0, -2, 40, 8, "a05123", INK, 3)
            ellipse(sin(t * 39) * 18 * bounce, 0, 8, 9, "ffc233", INK, 2.5)
            path(
                [
                    (-43, -7),
                    (-27, -18, -33, -54, 0, -54),
                    (33, -54, 27, -18, 43, -7),
                    (0, 5, -43, -7),
                ],
                "ec8a1b",
                INK,
                3,
            )
            path(
                [
                    (-36, -9),
                    (-26, -19, -31, -50, -3, -52),
                    (11, -52, 12, -20, 23, -8),
                    (-5, -3, -36, -9),
                ],
                "ffce3a",
                None,
            )
            path([(-22, -24), (-19, -40, -9, -43)], None, "fff5a8", 6)
            ellipse(-24, -17, 3, 3, "fff6b2")
            path(
                [
                    (-43, -10),
                    (-6, -2, 43, -10),
                    (48, -9, 45, -3),
                    (0, 7, -45, -3),
                    (-47, -9, -43, -10),
                ],
                "ffd858",
                INK,
                2.6,
            )
            path([(-15, -6), (0, -4, 11, -6)], None, "fffcd1", 2)
            spark(17, -42, 0.56 + 0.18 * sin(t * 4))
        if bounce > 0.025:
            for j in (-1, 1):
                with pose(48 * j, -31, j, 0, 1):
                    for k in range(3):
                        v = 12 * k - 12
                        line(2, v, 3 + 15 * bounce, v * 1.5, "fff8cb", 3)
                    path([(23, -20), (38, 0, 23, 20)], None, "ffce60", 2)


def cookie(x, y, s, angle):
    with pose(x, y, s, angle):
        ellipse(0, 2, 19, 19, "a75a26", INK, 2.4)
        ellipse(0, -1, 18, 18, "eda34e", "703226", 1.6)
        for j in range(7):
            ellipse(
                12 * sin(3 * j + 1) * min(1, j),
                12 * cos(3 * j + 1) * min(1, j),
                2.6,
                3.3,
                "653234",
            )
        path([(-14, -6), (-12, -14, -4, -15)], None, "ffdb85", 2)


def jar(x, y, s):
    with pose(x, y, s):
        ellipse(0, 0, 40, 6, "5a462130")
        rect(-33, -63, 66, 62, "bab8e4eb", INK, 3, 13)
        rect(-36, -72, 72, 14, "bdeef1", INK, 2.5, 6)
        rect(-30, -79, 60, 9, "b0633d", INK, 2, 4)
        rect(-26, -52, 5, 26, "fff7e4", None, 0, 3)
        for i in range(7):
            ellipse(-14 + 6 * i, -9 - i % 2 * 3, 2, 2, "914e25")
        cookie(4, -34, 0.8, 32)
        line(-12, -20, 18, -48, "bf3837", 4)


def plate(x, y, s):
    with pose(x, y, s):
        ellipse(3, 7, 71, 17, "7037162c")
        ellipse(0, 3, 68, 17, "79a2a6", INK, 2.5)
        ellipse(0, 0, 70, 17, "fff3d6", INK, 2.5)
        ellipse(0, 0, 61, 13, "9ad7d3", "206378", 1.9)
        ellipse(0, 0, 55, 11, "f5e3bb")


def half(x, y, s, d, angle, inside=True):
    with pose(x, y, s, angle):
        with pose(0, 0, d, 0, 1):
            path(
                [
                    (-2, -22),
                    (26, -26, 46, -11, 42, 4),
                    (40, 19, 25, 21, -1, 17),
                    (-5, 13, -1, 6),
                    (-4, 0, -1, -6),
                    (-4, -15, -2, -22),
                ],
                "bb5727",
                INK,
                2.6,
            )
            path(
                [(0, -21), (15, -22, 40, -17, 40, 2), (31, 13, 13, 14, 0, 10)],
                "ed963e",
                None,
            )
            path([(12, -19), (18, -16, 20, -5)], None, "ffe0a4", 5)
            path([(27, -15), (32, -11, 33, -6)], None, "ffdb92", 3)
            if inside:
                ellipse(0, -2, 11, 19, "ffdf95", "9e502b", 1.8)
                for j in range(7):
                    ellipse(
                        6 * sin(j * 15), j * 4 - 14, 1.1 + cos(j) ** 2, 1.7, "e8ae57"
                    )


def bread(x, y, s):
    with pose(x, y, s):
        for d in (-1, 1):
            half(d * 1.5, 0, 1, d, 0, False)
        path([(-5, -20), (3, -22, 6, -20), (7, 16), (-2, 18, -6, 16)], "ea933e", None)
        line(-2, -22, 4, -8, "ffe1a1", 5)


def hand(x, y, side, col, scale=1):
    with pose(x, y, scale):
        with pose(0, 0, side, 0, 1):
            path([(13, -16), (49, -8, 169, 14), (175, 61), (13, 19)], col, INK, 3)
            ellipse(17, 0, 8, 20, "ffe29b", INK, 2)
            ellipse(0, 0, 18, 17, SKIN, INK, 3)
            path([(1, 3), (-20, -2, -13, -14), (-6, -25, 8, -13)], SKIN, INK, 2.4)
