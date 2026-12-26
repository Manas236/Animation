"""Reusable fitness montage shots. Drawn in the same units as the cast."""

from math import cos, exp, pi, sin

from . import art as a
from .art import (
    GOLD,
    INK,
    MILK,
    SKIN,
    TAU,
    actor,
    ellipse,
    fade,
    line,
    path,
    poly,
    pose,
    rect,
    text,
)
from .market import dust, ease, punch, streaks
from .story import PEOPLE

MINT = "74f5dd"
ORANGE = "ff7049"


def weight(x, y, s=1, angle=0):
    with pose(x, y, s, angle):
        rect(-45, -5, 90, 10, "acbacc", INK, 2, 3)
        for k in [-1, 1]:
            rect(22 * k - 9, -18, 18, 36, "455370", INK, 2, 4)
            rect(35 * k - 6, -14, 12, 28, "253445", INK, 2, 3)
            line(22 * k - 5, -13, 22 * k + 5, -13, "9cbed3", 2)
            line(22 * k - 6, 12, 22 * k + 6, 12, ORANGE, 2)


def studio():
    fade(0, 0, 360, 640, "10172d", "426480")
    fade(18, 79, 324, 257, "655586", "ff9871")
    ellipse(230, 217, 58, 58, "ffda87")
    for j in range(2):
        for i in range(13):
            x = 18 + i * 25
            y = 239 + 34 * j + 21 * sin(i * 4 + j)
            rect(x, y, 24, 340 - y, ["83506a", "463955"][j])
            rect(x + 4, y - 6, 8, 7, ["83506a", "463955"][j])
            for k in range(3):
                for m in range(3):
                    if (i + k + 3 * m) % 3:
                        rect(x + 4 + k * 6, y + 8 + 9 * m, 3, 4, "ffb16d")
    for i in range(5):
        x = 17 + 81 * i
        rect(x - 5, 78, 10, 260, "283044", INK, 2)
        rect(x + 3, 77, 2, 263, "a67580")
    for y in (77, 168, 309):
        rect(12, y, 334, 11, "132538", INK, 2)
        line(13, y, 347, y, "7a6179", 2)
    for x in (22, 96, 270, 344):
        poly([(x, 85), (x + 18, 85), (x - 27, 306), (x - 44, 306)], "19fff6d5")
    for x in (60, 300):
        path([(x - 37, 0), (x - 23, 55), (x + 30, 55), (x + 50, 0)], "384259", INK, 3)
        rect(x - 47, 49, 94, 14, "233347", INK, 2, 4)
        rect(x - 43, 60, 86, 7, "ffebbb", None, 0, 3)
        poly([(x - 43, 68), (x + 43, 68), (x + 98, 293), (x - 96, 293)], "0effc576")
    rect(0, 316, 360, 50, "213247", INK, 3)
    fade(0, 366, 360, 284, "58647b", "182339")
    for x in range(-7, 8):
        line(180 + x * 33, 366, 180 + x * 142, 670, "243149", 1.5)
    for y in [371, 385, 412, 468, 580]:
        line(0, y, 360, y, "26334b", 2)
        line(0, y + 2, 360, y + 2, "766c78", 1)
    poly([(172, 365), (305, 365), (360, 640), (6, 640)], "1dffb991")
    for x in [34, 326]:
        for h in (x - 32, x + 32):
            rect(h - 5, 212, 11, 176, "3b485c", INK, 2, 3)
            for i in range(13):
                ellipse(h, 218 + 12 * i, 1.8, 1.8, INK)
        for y in (268, 317, 366):
            rect(x - 46, y, 92, 9, "3c4960", INK, 2, 3)
            for k in range(-1, 2):
                ellipse(x + k * 29, y - 12, 14, 14, "273143", INK, 2)
                ellipse(x + k * 29, y - 12, 10, 10, "414d65", "93bbca", 1.4)
                ellipse(x + k * 29, y - 12, 4, 4, INK)


