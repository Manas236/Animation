"""Mumbai mini-documentary. All photographic plates are generated illustrations."""

import argparse
from functools import lru_cache
from math import cos, sin
from pathlib import Path
import random
import subprocess

import skia as sk
from . import art as a
from .art import ellipse, fade, line, path, poly, pose, rect
from .mumbai import SALARY, AREA, RATE, YEARS, FPS, FRAMES
from .market import ease
from .render import encode_frames, mux_and_check

ASH = "101413"
WHITE = "fff9ed"
AMBER = "ffbf5c"
SAGE = "b7cec7"
MONO = "DM Mono"
SERIF = "Bodoni Moda"
SANS = "Inter"
TIMES = [
    (0, "Mumbai mein pachaas hazaar ki"),
    (1.93, "poori salary se kitna ghar milega?"),
    (3.68, ""),
    (4.03, "Teen point teen square feet."),
    (6.05, "Matlab…"),
    (6.87, "bas itna sa doormat!"),
    (8.67, "Aur hazaar square feet ke liye?"),
    (10.81, "Poori salary bachao,"),
    (12.42, "tab bhi…"),
    (13.22, "pachchees saal!"),
    (14.8, "Itna mehenga kyun?"),
    (16.58, "Samandar ne zameen seemit kar di."),
    (18.70, "Aur office ke paas ghar sabko chahiye."),
    (21.15, "Metro se safar ghata?"),
    (23.0, "Toh wahaan bhi daam badh sakte hain."),
    (24.98, "Mumbai mein aap sirf ghar nahi…"),
    (27, "apna waqt bhi khareedte ho."),
]


@lru_cache(None)
def face(name, size):
    style = {MONO: sk.FontStyle.Normal(), SERIF: sk.FontStyle.Italic()}.get(
        name, sk.FontStyle.Bold()
    )
    f = sk.Font(sk.Typeface.MakeFromName(name, style), size)
    f.setLinearMetrics(True)
    f.setSubpixel(True)
    f.setHinting(sk.FontHinting.kNone)
    return f


def words(s, x, y, size, color=WHITE, family=SANS, center=False, limit=302):
    f = face(family, size)
    w = f.measureText(s)
    with pose(x, y, min(1, limit / max(w, 1)), sy=1):
        a.c.drawString(s, -w / 2 if center else 0, 0, f, a.paint(color))


def label(s, t, y=80):
    line(27, y - 4, 27 + 20 * ease(t * 6), y - 4, AMBER, 2)
    words(s, 57, y, 10, WHITE, MONO, limit=255)


def number(s, t, size=56, y=148):
    with pose(0, 12 * (1 - ease(t * 3))):
        a.c.clipRect(sk.Rect.MakeXYWH(0, 0, 360, y + 14))
        words(s, 24, y + size * 1.4 * (1 - ease(4 * t)), size, WHITE, limit=302)


@lru_cache(6)
def plate(name, side):
    f = Path(__file__).with_name("plates") / (name + ".jpg")
    src = sk.Image.open(str(f))
    w = src.width() // 2
    return src.makeSubset(sk.IRect.MakeXYWH(w * side + 4, 0, w - 8, src.height()))


def photo(name, side, scale=1.02, dx=0, dy=0):
    im = plate(name, side)
    w = 360 * scale
    h = w * im.height() / im.width()
    dst = sk.Rect.MakeXYWH(180 - w / 2 + dx, 320 - h / 2 + dy, w, h)
    a.c.drawImageRect(im, dst, sk.SamplingOptions(sk.FilterMode.kLinear))


def shade():
    fade(0, 0, 360, 170, "ef090e0f", "99090e0f")
    fade(0, 170, 360, 98, "99090e0f", "00090e0f")


def skyline(t):
    photo("city", 0, 1.12 - 0.027 * t)
    shade()
    label("MUMBAI    /    MONTHLY SALARY", t)
    n = SALARY
    number(f"₹{n:,}", t + 0.24, 65, 157)
    # On-screen ruler traces the cost per unit as the question lands.
    if t > 1.66:
        length = 285 * ease((t - 1.66) * 1.8)
        line(28, 184, 28 + length, 184, WHITE, 0.65)
        for i in range(31):
            if 9.5 * i <= length:
                x = 28 + i * 9.5
                line(
                    x,
                    184,
                    x,
                    184 - (9 if i % 5 == 0 else 4),
                    AMBER if i % 5 == 0 else WHITE,
                    0.75,
                )
    if t > 2.12:
        words("Kitna ghar?", 26, 225 + 7 * (1 - ease((t - 2.12) * 4)), 33, WHITE, SERIF)
    # Breathing reflection and glints on the water under the bridge.
    for i in range(28):
        x = 227 + 38 * sin(i * 32.4) + 5 * sin(t * 3 + i)
        y = 453 + ((i * 17) % 92)
        line(x, y, x + 4 + 3 * sin(t * 4 + i), y, "35ffb766", 0.6)


