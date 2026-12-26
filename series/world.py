"""Mix-and-match pieces: six places, three lights, weather, pets and body actions.

A scene names pieces (place, light, weather, shot, actor, act, pet). Nothing here
knows about a particular episode. Stage units are 360 x 640, floor near y=458.
"""

import random
from math import cos, exp, pi, sin

import skia as sk

from . import art as a
from .art import (
    GOLD,
    INK,
    MILK,
    OUTFITS,
    RED,
    SKIN,
    actor,
    cloud,
    ellipse,
    fade,
    limb,
    line,
    path,
    poly,
    pose,
    rect,
)

PLACES = ("street", "office", "school", "bedroom", "train", "terrace")
OUTDOOR = ("street", "terrace")
LIGHTS = ("day", "sunset", "night")
WEATHER = ("rain", "wind")
PETS = ("cat", "dog")
SKY = {
    "day": ("5fb6dc", "ffeec4"),
    "sunset": ("5b3a76", "ffb072"),
    "night": ("0f1636", "3b4f86"),
}
# Sets are tinted fully, people only slightly, so faces stay readable at night.
BACK = {"day": None, "sunset": "18ff8a3c", "night": "48101a48"}
TINT = {"day": None, "sunset": "1cff8a3c", "night": "24202a68"}


def halo(x, y, r, col, sy=1):
    """Soft round light. The colour fades to nothing at the edge."""
    p = sk.Paint(AntiAlias=True)
    p.setShader(
        sk.GradientShader.MakeRadial(
            (0, 0), r, [a.color(col), a.color("00" + col[-6:])]
        )
    )
    with pose(x, y, 1, 0, sy):
        a.c.drawCircle(0, 0, r, p)


# ---------------------------------------------------------------- body actions
def _rest(t, side):
    return side * 45, -60 + 2 * sin(t * 4 + side)


def pose_for(act, t, u):
    """Return left hand, right hand, held item. Hands are in the actor's own units."""
    left, right = _rest(t, -1), _rest(t, 1)
    item = None
    if act == "wave":
        right = (72 + 13 * sin(t * 11), -196)
    elif act == "point":
        right, item = (80 + 3 * sin(t * 7), -122), "finger"
    elif act == "phone":
        left, right, item = (-15, -84), (17, -82 + 2 * sin(t * 9)), "phone"
    elif act == "call":
        right, item = (55, -164), "handset"
    elif act == "read":
        left, right, item = (-33, -82), (33, -82), "book"
    elif act == "umbrella":
        right, item = (43, -102), "umbrella"
    elif act == "coffee":
        k = max(0, sin(t * 1.9))
        right, item = (46 - 24 * k, -86 - 52 * k), "cup"
    elif act == "eat":
        k = abs(sin(t * 3.4))
        right, item = (44 - 22 * k, -92 - 48 * k), "vadapav"
    elif act == "think":
        left, right = (16, -84), (24, -126 + 2 * sin(t * 3))
    elif act == "cheer":
        k = 14 * abs(sin(t * 7))
        left, right = (-70, -205 - k), (70, -205 - k)
    elif act == "facepalm":
        right = (15, -178 + 3 * sin(t * 8))
    elif act == "shrug":
        k = 7 * sin(min(1, u * 3) * pi)
        left, right = (-77, -104 - k), (77, -104 - k)
    elif act == "clap":
        k = 9 + 20 * abs(sin(t * 9))
        left, right = (-k, -98), (k, -98)
    elif act == "namaste":
        left, right = (-6, -98), (6, -98)
    elif act == "bag":
        right, item = (50, -48 + 2 * sin(t * 6)), "bag"
    elif act == "box":
        left, right, item = (-43, -78), (43, -78), "box"
    elif act == "torch":
        right, item = (64, -106 + 3 * sin(t * 3)), "torch"
    elif act == "stretch":
        k = min(1, u * 2.4)
        left, right = (-45 + 32 * k, -60 - 190 * k), (45 - 32 * k, -60 - 190 * k)
    elif act == "dance":
        k = sin(t * 7)
        left, right = (-66, -120 - 72 * k), (66, -120 + 72 * k)
    elif act == "type":
        left = (-22, -72 + 4 * sin(t * 23))
        right = (22, -72 + 4 * sin(t * 19 + 1))
    elif act == "write":
        right, item = (26 + 7 * sin(t * 13), -70 + 2 * sin(t * 19)), "pen"
    elif act == "trophy":
        left, right, item = (-15, -246), (15, -246), "trophy"
    return left, right, item


ACTS = (
    "idle wave point phone call read umbrella coffee eat think cheer facepalm shrug "
    "clap namaste bag box torch stretch dance type write trophy"
).split()