def dial(x, y, s, progress, label, accent, angle=0):
    with pose(x, y, s, angle):
        ellipse(0, 5, 108, 108, "17223c", INK, 4)
        ellipse(0, 0, 105, 105, "24334e", "b2c2d2", 3)
        ellipse(0, 0, 97, 97, "131d34", INK, 2)
        for j in range(60):
            with pose(0, 0, 1, 6 * j):
                line(
                    0,
                    -90,
                    0,
                    -82 + (j % 5 == 0) * 6,
                    accent
                    if j < (60 * progress if progress > 1 / 240 else 3600 * progress)
                    else "576880",
                    4 if j % 5 == 0 else 2,
                )
        text(label, 0, -22, 13, "a5b8cc", None)
        num = round(progress * 3600)
        text(f"{num // 60:02}:{num % 60:02}", 0, 22, 42, accent, None)
        for j in range(4):
            rect(-18 + 10 * j, 40, 5, 8 + 4 * j, accent, None, 0, 2)


def phone(t, u, who, swipe):
    fade(0, 0, 360, 640, "1d2043", "335578")
    for j in range(18):
        x = (31 + j * 83 + 14 * t) % 400 - 20
        y = (j * 141 - 42 * t) % 690 - 35
        ellipse(x, y, 7 + j % 7, 7 + j % 7, "22a4efff")
    with pose(
        175,
        284,
        1.06 if swipe else 0.91 + 0.11 * ease(u),
        (-8 + 13 * ease(u)) * (-1 if swipe else 1),
    ):
        rect(-107, -197, 219, 409, "647996", INK, 5, 30)
        rect(-108, -202, 216, 408, "131b2c", INK, 4, 29)
        rect(-100, -194, 200, 390, "253351", "607296", 1.6, 22)
        a.c.save()
        a.c.clipRect(a.sk.Rect.MakeXYWH(-97, -166, 194, 327))
        for j in range(2):
            offset = 348 * j - 348 * ease((u - 0.34) * 2.6) if swipe else 348 * j
            with pose(0, offset):
                fade(
                    -99,
                    -174,
                    198,
                    352,
                    "ff9273" if j or not swipe else "854fca",
                    "543d74" if j or not swipe else "4175a0",
                )
                a.sunburst(0, -11, t, 300, "30fff19c")
                actor(
                    "r" if (j and who != "r") else "n" if j else who,
                    0,
                    134,
                    1.26,
                    t,
                    "happy" if not j else "shock",
                    1,
                    hold=True,
                )
                for i in range(3):
                    px = 64 + sin(t * 4 + i) * 8
                    py = 129 - ((t * 70 + i * 110) % 265)
                    with pose(px, py, 0.79 + (i % 2) * 0.2):
                        path(
                            [
                                (0, 13),
                                (-31, -5, -9, -20, 0, -8),
                                (10, -22, 29, -5, 0, 13),
                            ],
                            "fc4e69",
                            "fff2dd",
                            1.8,
                        )
                rect(-84, 127, 86, 6, "f7f1df", None, 0, 4)
                rect(-84, 140, 59, 4, "b9efefef", None, 0, 2)
        a.c.restore()
        rect(-33, -190, 63, 11, "0f1422", None, 0, 8)
        rect(-33, 178, 66, 5, "ffffff", None, 0, 3)
        rect(-96, 159, 192, 4, "384561")
        rect(-96, 159, 192 * ((t * 0.58) % 1), 4, ORANGE)
    v = ease((u - 0.27) * 3.3)
    with pose(
        220 + 17 * sin(u * pi),
        406 - 149 * v if swipe else 386 + 22 * sin(t * 6),
        1,
        -32,
    ):
        rect(-19, -29, 40, 228, SKIN, INK, 3, 21)
        rect(-10, -22, 22, 24, "ffeccc", "e8bc93", 1.3, 9)
        line(-10, 26, 9, 26, "d29b7a", 1.7)
        rect(-20, 85, 99, 129, SKIN, INK, 3, 26)