def measurement(t):
    z = 1.185 - 0.159 * ease((t - 1.83) / 1.44)
    photo("home", 0, z)
    shade()
    label("MUMBAI AVERAGE    /    H1 2026", t)
    words(f"₹{RATE:,} per sq ft", 26, 113, 21)
    words("Knight Frank India", 27, 133, 11, SAGE, MONO)
    with pose(180, 320, z):
        corners = [(-139, -87), (142, -87), (146, 88), (-145, 88), (-139, -87)]
        for i, (p, q) in enumerate(zip(corners, corners[1:])):
            u = ease((t - 0.05 - i * 0.19) * 3)
            if u > 0:
                line(*p, p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, AMBER, 1.5)
                ellipse(*p, 2.8, 2.8, AMBER)
        if t > 0.6:
            rect(-81, -27, 162, 54, "d9111716", r=1)
            words(f"{SALARY/RATE:.1f} sq ft", 0, 12, 32, WHITE, center=True)
    if t > 2.75:
        k = ease((t - 2.75) * 3)
        line(180, 410, 180, 410 + 33 * k, WHITE, 1)
        if k > 0.95:
            rect(124, 444, 112, 26, "dc101413")
            words("≈ ONE DOORMAT", 180, 463, 12, WHITE, MONO, True)


def graph():
    a.c.clear(a.color("0d1a1e"))
    for i in range(33):
        line(0, i * 20, 360, i * 20, "166ea9a3", 0.55)
        line(i * 20, 0, i * 20, 640, "166ea9a3", 0.55)


def projection(turn, tilt, scale, offset):
    co, si = cos(turn), sin(turn)

    def p(x, y, z=0):
        return 180 + scale * (x * co - y * si), offset + scale * (
            (x * si + y * co) * sin(tilt) - z * cos(tilt)
        )

    return p


def block(p, x, y, w, d, h, top, side, front, base=0):
    # All camera angles stay in the first quadrant. Only two walls face the lens.
    pts = [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]
    roof = [p(u, v, h + base) for u, v in pts]
    for i, c in [(1, side), (2, front)]:
        poly([p(*pts[i], base), p(*pts[i + 1], base), roof[i + 1], roof[i]], c)
    poly(roof, top)


def apartment(t):
    graph()
    p = projection(0.32 + t * 0.22, 0.88 - 0.21 * ease(t), 5.94, 332)
    block(p, -20, -12.5, 40, 25, 1.4, "c8b899", "534947", "807165", -1.4)
    for i in range(1, 20):
        line(*p(i * 2 - 20, -12.5), *p(i * 2 - 20, 12.5), "56968365", 0.4)
    furniture = [
        (-19, -10, 8, 7, 1.9),
        (-19, 3, 8, 7, 1.9),
        (-9, 6, 2, 5, 2.5),
        (4, -11, 14, 2, 2.5),
        (17, -9, 2, 6, 2.5),
        (8, -6, 5, 3, 2.1),
        (6, 4, 3, 4, 1.3),
        (12, 1, 3, 10, 2.5),
        (0, 1, 1, 9, 1.8),
    ]
    walls = [
        (-20, -12.5, 40, 0.5),
        (-20, -12.5, 0.5, 25),
        (-20, -0.2, 14, 0.5),
        (-7, -12, 0.5, 9),
        (-7, 0, 0.5, 7),
        (-7, 10, 0.5, 2),
        (-6, -7, 6, 0.5),
        (0, -12, 0.5, 4),
        (3, -2, 5, 0.5),
        (12, -2, 8, 0.5),
        (19.5, -12, 0.5, 24),
        (-20, 12, 25, 0.5),
        (9, 12, 11, 0.5),
    ]
    items = [(x, y, w, d, 6 if y < 10 else 2, True) for x, y, w, d in walls] + [
        (*f, False) for f in furniture
    ]
    for x, y, w, d, h, wall in sorted(items, key=lambda v: v[0] + v[1]):
        h *= ease((t - 0.003 * (x + y + 30)) / 0.6)
        cols = (
            ("fff4db", "a29d91", "827d75") if wall else ("50968b", "23545a", "38666a")
        )
        block(p, x, y, w, d, h, *cols)
        if x == -19:
            block(p, x + 0.35, y + 0.4, 1.45, 6.1, 0.4, WHITE, "a1aca2", "637d72", h)
    poly([p(5, 12), p(7.2, 12), p(7.2, 13.5), p(5, 13.5)], AMBER)
    label("ILLUSTRATIVE FLAT", t)
    number("1,000 sq ft", t, 50, 142)
    if t > 0.5:
        words(
            f"≈ ₹{RATE*AREA/1e7:.2f} crore",
            27,
            189 + 10 * (1 - ease((t - 0.5) * 3)),
            33,
            AMBER,
            SANS,
        )
    words("40 ft × 25 ft    /    AT THE AVERAGE RATE", 180, 473, 10, SAGE, MONO, True)