def held(item, left, right, t):
    x, y = right
    mid = ((left[0] + x) / 2, (left[1] + y) / 2)
    if item == "finger":
        limb((x, y - 2), (x + 19, y - 5), 7, SKIN)
    elif item == "phone":
        with pose(*mid, 1, 4):
            rect(-13, -25, 26, 42, "202a44", INK, 2.6, 5)
            ellipse(-6, -18, 2.6, 2.6, "7fb8d8")
    elif item == "handset":
        with pose(x + 1, y - 6, 1, 12):
            rect(-6, -23, 12, 40, "202a44", INK, 2.4, 4)
    elif item == "book":
        with pose(*mid):
            poly([(-38, -24), (0, -17), (0, 17), (-38, 10)], RED, INK, 3)
            poly([(38, -24), (0, -17), (0, 17), (38, 10)], "b93432", INK, 3)
            line(0, -17, 0, 17, INK, 3)
            line(-28, -9, -10, -5, "ffd9a8", 2.5)
    elif item == "umbrella":
        line(x, y + 14, x - 12, y - 176, INK, 7)
        line(x, y + 14, x - 12, y - 176, "8a5a3c", 3.5)
        with pose(x - 14, y - 160, 1, -4 + 2 * sin(t * 2)):
            path(
                [
                    (-98, 0),
                    (-90, -74, 0, -78),
                    (90, -74, 98, 0),
                    (82, -13, 65, 0),
                    (49, -13, 33, 0),
                    (16, -13, 0, 0),
                    (-16, -13, -33, 0),
                    (-49, -13, -65, 0),
                    (-82, -13, -98, 0),
                ],
                RED,
                INK,
                3.6,
            )
            for k in (-33, 33):
                path([(0, -77), (k * 1.5, -52, k, -2)], None, "9d2b2c", 2.4)
            path([(-74, -26), (-60, -54, -32, -64)], None, "ff8c78", 5)
    elif item == "cup":
        with pose(x + 2, y - 6):
            poly([(-11, -14), (11, -14), (8, 12), (-8, 12)], MILK, INK, 2.6)
            rect(-11, -7, 22, 9, "b4643b")
            for k in range(2):
                v = (t * 14 + 9 * k) % 20
                path(
                    [(k * 8 - 4, -20 - v), (k * 8 + 1, -25 - v, k * 8 - 4, -31 - v)],
                    None,
                    "90ffffff",
                    2.4,
                )
    elif item == "vadapav":
        with pose(x - 2, y - 11):
            path([(-17, 0), (-15, -20, 0, -19), (16, -20, 17, 0)], "e9a04e", INK, 2.6)
            rect(-15, -3, 30, 6, "7ea83f", INK, 1.6, 2)
            path([(-17, 3), (-12, 13, 0, 12), (13, 13, 17, 3)], "f1b566", INK, 2.6)
    elif item == "bag":
        with pose(x, y + 24, 1, 3 * sin(t * 6)):
            path([(-10, -16), (0, -32, 10, -16)], None, INK, 3.4)
            rect(-25, -17, 50, 38, "9a5b34", INK, 3, 5)
            rect(-25, -17, 50, 13, "7c4527", INK, 2.4, 5)
            rect(-5, -9, 10, 9, GOLD, INK, 1.8, 2)
    elif item == "box":
        with pose(*mid):
            rect(-41, -36, 82, 58, "d79a5c", INK, 3.2, 3)
            rect(-8, -36, 16, 58, "f0c98c")
            line(-41, -22, 41, -22, "a86f3c", 2)
    elif item == "torch":
        with pose(x, y + 12):
            halo(0, 12, 92, "80ffd27a")
            path([(-9, -3), (0, -21, 9, -3)], None, INK, 3)
            rect(-13, -4, 26, 34, "ffdf86", INK, 3, 5)
            ellipse(0, 15, 5, 8 + sin(t * 17), "ff9a3d")
            rect(-15, 26, 30, 7, "5c4350", INK, 2.4, 2)
    elif item == "pen":
        with pose(x, y, 1, 28):
            rect(-3, -24, 6, 32, "3e78c7", INK, 1.8, 2)
    elif item == "trophy":
        with pose(*mid):
            for d in (-1, 1):
                path([(d * 18, -38), (d * 38, -36, d * 14, -14)], None, INK, 5)
            path([(-21, -46), (21, -46), (18, -10, 0, -8), (-18, -10, -21, -46)], GOLD, INK, 3)
            rect(-4, -9, 8, 11, "e59b25", INK, 2)
            rect(-15, 1, 30, 9, "8a4b32", INK, 2.6, 2)
            path([(-13, -40), (-12, -25, -7, -18)], None, "fff3b8", 4)


def person(who, x, y, s, g, t, u, act="idle", mood="happy", look=1, run=0, sit=False, talk=0, tilt=0):
    """Draw a cast member with free arms. Hands follow the action, not the shirt."""
    size = OUTFITS[who][4]
    _, shade, *_ = OUTFITS[who]
    if act == "facepalm":
        tilt += 9
    if act == "think":
        tilt -= 6 * look
    if act == "phone":
        tilt += 3 * sin(t * 2)
    if act == "dance":
        tilt += 7 * sin(t * 7)
        x += 7 * sin(t * 7)
    hop = 15 * abs(sin(t * 7)) if act == "cheer" and not sit else 0
    if sit:
        # The seat sits behind. Thighs splay forward and the shins hang down.
        for d in (-1, 1):
            with pose(x, y, s * size):
                limb((d * 15, -58), (d * 27, -44), 15, "513b46")
                limb((d * 27, -44), (d * 25, -8), 13, "513b46")
                rect(d * 25 - 14, -10, 30, 14, "693c30", INK, 3, 6)
    actor(
        who, x, y - hop, s, g, mood, look,
        run=run, sit=sit, talk=talk, tilt=tilt, free_arm="both",
    )
    step = sin(g * 17) * run
    bounce = abs(cos(g * 17)) * run * 12 + sin(g * 5) * 2
    left, right, item = pose_for(act, t, u)
    if run > 0.5 and act == "idle":
        left, right = (-44 - 26 * step, -72 - 14 * step), (44 - 26 * step, -72 + 14 * step)
    with pose(x, y - hop, s * size):
        with pose(0, -bounce, look if item in (None, "finger") else 1, 0, 1):
            def arm(hand, d):
                sx, sy = d * 23, -107
                hx, hy = hand
                ex = (sx + hx) / 2 + d * (13 if hy > -130 else 17)
                ey = (sy + hy) / 2 + (13 if hy > -150 else 2)
                if hy < -200 and abs(hx) < 40:
                    # Overhead hands go around the head, never across the face.
                    ex, ey = d * 72, -172
                limb((sx, sy), (ex, ey), 12, shade)
                limb((ex, ey), (hx, hy), 11, shade)

            arm(left, -1)
            arm(right, 1)
            if item != "umbrella":
                held(item, left, right, t)
            for hx, hy in (left, right):
                ellipse(hx, hy, 10, 10.5, SKIN, INK, 2.8)
            if item == "umbrella":
                held(item, left, right, t)
                ellipse(right[0], right[1], 10, 10.5, SKIN, INK, 2.8)