def trainer(who, mood, g, t, u, shot, jaw=0):
    # Upper arms are anchored to the shoulders, then the hands drive the implements.
    cycle = t * 2.45
    jump = abs(sin(pi * cycle)) if shot == "rope" else 0
    phase = sin(pi * u) ** 2
    s = 1.29 if shot == "rope" else 1.32 if shot == "press" else 1.42
    y = 458 - jump * 26
    ellipse(180, 460, 84 - 27 * jump, 9, "6921152c")
    with pose(180, y, s):
        if shot == "rope" and cos(TAU * cycle) < 0:
            path(
                [
                    (-60, -91),
                    (-121, -91, -119, -252, 0, -252),
                    (119, -252, 121, -91, 60, -91),
                ],
                None,
                MINT,
                3,
            )
        actor(who, 0, 0, 1, g, mood, 1, free_arm="both", talk=jaw)
        for d in (-1, 1):
            z = phase if shot in ("lift", "press") else 0.12 + sin(t * 4) * 0.05
            if shot == "rope":
                x = d * (62 + 3 * cos(cycle * TAU))
                h = -92 + 6 * sin(cycle * TAU)
                ex = d * 36
                ey = -80
            elif shot == "press":
                x = d * (76 - 18 * z)
                h = -118 - z * 110
                ex = d * (61 + 8 * sin(pi * z))
                ey = -85 - z * 88
            else:
                f = z * (1 if d < 0 else 0.25)
                x = d * (49 + 21 * f)
                h = -52 - f * 72
                ex = d * (36 + 13 * f)
                ey = -77 - 5 * f
            shade = {"r": "c73535", "n": "167f82", "m": "aa3c65"}.get(who, a.OUTFITS[who][1])
            a.limb((d * 24, -107), (ex, ey), 13, shade)
            a.limb((ex, ey), (x, h), 11, SKIN)
            if shot == "rope":
                line(x - 4 * d, h + 7, x + 5 * d, h - 8, INK, 6)
            else:
                weight(x, h, 0.68, d * (7 - 13 * z))
            ellipse(x, h, 9, 10, SKIN, INK, 2.7)
        if shot == "rope" and cos(TAU * cycle) >= 0:
            drop = 117 * cos(TAU * cycle)
            path(
                [
                    (-62, -92),
                    (-112, -86 + drop, 0, -85 + drop),
                    (112, -86 + drop, 62, -92),
                ],
                None,
                MINT,
                3,
            )


def sneaker(t, u):
    y = (
        375
        - 92 * (1 - ease(u * 2.7))
        - 8 * exp(-15 * max(0, u - 0.39)) * abs(sin((u - 0.39) * 18))
    )
    ellipse(179, 389, 114, 12, "6520212e")
    with pose(169, y, 1.25, -12 + 12 * ease(u * 2.6)):
        rect(-59, -352, 65, 318, "272c48", INK, 4, 11)
        rect(-53, -97, 53, 64, "fff4cf", INK, 3)
        for v in (-89, -79):
            line(-50, v, -4, v, ORANGE, 4)
        path(
            [
                (-69, -10),
                (-66, -59, -57, -66),
                (-31, -47, -3, -68),
                (38, -30, 80, -30),
                (93, -22, 90, -4),
                (-70, -2),
            ],
            "ed4f3d",
            INK,
            4,
        )
        path(
            [
                (-69, -17),
                (-19, -5, 21, -15),
                (56, -9, 89, -17),
                (94, -2, 88, 4),
                (-65, 4),
                (-69, -17),
            ],
            MILK,
            INK,
            3,
        )
        path([(-55, -48), (-13, -45, -8, -23), (-44, -23)], "b73633", INK, 2)
        for k in range(4):
            line(-5 + 10 * k, -57 + k * 8, 7 + 10 * k, -63 + k * 8, "fff0d2", 4)
        for k in range(7):
            line(-56 + k * 21, 3, -49 + k * 21, 3, INK, 3)
    if 0.35 < u < 0.76:
        for d in (-1, 1):
            for k in range(5):
                f = (u - 0.35) / 0.41
                x = 180 + d * (94 + f * (33 + 7 * k))
                v = 391 - 24 * sin(f * pi) * sin(2 * k)
                line(x, v, x + d * 24 * (1 - f), v - 12 * k * (1 - f), GOLD, 2.9)