def savings(t):
    photo("city", 1, 1.12 + 0.035 * t, 0, -38 + 21 * t)
    rect(0, 0, 360, 640, "87080e11")
    shade()
    label("IF YOU SAVE EVERY RUPEE", t)
    number(f"≈ {round(YEARS*ease(t/2.56))} saal", t, 61, 155)
    words("Fixed salary and flat price", 28, 185, 13)
    # One mark per monthly salary, grouped into years.
    n = round(AREA * RATE / SALARY * ease(t / 2.56))
    for i in range(300):
        col, row = divmod(i, 12)
        row = 11 - row
        x, y = 29 + col * 12, 244 + row * 13
        h = 8 if i >= n else 10
        rect(x, y, 8, h, AMBER if i < n else "62fdf7e1")
    words(f"{n} × ₹50,000", 28, 440, 23, WHITE)
    words("ONE MARK PER MONTH", 29, 461, 10, SAGE, MONO)


@lru_cache(1)
def blocks():
    from .mumbai import PENINSULA

    rng = random.Random(19)
    coast = sk.Path()
    coast.addPoly(PENINSULA, True)
    return [
        (x, y, rng.uniform(5, 27), rng.random())
        for y in range(102, 446, 9)
        for x in range(109, 260, 9)
        if coast.contains(x, y)
    ]


def geography(t):
    from .mumbai import PENINSULA

    graph()
    u = ease((t - 0.48) / 2.7)
    p = projection(0.08 + 0.2 * u, 1.35 - 0.5 * u, 0.88 + 0.14 * u, 308)

    def locate(x, y, z=0):
        return p(x - 172, y - 275, z)

    for level in [-8, -4, 0]:
        poly(
            [locate(x, y, level) for x, y in PENINSULA],
            "304b4b" if level else "62847e",
            SAGE,
            0.5,
        )
    for x, y, h, r in blocks():
        growth = ease((t - 0.65 - r * 1.32) * 1.55)
        if growth > 0:
            block(
                locate,
                x - 3,
                y - 3,
                6,
                6,
                h * growth,
                AMBER if r < 0.12 else "c7c3a8",
                "596861",
                "878f7f",
            )
    label("MUMBAI    /    SCHEMATIC MAP", t, 70)
    words(
        "Itna mehenga kyun?" if t < 1.72 else "Zameen ki kami",
        26,
        114,
        31,
        WHITE,
        SERIF,
    )
    for i in range(4):
        x = 43 + 8 * sin(t * 1.7 + i)
        y = 280 + i * 13
        line(x, y, x + 40, y, "78b7cec7", 0.85)
        path([(x + 35, y - 3), (x + 40, y), (x + 35, y + 3)], None, SAGE, 0.8)
    words("ARABIAN", 25, 245, 11, SAGE, MONO)
    words("SEA", 25, 260, 11, SAGE, MONO)
    for x, y, s in [(176, 290, "BKC"), (137, 419, "Colaba")]:
        x1, y1 = locate(x, y, 20)
        line(x1, y1, 256, y1 + 15, WHITE, 0.7)
        ellipse(x1, y1, 4, 4, AMBER)
        words(s, 263, y1 + 19, 12, WHITE)