def cat(x, y, s, t, walk=False, col="f0a14a"):
    step = sin(t * 11) if walk else 0
    with pose(x, y, s):
        ellipse(0, 0, 34, 6, "4a20162c")
        wag = 14 * sin(t * 3.1)
        path([(-24, -12), (-52, -14, -46 + wag * 0.4, -52 + wag)], None, INK, 12)
        path([(-24, -12), (-52, -14, -46 + wag * 0.4, -52 + wag)], None, col, 7)
        if walk:
            for k, d in ((-18, 1), (-8, -1), (12, -1), (21, 1)):
                limb((k, -16), (k + 8 * step * d, -3), 6, col)
            ellipse(1, -22, 30, 15, col, INK, 3)
            hx, hy = 30, -42
        else:
            path([(-27, 0), (-32, -42, 0, -46), (25, -42, 23, 0)], col, INK, 3)
            path([(-6, 0), (-4, -26, 8, -30), (18, -22, 17, 0)], "ffe7c2", None)
            for k in (3, 15):
                ellipse(k, -2, 7, 5, col, INK, 2.4)
            hx, hy = 7, -58
        with pose(hx, hy, 1, 5 * sin(t * 1.7)):
            for d in (-1, 1):
                poly([(d * 22, -8), (d * 19, -33), (d * 4, -18)], col, INK, 3)
                poly([(d * 18, -13), (d * 17, -25), (d * 9, -17)], "f7b0a0")
            ellipse(0, 0, 24, 20, col, INK, 3)
            for d in (-1, 0, 1):
                line(d * 6, -18, d * 5, -11, "b4652a", 3)
            shut = t % 3.1 < 0.1
            for d in (-1, 1):
                if shut:
                    line(d * 9 - 4, 0, d * 9 + 4, 0, INK, 2.6)
                else:
                    ellipse(d * 9, 0, 4.4, 5.6, INK)
                    ellipse(d * 9 - 1.4, -2, 1.5, 1.7, "ffffff")
                line(d * 14, 7, d * 29, 5, INK, 1.4)
                line(d * 14, 9, d * 28, 12, INK, 1.4)
            poly([(-3, 5), (3, 5), (0, 9)], "d8606a", INK, 1.2)
            path([(-6, 11), (-2, 14, 0, 9), (2, 14, 6, 11)], None, INK, 1.8)


def dog(x, y, s, t, walk=False, col="b98255"):
    step = sin(t * 12) if walk else 0
    with pose(x, y, s):
        ellipse(0, 0, 38, 6, "4a20162c")
        with pose(-26, -30, 1, 22 * sin(t * 13)):
            limb((0, 0), (-15, -20), 7, col)
        for k, d in ((-20, 1), (-10, -1), (14, -1), (23, 1)):
            limb((k, -20), (k + 9 * step * d, -3), 8, col)
        ellipse(1, -28, 33, 17, col, INK, 3)
        rect(16, -46, 9, 22, RED, INK, 2, 3)
        with pose(30, -54, 1, 4 * sin(t * 2.3)):
            ellipse(0, 0, 23, 21, col, INK, 3)
            ellipse(12, 7, 14, 11, "f3dcb8", INK, 2.4)
            ellipse(23, 2, 5, 4.4, INK)
            path([(-6, -17), (-28, -20, -25, 9), (-15, 12, -9, -7)], "7d5133", INK, 2.8)
            ellipse(4, -5, 3.8, 5, INK)
            ellipse(3, -7, 1.3, 1.5, "ffffff")
            if t % 2 > 0.8:
                path([(10, 16), (11, 28, 17, 27), (21, 22, 19, 15)], "ee6f77", INK, 1.8)


# ---------------------------------------------------------------- backgrounds
def sky(light, top, bottom):
    fade(-360, top, 1080, bottom - top, *SKY[light])
    rng = random.Random(8)
    if light == "night":
        for _ in range(70):
            r = rng.uniform(0.6, 1.7)
            ellipse(rng.uniform(-360, 720), rng.uniform(top, bottom - 60), r, r, "d0e6efff")
        ellipse(272, 118, 27, 27, "fff3cf")
        ellipse(262, 111, 25, 25, "1c2650")
    elif light == "sunset":
        ellipse(110, bottom - 62, 74, 74, "38ffe2a0")
        ellipse(110, bottom - 62, 46, 46, "ffe39a")
    else:
        ellipse(290, 104, 34, 34, "fff6cc")
    if light != "night":
        for i in range(6):
            cloud(-300 + i * 190, rng.uniform(80, 190), rng.uniform(0.4, 0.85))


def skyline(light, base, seed=3, lo=70, hi=180):
    rng = random.Random(seed)
    wall = {"day": "a9bfca", "sunset": "7d4e74", "night": "1c2750"}[light]
    x = -370
    while x < 720:
        w = rng.randint(34, 66)
        h = rng.randint(lo, hi)
        rect(x, base - h, w, h + 4, wall)
        if rng.random() < 0.4:
            line(x + w / 2, base - h - 20, x + w / 2, base - h, wall, 2.5)
        for cx in range(int(x) + 7, int(x + w) - 8, 12):
            for cy in range(int(base - h) + 9, int(base) - 10, 16):
                if rng.random() < 0.55:
                    rect(cx, cy, 5, 8, {"day": "c9dbe2", "sunset": "ffbd7c", "night": "ffd884"}[light])
        x += w + rng.randint(-4, 7)