def gymshot(b, g, t, u, jaw):
    shot = b["shot"]
    who = PEOPLE.get(b.get("actor"), "r")
    mood = b.get("mood", "angry")
    if shot in ("feed", "swipe"):
        phone(t, u, who, shot == "swipe")
    elif shot in ("watch", "rush", "start"):
        a.rect(0, 0, 360, 640, "8d0b172e")
        speed = shot == "rush"
        end = shot == "start"
        if speed:
            streaks(g)
        progress = (15 + int(3585 * ease(u * 1.16))) / 3600 if speed else 15 / 3600
        if not end and not speed:
            progress = round(15 * ease(u * 1.78)) / 3600
        dial(
            180,
            272,
            1.14,
            progress,
            "SCREEN TIME" if speed else "YOUR TIME" if end else "ONE MORE",
            MINT if end else GOLD,
            -4 + 4 * ease(2 * u) if not end else 0,
        )
        if end:
            with pose(180, 442, punch(t * 1.95)):
                rect(-81, -23, 162, 46, MINT, INK, 3, 22)
                text("START NOW", 0, 7, 21, INK, None)
        if speed:
            for j in range(12):
                v = (g * 330 + j * 111) % 640
                x = 26 if j % 2 else 334
                line(x, v, x, v + 34, "82ffb972", 3)
    elif shot in ("focus", "power"):
        if shot == "power":
            a.sunburst(180, 264, g, 640, "44ffcc5b")
        actor(
            who,
            180,
            644 if shot == "focus" else 580,
            2.14 if shot == "focus" else 1.9,
            g,
            mood,
            1,
            talk=jaw,
            tilt=6 - 11 * ease(u),
            free_arm="both",
        )
        h = (
            387 + 281 * ease((u - 0.09) * 2.05)
            if shot == "power"
            else 372 + 10 * sin(t * 4)
        )
        for d in [-1, 1]:
            x0 = 180 + d * 47
            y0 = 415 if shot == "focus" else 375
            down = ease((h - 386) / 130)
            x1 = 170 + d * (49 + 27 * down)
            y1 = min(493, h + 11 + d * 6)
            a.limb((x0, y0), (x1, y1), 23, "c23434" if who == "r" else a.OUTFITS[who][1])
            if h >= 432:
                ellipse(x1, y1, 17, 18, SKIN, INK, 3)
        with pose(170, h, 1.1, 7):
            rect(-48, -55, 96, 162, "32364e", INK, 4, 14)
            rect(-41, -48, 37, 39, "141e35", INK, 2, 7)
            for x in (-31, -15):
                ellipse(x, -32, 6, 6, "39587e", INK, 2.5)
            if h < 432:
                for d in [-1, 1]:
                    ellipse(45 * d, 10, 14, 16, SKIN, INK, 3)
    elif shot == "shoe":
        sneaker(t, u)
    elif shot == "sprint":
        streaks(g)
        dust(121, 457, g)
        actor(who, 135 + 79 * u, 445, 1.52, g, mood, 1, 1, talk=jaw)
        for j in range(10):
            x = 475 - ((t * 636 + 134 * j) % 667)
            line(x, 463 + j * 13, x + 71, 463 + j * 13, "92ffd380", 3.6)
    else:
        trainer(who, mood, g, t, u, shot, jaw)