def office(t):
    photo("work", 0, 1.05 + t * 0.044)
    shade()
    label("BANDRA KURLA COMPLEX", t)
    words("Office ke paas", 26, 129, 34, WHITE, SERIF)
    if t > 0.6:
        words(
            "ghar chahiye.", 26, 168 + 9 * (1 - ease((t - 0.6) * 4)), 34, AMBER, SERIF
        )


def metro(t):
    photo("home", 1, 1.15 - t * 0.027, 8 - 3 * t, 0)
    shade()
    label("MUMBAI METRO    /    LINE 1", t)
    if t < 1.86:
        words("71 min", 26, 139, 37)
        words("21 min", 191, 139, 37, AMBER)
        line(161, 125, 180, 125, WHITE, 1.5)
        path([(175, 120), (180, 125), (175, 130)], None, WHITE, 1.5)
        words("Versova to Ghatkopar   /   MMRDA", 27, 165, 12)
        line(29, 187, 316, 187, "9affffff", 1)
        pos = 29 + 287 * ease(t / 1.78)
        line(29, 187, pos, 187, AMBER, 2)
        for j in range(12):
            x = 29 + 287 * j / 11
            ellipse(x, 187, 2.2, 2.2, AMBER if x < pos else WHITE)
        ellipse(pos, 187, 5, 5, WHITE)
    else:
        number("+6–8%", t - 1.86, 53, 144)
        words("Assessed values within 1 km vs 1–3 km", 27, 168, 13)
        words("After opening   /   Suri & Cropper, 2026", 27, 187, 10.5, SAGE, MONO)


def family(t):
    photo("work", 1, 1.138 - 0.032 * t)
    shade()
    if t < 1.94:
        words("Sirf ghar nahi…", 25, 124, 33, WHITE, SERIF)
    else:
        words(
            "Apna waqt bhi.",
            25,
            124 + 12 * (1 - ease((t - 1.94) * 2.3)),
            38,
            AMBER,
            SERIF,
        )
        line(29, 145, 29 + 250 * ease((t - 1.94) * 0.84), 145, AMBER, 0.7)


SHOTS = [
    (0, skyline),
    (3.68, measurement),
    (8.62, apartment),
    (10.73, savings),
    (14.86, geography),
    (18.67, office),
    (21.1, metro),
    (24.98, family),
]


def frame(surface, t):
    a.c = surface.getCanvas()
    a.c.clear(a.color(ASH))
    start, draw = next(q for q in reversed(SHOTS) if t >= q[0])
    with pose(0, 0, surface.width() / 360):
        draw(t - start)
        fade(0, 408, 360, 232, "00050809", "ff050809")
        stamp, s = next(v for v in reversed(TIMES) if t >= v[0])
        if s:
            rows = [s]
            if len(s) > 25:
                cuts = [j for j, c in enumerate(s) if c == " "]
                mid = min(cuts, key=lambda j: abs(j - len(s) / 2))
                rows = [s[:mid], s[mid + 1 :]]
            for j, row in enumerate(rows):
                y = (
                    522
                    + 22 * (j - (len(rows) - 1) * 0.5)
                    + 4 * (1 - ease((t - stamp) * 7))
                )
                f = face(SANS, 17)
                w = min(f.measureText(row), 290)
                rect(174 - w / 2 - 6, y - 17, w + 12, 22, "c6090d0f", r=1)
                words(row, 174, y, 17, WHITE, center=True, limit=290)
        if draw not in [apartment, geography]:
            words("AI PHOTO ILLUSTRATION", 180, 578, 8, "d5cdc0", MONO, True)
        if t > 28.51:
            rect(0, 0, 360, 640, f"{int(255*ease((t-28.51)/.29)):02x}000000")
    return surface.makeImageSnapshot()


def render(audio, out, width):
    out.mkdir(exist_ok=True, parents=True)
    mix = out / "mix.wav"
    if audio.resolve() != mix.resolve():
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                audio,
                "-map",
                "0:a:0",
                "-ar",
                "48000",
                mix,
            ],
            check=True,
        )
    surface = sk.Surface(width, width * 16 // 9)
    encode_frames(out, width, (frame(surface, i / FPS) for i in range(FRAMES)))
    mux_and_check(out, FRAMES, width)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio", required=True, type=Path)
    parser.add_argument("--out", default=Path("outputs/documentary"), type=Path)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    render(args.audio, args.out, 360 if args.preview else 1080)