def lamppost(x, y, light):
    with pose(x, y):
        ellipse(4, 2, 24, 6, "40201a2c")
        rect(-10, -16, 20, 18, "33425c", INK, 3, 3)
        rect(-4, -296, 8, 284, "3f5070", INK, 3)
        path([(0, -294), (4, -328, 40, -322)], None, INK, 11)
        path([(0, -294), (4, -328, 40, -322)], None, "3f5070", 5)
        poly([(26, -322), (64, -322), (74, -300), (16, -300)], "33425c", INK, 3)
        rect(22, -301, 46, 7, "ffe9a6" if light != "day" else "e8eef0", INK, 2, 3)


def bg_street(light):
    sky(light, 0, 380)
    skyline(light, 366, 5, 90, 210)
    rng = random.Random(21)
    walls = {
        "day": ["f0c08c", "e79c7c", "a8c9b4", "f2dca4"],
        "sunset": ["c9785f", "a9575c", "8d6a80", "d59560"],
        "night": ["39406b", "473a63", "2f4a68", "50466a"],
    }[light]
    lit = {"day": "7fa9b8", "sunset": "ffc77c", "night": "ffdc8c"}[light]
    dark = {"day": "63889a", "sunset": "6b4560", "night": "1b2447"}[light]
    x = -366
    k = 0
    while x < 720:
        w = rng.choice([118, 136, 150])
        top = rng.randint(118, 196)
        wall = walls[k % 4]
        rect(x, top, w, 284, wall, INK, 3)
        rect(x - 5, top - 9, w + 10, 13, "5d4658", INK, 2.6)
        for j in range(3):
            for i in range(3):
                wx = x + 13 + i * (w - 26) / 3
                wy = top + 20 + j * 45
                if wy > 262:
                    continue
                rect(wx, wy, 24, 28, lit if rng.random() < 0.55 else dark, INK, 2.2, 2)
                line(wx + 12, wy, wx + 12, wy + 28, INK, 1.4)
                rect(wx - 3, wy + 28, 30, 4, "5d4658")
        rect(x + 11, 320, w - 22, 72, "4a4458" if k % 3 else lit, INK, 3)
        if k % 3:
            for v in range(326, 390, 9):
                line(x + 14, v, x + w - 14, v, "2c2a3c", 1.6)
        col = [RED, "1d8a8c", "e79a2d"][k % 3]
        for i in range(6):
            q = (w - 6) / 6
            path(
                [(x + 3 + i * q, 300), (x + 3 + i * q, 322), (x + 3 + (i + 0.5) * q, 332, x + 3 + (i + 1) * q, 322), (x + 3 + (i + 1) * q, 300)],
                col if i % 2 else MILK, INK, 1.6,
            )
        rect(x + 1, 293, w - 2, 9, "5d4658", INK, 2)
        x += w
        k += 1
    pave = {"day": ("d8c7ac", "bda88c"), "sunset": ("b37b68", "8d5a5c"), "night": ("414a72", "2c3459")}[light]
    fade(-360, 392, 1080, 92, *pave)
    for i in range(-9, 18):
        line(i * 46, 392, i * 58 - 60, 484, "38202030", 2)
    line(-360, 430, 720, 430, "38202030", 2)
    rect(-360, 482, 1080, 12, "8c8a94" if light != "night" else "56608a", INK, 2.4)
    fade(-360, 494, 1080, 150, "4d5160" if light != "night" else "1d2443", "33364a" if light != "night" else "12172f")
    for i in range(-5, 9):
        poly([(i * 92, 566), (i * 92 + 48, 566), (i * 92 + 42, 578), (i * 92 - 8, 578)], "d8cfa8" if light != "night" else "6d7296")
    for i in (-268, 46, 372, 640):
        lamppost(i, 462, light)


def window_frame(x, y, w, h, light, seed):
    a.c.save()
    a.c.clipRect(sk.Rect.MakeXYWH(x, y, w, h))
    sky(light, y - 40, y + h)
    skyline(light, y + h, seed, 30, int(h * 0.62))
    a.c.restore()
    rect(x, y, w, h, None, INK, 4)
    rect(x - 3, y - 3, w + 6, h + 6, None, "8d6a55", 5)
    line(x + w / 2, y, x + w / 2, y + h, "8d6a55", 4)


def bg_office(light):
    fade(-360, 0, 1080, 400, "dfe6e4", "bfd0d2")
    for i in range(-5, 10):
        rect(i * 88, 0, 82, 26, "f6f8f2", "a9b8ba", 1.5)
        rect(i * 88 + 14, 8, 54, 9, "ffffff" if light == "day" else "fff2c0", None, 0, 3)
    for i in range(-2, 4):
        window_frame(i * 190 - 8, 58, 164, 168, light, 11 + i)
    for i in range(-2, 4):
        x = i * 260 + 176
        rect(x, 244, 96, 62, "e9c98f", INK, 3, 2)
        for k, col in enumerate(["ffe45c", "ff8d7a", "8fe0c0", "9cc7ff", "ffe45c"]):
            with pose(x + 14 + (k % 3) * 28, 256 + (k // 3) * 24, 1, (k * 37) % 11 - 5):
                rect(0, 0, 18, 17, col, "6d5b48", 1)
    fade(-360, 372, 1080, 270, "8b8f9f", "565b70")
    for i in range(-8, 16):
        line(180 + (i - 4) * 50, 372, 180 + (i - 4) * 150, 640, "307c7f90", 2)
    for i in range(-3, 5):
        x = i * 178 - 60
        rect(x, 318, 150, 12, "c98f5b", INK, 3, 3)
        for v in (x + 10, x + 132):
            rect(v, 330, 9, 66, "5c6680", INK, 2.4)
        rect(x + 42, 264, 66, 44, "27304a", INK, 3, 4)
        rect(x + 47, 269, 56, 33, "7fd3e6" if i % 2 else "a4e0b0")
        for v in range(4):
            line(x + 52, 275 + v * 7, x + 76 + (v * 17) % 22, 275 + v * 7, "ffffff", 2)
        rect(x + 70, 308, 10, 11, "27304a", INK, 2)
        rect(x + 14, 303, 14, 15, RED if i % 2 else GOLD, INK, 2.2, 2)
    for x in (-150, 330, 610):
        rect(x - 17, 356, 34, 42, "c8643f", INK, 3, 4)
        for k in range(-3, 4):
            with pose(x, 360, 1, k * 19):
                path([(0, 0), (-13, -42, 0, -78), (13, -42, 0, 0)], "4b8f63", INK, 2.4)


def bg_school(light):
    fade(-360, 0, 1080, 400, "f6dfaa", "eec27f")
    rect(-360, 262, 1080, 132, "7fa99a")
    rect(-360, 256, 1080, 9, "5b8174", INK, 2)
    for x in (-352, 470):
        window_frame(x, 74, 190, 158, light, 17)
    rect(-96, 68, 440, 180, "8a5836", INK, 4, 4)
    rect(-85, 79, 418, 156, "2b5a4b", INK, 2.4)
    chalk = "c8f2f4e6"
    a.text("2 + 2 = 4", 32, 124, 20, chalk, None)
    a.text("A  B  C  D", 38, 158, 17, "a0f2f4e6", None)
    a.text("TRY AGAIN", 248, 214, 15, "ffe08a", None)
    path([(206, 176), (206, 106)], None, chalk, 2.4)
    path([(206, 176), (306, 176)], None, chalk, 2.4)
    path([(206, 170), (230, 168), (252, 148), (270, 151), (300, 112)], None, "ffb59c", 3.4)
    ellipse(-48, 194, 20, 20, None, chalk, 2.2)
    poly([(10, 214), (32, 178), (54, 214)], None, chalk, 2.2)
    rect(-85, 235, 418, 7, "c98f5b", INK, 2)
    for i in range(18):
        x = -350 + i * 61
        poly([(x, 28), (x + 34, 28), (x + 17, 56)], [RED, GOLD, "2a8f90", "f08d5a"][i % 4], INK, 2)
    line(-360, 28, 720, 28, INK, 2.4)
    fade(-360, 392, 1080, 252, "c08a58", "85553a")
    for i in range(1, 9):
        line(-360, 392 + i * i * 4, 720, 392 + i * i * 4, "406b3f2a", 2)
    for i in range(-3, 6):
        x = i * 150 - 40
        rect(x, 338, 108, 13, "d59a5a", INK, 3, 3)
        rect(x + 9, 351, 8, 50, "8a5836", INK, 2.4)
        rect(x + 91, 351, 8, 50, "8a5836", INK, 2.4)
        rect(x + 22, 326, 38, 11, [RED, "3e78c7", "4b8f63"][i % 3], INK, 2.2, 2)


def bg_bedroom(light):
    wall = {"day": ("9fc4cf", "d8e2cd"), "sunset": ("a86f86", "eab08a"), "night": ("2b2f5c", "55508a")}[light]
    fade(-360, 0, 1080, 400, *wall)
    for i in range(-9, 18):
        rect(i * 44, 0, 3, 392, "14ffffff")
    window_frame(24, 74, 150, 150, light, 29)
    for d, x in ((1, 8), (-1, 190)):
        with pose(x, 62, d, 0, 1):
            path([(0, 0), (40, 0), (30, 80, 34, 178), (0, 182), (0, 0)], "e48a5b", INK, 3)
            line(13, 6, 12, 174, "b9623f", 3)
    rect(-8, 54, 214, 8, "8a5836", INK, 3, 4)
    rect(214, 84, 66, 86, "f5e6c4", INK, 3)
    ellipse(247, 118, 18, 18, RED, INK, 2.2)
    path([(222, 164), (240, 136), (250, 150), (262, 130), (274, 164)], "2a8f90", INK, 2)
    rect(212, 214, 134, 9, "9a653f", INK, 3, 2)
    for k, (w, h, col) in enumerate([(13, 42, RED), (11, 36, "3e78c7"), (15, 45, GOLD), (11, 33, "4b8f63"), (13, 40, "8d5fa8")]):
        rect(222 + k * 17, 214 - h, w, h, col, INK, 2.2, 2)
    ellipse(324, 203, 11, 11, "f5e6c4", INK, 2.4)
    for i in range(-3, 6):
        window_frame(i * 400 + 440, 80, 130, 140, light, 31) if i in (-2, 0) else None
    fade(-360, 392, 1080, 252, "a87454", "6d4639")
    for i in range(-8, 16):
        line(180 + (i - 4) * 48, 392, 180 + (i - 4) * 140, 640, "405a3428", 2)
    for off in (-430, 206, 560):
        with pose(off, 0):
            rect(6, 268, 14, 138, "7c4a2f", INK, 3, 4)
            rect(10, 338, 190, 54, "f3ead5", INK, 3, 8)
            path([(56, 334), (120, 322, 200, 336), (204, 396), (54, 396), (56, 334)], "3e78a8", INK, 3)
            for k in range(3):
                line(84 + 38 * k, 334, 82 + 38 * k, 394, "7fb2d4", 5)
            rect(18, 318, 50, 26, "fffaf0", INK, 3, 11)
            rect(8, 392, 194, 12, "7c4a2f", INK, 3, 3)
    ellipse(96, 480, 200, 34, "b04a4c", INK, 2.6)
    ellipse(96, 480, 176, 27, None, "f0c98c", 3)


def bg_train(light):
    # Suburban-train coach. Scenery and hand grips are drawn live.
    fade(-360, 0, 1080, 400, "cfd9d6", "9fb3b4")
    rect(-360, 0, 1080, 44, "eef2ec", INK, 2.6)
    for i in range(-3, 7):
        rect(i * 130 - 40, 12, 84, 13, "fffbe0", INK, 2, 6)
    rect(-360, 268, 1080, 124, "5d8f91", INK, 3)
    rect(-360, 276, 1080, 9, GOLD)
    fade(-360, 392, 1080, 252, "6d7480", "434957")
    for i in range(-20, 40):
        for j in range(4):
            ellipse(i * 30 + 15 * (j % 2), 410 + j * 24, 4, 1.8, "38ffffff")
    for i in range(-2, 4):
        x = i * 188 - 8
        rect(x, 322, 160, 24, "3d6f9c", INK, 3, 7)
        rect(x, 286, 160, 40, "4c86b8", INK, 3, 8)
        for k in range(1, 4):
            line(x + 40 * k, 290, x + 40 * k, 320, "2f5c86", 2.4)
        for v in (x + 14, x + 138):
            rect(v, 346, 9, 48, "77838f", INK, 2.4)


def bg_terrace(light):
    sky(light, 0, 400)
    skyline(light, 352, 41, 60, 190)
    rng = random.Random(4)
    for i in range(-3, 6):
        x = i * 150 - 40
        h = rng.randint(30, 78)
        wall = {"day": "d9a67f", "sunset": "8f5061", "night": "2b335e"}[light]
        rect(x, 366 - h, 126, h + 20, wall, INK, 2.6)
        if i % 2:
            rect(x + 30, 366 - h - 34, 44, 34, "26282f", INK, 2.6, 6)
            rect(x + 26, 366 - h - 38, 52, 8, "3b3e48", INK, 2.4, 3)
        else:
            line(x + 60, 366 - h - 46, x + 60, 366 - h, INK, 2.4)
            for v in (46, 36, 27):
                line(x + 60 - v / 3, 366 - h - v, x + 60 + v / 3, 366 - h - v, INK, 2)
    wall = {"day": ("e8c9a0", "c99e78"), "sunset": ("c27a62", "93535a"), "night": ("454e7a", "30385f")}[light]
    fade(-360, 340, 1080, 60, *wall)
    rect(-360, 332, 1080, 12, wall[0], INK, 3)
    for i in range(-6, 13):
        for k in (0, 1):
            ellipse(i * 60 + 18, 372, 8 + 5 * k, 8 + 5 * k, None, INK if k else wall[1], 2)
    floor = {"day": ("d9b48f", "a77f62"), "sunset": ("a86a5c", "6e4350"), "night": ("38416c", "20284a")}[light]
    fade(-360, 398, 1080, 246, *floor)
    line(-360, 398, 720, 398, INK, 3)
    for i in range(-9, 18):
        line(180 + (i - 4) * 46, 398, 180 + (i - 4) * 150, 640, "30201824", 2)
    for v in (424, 466, 536):
        line(-360, v, 720, v, "30201824", 2)
    for x, col in ((-250, "4b8f63"), (330, "4b8f63"), (610, "4b8f63")):
        rect(x - 19, 384, 38, 38, "b85a3a", INK, 3, 4)
        for k in range(-2, 3):
            with pose(x, 386, 1, k * 24):
                path([(0, 0), (-12, -26, 0, -54), (12, -26, 0, 0)], col, INK, 2.4)


BACKGROUNDS = dict(
    street=bg_street, office=bg_office, school=bg_school,
    bedroom=bg_bedroom, train=bg_train, terrace=bg_terrace,
)


class View:
    """Three-screen-wide set, drawn once per light and reused for every frame."""

    def __init__(self, width, name):
        self.width, self.name, self.images = width, name, {}

    def image(self, light):
        if light not in self.images:
            keep = a.c
            surface = sk.Surface(self.width * 3, self.width * 16 // 9)
            a.c = surface.getCanvas()
            a.c.scale(self.width / 360, self.width / 360)
            a.c.translate(360, 0)
            BACKGROUNDS[self.name](light)
            self.images[light] = surface.makeImageSnapshot()
            a.c = keep
        return self.images[light]


# ---------------------------------------------------------------- live layers
def moving_window(g, light, pan):
    for i in range(-2, 4):
        x = i * 188 + pan
        if not -170 < x < 370:
            continue
        a.c.save()
        a.c.clipRect(sk.Rect.MakeXYWH(x, 74, 148, 154))
        fade(x, 74, 148, 154, *SKY[light])
        wall = {"day": "88a9b5", "sunset": "7d4e74", "night": "1c2750"}[light]
        glow = {"day": "bfd5dc", "sunset": "ffbd7c", "night": "ffd884"}[light]
        for k in range(16):
            bx = (k * 57 - g * 150) % 912 - 270
            h = 40 + (k * 47) % 74
            rect(bx, 228 - h, 50, h, wall)
            for q in range(3):
                rect(bx + 8 + q * 14, 238 - h, 6, 9, glow)
        for k in range(6):
            bx = (k * 190 - g * 620) % 1140 - 400
            rect(bx, 74, 8, 154, "384058")
        a.c.restore()
        rect(x, 74, 148, 154, None, INK, 4)
        rect(x - 4, 70, 156, 162, None, "7d8c93", 5)
        for k in range(1, 4):
            line(x, 74 + k * 38, x + 148, 74 + k * 38, "b04a5560", 3)


def grips(g):
    line(-20, 50, 380, 50, INK, 7)
    line(-20, 50, 380, 50, "c9d3d6", 3.4)
    for i in range(8):
        with pose(i * 54 - 6, 50, 1, 8 * sin(g * 3.1 + i * 0.35)):
            line(0, 0, 0, 24, "3a4452", 4)
            poly([(0, 22), (12, 44), (-12, 44)], None, INK, 7)
            poly([(0, 22), (12, 44), (-12, 44)], None, "f3ead5", 3.6)


def live(place, g, light, pan):
    if place == "train":
        moving_window(g, light, pan)
        grips(g)
    elif place == "terrace":
        for k in range(2):
            x = 80 + 170 * k + 22 * sin(g * 1.1 + 2 * k)
            y = 120 + 44 * k + 16 * cos(g * 1.4 + k)
            path([(x, y), (x + 40, y + 90, 170 + 60 * k, 340)], None, "70ffffff", 1.2)
            with pose(x, y, 1, 14 * sin(g * 2 + k)):
                poly([(0, -22), (17, 0), (0, 24), (-17, 0)], [RED, GOLD][k], INK, 2.6)
                line(0, -22, 0, 24, INK, 1.6)
                poly([(0, 24), (7, 36), (-7, 36)], "2a8f90", INK, 1.8)
    elif place == "bedroom":
        for k in range(12):
            x = k * 34 - 8
            y = 34 + 9 * sin(k * 1.3)
            on = sin(g * 3 + k * 1.9) > -0.2
            if on:
                ellipse(x, y, 11, 11, "30ffd884")
            ellipse(x, y, 4, 5, ["ffd884", "ff9a80", "8fe0c0"][k % 3] if on else "6d6480", INK, 1.6)
    elif place == "school":
        with pose(180 + pan, 0):
            line(0, 0, 0, 40, INK, 5)
            for k in (-1, 1):
                w = 78 * cos(g * 9)
                path([(0, 40), (k * w, 35), (k * w, 46), (0, 43)], "8c6a50", INK, 2.4)
            ellipse(0, 42, 11, 7, "d9c7a0", INK, 2.6)


def glow_pools(place, light, pan):
    if place != "street" or light == "day":
        return
    strength = "26" if light == "night" else "12"
    for i in (-268, 46, 372, 640):
        x = i + 45 + pan
        if -160 < x < 520:
            poly([(x - 24, 166), (x + 24, 166), (x + 104, 470), (x - 104, 470)], strength + "ffe9a6")
            ellipse(x, 470, 104, 15, strength + "ffe9a6")
            halo(x, 164, 74, "78fff1c0")
            ellipse(x, 164, 25, 11, "d0fff6d8")


def rainfall(g):
    for k in range(74):
        v = 620 + (k % 5) * 90
        x = (k * 67 - g * 95) % 420 - 25
        y = (k * 131 + g * v) % 720 - 60
        line(x, y, x - 4, y + 20 + k % 4 * 4, "78c4dcff", 1.5 + (k % 3) * 0.4)
    for k in range(13):
        q = (g * 2.3 + k * 0.37) % 1
        x = (k * 83 + int(g * 2.3 + k * 0.37) * 59) % 372 - 6
        y = 440 + (k * 29) % 58
        ellipse(x, y, 3 + 14 * q, 1 + 4 * q, None, f"{int(120 * (1 - q)):02x}d8ecff", 1.6)


def gusts(g):
    for k in range(11):
        x = (k * 71 + g * (170 + 14 * k)) % 460 - 50
        y = 150 + (k * 53) % 270 + 17 * sin(g * 3 + k)
        with pose(x, y, 1, g * 160 + k * 40):
            path([(-9, 0), (0, -7, 9, 0), (0, 7, -9, 0)], ["d9843c", "b9a03c", "c25540"][k % 3], INK, 1.5)
    for k in range(4):
        x = (k * 140 + g * 480) % 640 - 220
        y = 130 + k * 72
        path([(x, y), (x + 60, y - 9, x + 120, y)], None, "60ffffff", 2.4)


def desk():
    rect(66, 372, 228, 15, "c98f5b", INK, 3.4, 4)
    rect(66, 384, 228, 5, "94613a")
    for x in (80, 266):
        rect(x, 388, 14, 72, "94613a", INK, 3)


def laptop(x, y):
    poly([(x - 42, y - 48), (x + 42, y - 48), (x + 47, y), (x - 47, y)], "5b677e", INK, 3)
    ellipse(x, y - 25, 7, 7, "e8eef0")
    rect(x - 53, y - 3, 106, 7, "8893a6", INK, 2.6, 3)


def bench(x, y):
    for v in (-62, -47):
        rect(x - 88, y + v - 34, 176, 10, "b9703f", INK, 2.8, 4)
    rect(x - 92, y - 62, 184, 13, "d08a4e", INK, 3, 4)
    for d in (-1, 1):
        rect(x + d * 74 - 5, y - 52, 10, 54, "3f5070", INK, 2.8, 2)


def chair_back(x, y, s):
    rect(x - 43 * s, y - 138 * s, 86 * s, 76 * s, "3e5f86", INK, 3.4, 13)
    rect(x - 47 * s, y - 68 * s, 94 * s, 15 * s, "2f4a6b", INK, 3.4, 6)
    line(x, y - 54 * s, x, y - 14 * s, INK, 10)
    line(x - 32 * s, y - 6, x + 32 * s, y - 6, INK, 8)


def bed(who, g, t, mood, talk):
    rect(-20, 250, 22, 176, "7c4a2f", INK, 3.4, 5)
    rect(-8, 366, 400, 62, "f3ead5", INK, 3.4, 10)
    rect(2, 314, 128, 58, "fffaf0", INK, 3.4, 24)
    # Only the head shows. It is turned onto the pillow, the quilt covers the rest.
    with pose(259, 344, 1.0, -78):
        actor(who, 0, 0, 1.0, g, mood, 1, talk=talk, free_arm="both")
    rise = 5 * sin(t * 1.9)
    path(
        [(116, 352), (128, 288 - rise, 220, 292 - rise), (320, 286, 400, 316), (400, 430), (112, 430), (106, 388, 116, 352)],
        "3e78a8", INK, 3.6,
    )
    for k in range(4):
        path([(158 + 62 * k, 298 - rise), (150 + 62 * k, 360, 158 + 62 * k, 428)], None, "7fb2d4", 7)
    path([(116, 352), (150, 366, 134, 430)], None, "d9ecf5", 9)
    rect(-10, 424, 404, 15, "7c4a2f", INK, 3.4, 4)
    if mood in ("relief", "tired"):
        for k in range(3):
            q = (t * 0.45 + k / 3) % 1
            a.text("z", 128 + 52 * q + 7 * sin(6 * q), 262 - 92 * q, 15 + 13 * q, "ffffff", INK, 3.4)


# ---------------------------------------------------------------- shots
def worldshot(b, view, g, t, u, jaw):
    place, shot = b["place"], b["shot"]
    light = b.get("light", "day")
    act = b.get("act", "idle")
    mood = b.get("mood", "happy")
    pet = b.get("pet")
    speed = {"walk": 92, "run": 300}.get(shot, 0)
    # Loop over one screen of the set. Lamps and doors pass at walking pace.
    pan = -((t * speed) % 326) + 150 if speed else -14 * u
    shake = 1.6 * sin(g * 23) + 1.1 * sin(g * 37) if place == "train" else 0
    a.c.drawImageRect(
        view.image(light),
        sk.Rect.MakeXYWH(-360 + pan, shake, 1080, 640),
        sk.SamplingOptions(sk.FilterMode.kLinear),
    )
    live(place, g, light, pan)
    if BACK[light]:
        rect(-40, -40, 440, 720, BACK[light])
    glow_pools(place, light, pan)
    if light == "night" and place not in OUTDOOR:
        halo(180, 270, 300, "3cffd890")
    who = {k: a_key(b[k]) for k in ("actor", "left", "right") if k in b}
    pets = {"cat": cat, "dog": dog}

    def talk(key):
        return jaw if b.get("speaker") == b.get(key) and key in b else 0

    if shot == "wide":
        if pet:
            pets[pet](180, 456, 1.25, t)
    elif shot == "stand":
        person(who["actor"], 176 if not pet else 150, 458, 1.4, g, t, u, act, mood, 1, talk=talk("actor"))
        if pet:
            pets[pet](276, 462, 1.05, t)
    elif shot == "walk":
        person(who["actor"], 170, 458, 1.34, g * 0.55, t, u, act, mood, 1, run=0.42, talk=talk("actor"))
        if pet:
            pets[pet](290, 463, 0.98, t, True)
    elif shot == "run":
        for k in range(6):
            x = 420 - (t * 700 + k * 97) % 560
            line(x, 250 + k * 31, x + 58, 250 + k * 31, "90ffffff", 3)
        person(who["actor"], 176, 456, 1.34, g, t, u, act, mood, 1, run=0.95, talk=talk("actor"))
        if pet:
            pets[pet](300, 463, 0.95, t * 1.6, True)
    elif shot == "sit":
        work = act in ("type", "write") or (act == "read" and place == "school")
        if place in ("office", "school", "bedroom"):
            chair_back(180, 458, 1.32)
        elif place != "train":
            bench(180, 458)
        person(who["actor"], 180, 458, 1.32, g, t, u, act, mood, 1, sit=True, talk=talk("actor"))
        if work:
            desk()
            if act == "type":
                laptop(180, 372)
            else:
                poly([(142, 372), (206, 372), (216, 362), (150, 362)], MILK, INK, 2.4)
        if pet:
            pets[pet](312 if work else 296, 464, 0.95, t)
    elif shot == "close":
        size = OUTFITS[who["actor"]][4]
        person(who["actor"], 180, 290 + 181 * 1.98 * size, 1.98, g, t, u, act, mood, 1, talk=talk("actor"))
    elif shot == "pair":
        person(who["left"], 92, 458, 1.14, g, t, u, act, mood, 1, talk=talk("left"))
        person(who["right"], 270, 458, 1.14, g, t + 0.21, u, b.get("act2", "idle"), b.get("other", "happy"), -1, talk=talk("right"))
        if pet:
            pets[pet](182, 468, 0.72, t)
    elif shot == "sleep":
        bed(who["actor"], g, t, mood, talk("actor"))
        if pet:
            pets[pet](318, 300, 0.85, t * 0.4)
    if TINT[light]:
        rect(-40, -40, 440, 720, TINT[light])
    if act == "torch" and shot != "close":
        halo(245, 340, 150, "48ffd27a")
    if b.get("weather") == "rain":
        rainfall(g)
    elif b.get("weather") == "wind":
        gusts(g)


def a_key(name):
    from .story import PEOPLE

    return PEOPLE[name]
