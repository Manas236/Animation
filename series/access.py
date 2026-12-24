"""Mumbai housing, long-form documentary. Timings in seconds, 360x640 design units."""

import argparse
import subprocess
from functools import lru_cache
from pathlib import Path
from math import sin, cos, pi
import skia as sk
from . import art as a
from .art import line, rect, ellipse, poly, path, pose, fade
from .documentary import (
    graph,
    projection,
    block,
    blocks,
    words,
    face,
    shade,
    plate,
    WHITE,
    MONO,
    SERIF,
    SANS,
    SAGE,
    ASH,
)
from .mumbai import RATE, PENINSULA, FPS
from .market import ease
from .render import encode_frames, mux_and_check

AMBER = "ffcd4d"
DARK = "101b1c"
PAPER = "f4ead1"
AREA = 500
PRICE = RATE * AREA
HOMES = 97188
INCOME = 100000
RATIO = 69
EMI = INCOME * RATIO // 100
BALANCE = INCOME - EMI
NEAR, FAR = 20, 90
DAILY = 2 * (FAR - NEAR)
DURATION = 108
FRAMES = DURATION * FPS


@lru_cache(12)
def raster(name, side):
    return plate(name, side).makeRasterImage()


def photo(name, side, t, reverse=False):
    im = raster(name, side)
    z = 1.03 + 0.017 * min(t, 7)
    if reverse:
        z = 2.18 - z
    w = 360 * z
    h = w * im.height() / im.width()
    a.c.drawImageRect(
        im,
        sk.Rect.MakeXYWH(180 - w / 2 + 4 * sin(0.5 * t), 320 - h / 2, w, h),
        sk.SamplingOptions(sk.FilterMode.kLinear),
    )
    shade()


def tag(s, t, y=75):
    rect(26, y - 9, 4, 10, AMBER)
    words(s, 38, y, 10.6, WHITE, MONO, limit=276)
    line(26, y + 13, 26 + 292 * ease(t * 1.4), y + 13, "84ebe6d8", 0.6)


def title(s, y, t, size=34, color=WHITE, f=SANS):
    with pose(0, 0):
        a.c.clipRect(sk.Rect.MakeXYWH(0, y - size - 5, 360, size + size * 0.3 + 6))
        words(s, 24, y + (1 - ease(t * 3.3)) * (size * 1.5), size, color, f, limit=296)


def ref(s, y=457):
    rect(20, y - 14, 302, 21, "c2081011", r=2)
    words(s, 26, y, 10.4, WHITE, MONO, limit=290)


def opening(t):
    if t < 2.35:
        photo("rail", 0, t, True)
    elif t < 4.9:
        photo("construction", 1, t - 2.35)
    else:
        photo("city", 1, t - 4.9, True)
    if t < 4.9:
        tag("INDIA    /    HOUSING", t)
        title("Why is Mumbai", 137, t + 0.3, 36)
        title("so expensive?", 184, t + 0.04, 40, AMBER, SERIF)
    else:
        tag("THE PRICE OF LOCATION", t - 4.9)
        title("Same size.", 138, t - 4.9, 40)
        title("Different price.", 187, t - 5.54, 39, AMBER, SERIF)
        for i in range(2):
            x = 28 + 153 * i
            with pose(x, 260 + 10 * (1 - ease((t - 5 - i * 0.3) * 3))):
                rect(0, 0, 134, 132, "f4172529", WHITE, 1)
                rect(9, 9, 116, 91, None, PAPER, 1.7)
                for u, v, X, Y in [
                    (60, 9, 60, 45),
                    (60, 61, 60, 100),
                    (9, 57, 47, 57),
                    (91, 9, 91, 41),
                    (91, 41, 125, 41),
                ]:
                    line(u, v, X, Y, PAPER, 1.6)
                rect(14, 14, 28, 34, "588b80")
                rect(72, 67, 43, 16, "588b80")
                words(
                    "FLAT " + ("A" if i == 0 else "B"), 67, 121, 12, AMBER, MONO, True
                )


def question(t):
    photo("work", 0, t)
    rect(0, 0, 360, 640, "78061217")
    tag("WHAT SETS THE PRICE?", t)
    for i, (s, start) in enumerate(
        [("Builder?", 0), ("Zameen?", 1.02), ("Office ka pata?", 2.34)]
    ):
        title(
            s,
            179 + 68 * i,
            t - start,
            39,
            AMBER if i == 2 else WHITE,
            SERIF if i == 2 else SANS,
        )


def land(t):
    graph()
    tag("01    /    THE LAND PROBLEM", t)
    title("Mumbai", 129, t, 30)
    u = ease(t / 5.5)
    proj = projection(0.03 + 0.16 * u, 1.48 - 0.55 * u, 0.82 + 0.21 * u, 307)

    def p(x, y, z=0):
        return proj(x - 172, y - 275, z)

    for level in (-6, 0):
        poly(
            [p(x, y, level) for x, y in PENINSULA],
            "486861" if level else "789483",
            SAGE,
            0.7,
        )
    for x, y, h, k in blocks():
        h *= ease((t - 0.34 - 2 * k) * 0.75)
        if h > 0:
            block(
                p,
                x - 3,
                y - 3,
                6,
                6,
                h,
                AMBER if k < 0.15 else "dccdb0",
                "375956",
                "657465",
            )
    for j, (s, x, y, tx, ty) in enumerate(
        [
            ("WESTERN", 141, 225, 21, 192),
            ("EASTERN", 217, 230, 258, 252),
            ("SOUTH", 141, 395, 234, 421),
        ]
    ):
        if t < 0.28 + j * 0.43:
            continue
        x1, y1 = p(x, y, 19)
        line(x1, y1, tx + 28, ty + 4, WHITE, 0.75)
        ellipse(x1, y1, 3, 3, AMBER)
        words(s, tx, ty, 11, WHITE, MONO)
        if j < 2:
            words("SUBURBS", tx, ty + 13, 10, WHITE, MONO)
        else:
            words("MUMBAI", tx, ty + 13, 10, WHITE, MONO)
    words("Arabian", 22, 299, 18, SAGE, SERIF)
    words("Sea", 22, 321, 18, SAGE, SERIF)
    for i in range(4):
        x = 38 + 6 * sin(t * 1.7 + i)
        line(x, 340 + 7 * i, x + 32, 340 + 7 * i, SAGE, 0.7)
    words("SCHEMATIC MAP", 24, 462, 9, SAGE, MONO)


def rebuild(t):
    graph()
    tag("01    /    REDEVELOPMENT", t)
    title("Same plot.", 134, t, 34)
    title("More homes.", 171, t - 0.86, 34, AMBER, SERIF)
    p = projection(0.42 + 0.12 * t, 0.5, 2.9, 406)
    block(p, -31, -24, 62, 48, 3, "71847e", "2c4b4a", "243839", -3)
    height = 3 * (1 - ease(t * 1.5)) + 12 * ease((t - 0.63) / 2.67)
    for j in range(12):
        h = max(0, min(1, height - j)) * 6
        if h < 0.01:
            continue
        block(p, -20, -13, 40, 26, h, "e0d4be", "41585c", "657471", 6 * j)
        block(p, -21, -14, 42, 28, 0.6, PAPER, "ae9984", "97866f", 6 * j + h)
        if h > 3:
            for i in range(7):
                x = i * 5.6 - 18
                poly(
                    [
                        p(x, 13, 6 * j + 1),
                        p(x + 3, 13, 6 * j + 1),
                        p(x + 3, 13, 6 * j + h - 1),
                        p(x, 13, 6 * j + h - 1),
                    ],
                    AMBER if (i + j) % 4 == 0 else DARK,
                )
    words("CONCEPTUAL MODEL", 25, 467, 10, SAGE, MONO)


def paper(t, sales=False):
    photo("city" if sales else "construction", 1 if sales else 0, t, True)
    tag("MUMBAI   /   RESIDENTIAL MARKET", t)
    with pose(174, 282 + 300 * (1 - ease(t * 2.5)), 0.95 + 0.012 * t, -3 + t * 0.72):
        rect(-149, -119, 307, 246, "81081417")
        rect(-155, -126, 310, 246, PAPER)
        words("MARKET BRIEF", -139, -101, 12, DARK, MONO)
        words("2025" if sales else "SEP 2026", 77, -101, 11, DARK, MONO)
        line(-140, -90, 140, -90, DARK, 1.4)
        line(-140, -87, 140, -87, DARK, 0.5)
        n = round((HOMES if sales else 1000) * ease((t - 0.2) / 1.25))
        rect(-140, -62, 263 * ease((t - 0.6) * 1.8), 48, AMBER)
        words(f"{n:,}" + ("" if sales else "+"), -141, -13, 58, DARK)
        words("homes sold" if sales else "redevelopment", -139, 28, 32, DARK, SERIF)
        words("in Mumbai" if sales else "projects launched", -139, 59, 29, DARK, SERIF)
        line(-140, 75, 140, 75, DARK, 0.65)
        words(
            "Annual sales   /   2025" if sales else "Mumbai   /   Since 2020",
            -139,
            98,
            13,
            DARK,
            MONO,
        )
    ref(
        "Knight Frank India  •  H1 2026, p. 66"
        if sales
        else "JLL & NAREDCO  •  Economic Times, Sep 2026"
    )


def pressure(t):
    graph()
    tag("01    /    DEMAND AND SUPPLY", t)
    title("Naye ghar banne", 132, t, 31)
    title("mein waqt lagta hai.", 168, t - 0.4, 29, AMBER, SERIF)
    for k, (s, ct) in enumerate([("BUYERS", 24), ("AVAILABLE HOMES", 10)]):
        y = 230 + 110 * k
        words(s, 28, y, 13, WHITE, MONO)
        for i in range(ct):
            x = 29 + (i % 12) * 24
            v = ease((t - i * (0.052 if k == 0 else 0.27)) * 3)
            if v:
                rect(
                    x,
                    y + 16 + (i // 12) * 22,
                    17,
                    17 * v,
                    AMBER if k == 0 else SAGE,
                    r=10 if k == 0 else 1,
                )
    title("Competition pushes prices up.", 432, t - 1.8, 19, AMBER)
    words("Illustration only", 27, 458, 12, SAGE)


def price(t):
    photo("city", 0, t, True)
    tag("02    /    THE PRICE PER SQUARE FOOT", t)
    title("Mumbai", 144, t, 43)
    title("Jan–Jun 2026", 185, t - 0.55, 32, AMBER, SERIF)
    if t > 1.05:
        with pose(178, 320 + 260 * (1 - ease((t - 1.05) * 2.2))):
            rect(-153, -91, 303, 178, "f4111d20")
            words("RESIDENTIAL MARKET AVERAGE", -138, -61, 12, WHITE, MONO)
            line(-138, -48, 134, -48, SAGE, 0.7)
            n = int(RATE * ease((t - 2) / 3.7))
            words(f"₹{n:,}", -139, 22, 58, AMBER, limit=265)
            words("per square foot", -137, 57, 20, WHITE)
    ref("Knight Frank India  •  H1 2026, p. 66")


def flat(t):
    graph()
    tag("02    /    ILLUSTRATIVE PRICE", t)
    title("500 sq ft", 137, t, 40)
    title("× ₹14,948 per sq ft", 171, t - 0.48, 22, SAGE)
    p = projection(0.24 + t * 0.125, 0.93 - 0.25 * ease(t / 3), 8.1, 312)
    block(p, -12.5, -10, 25, 20, 1, "baa98e", "827059", "615c54", -1)
    for i in range(-11, 12, 2):
        line(*p(i, -10), *p(i, 10), "60997d60", 0.45)
    for x, y, w, d, h in [
        (-12.5, -10, 25, 0.45, 4),
        (-12.5, -10, 0.45, 20, 4),
        (-11, -8, 6, 7, 1.5),
        (-11, 4, 6, 4, 1.5),
        (-12, 2, 10, 0.45, 3),
        (-2, -10, 0.45, 7, 4),
        (-2, 0, 0.45, 10, 4),
        (3, -9, 8, 2, 2),
        (5, -4, 4, 2, 1.4),
        (8, 1, 3, 7, 1.8),
        (3, 3, 3, 3, 1),
        (12, -10, 0.45, 20, 2),
        (-12, 10, 15, 0.45, 1.3),
        (6, 10, 6, 0.45, 1.3),
    ]:
        wall = min(w, d) < 1
        block(
            p,
            x,
            y,
            w,
            d,
            h * ease(t * 1.25),
            WHITE if wall else "29816d",
            "495859",
            "7f8a7b",
        )
    if t > 2.12:
        title(f"₹{PRICE/1e5:.2f} lakh", 449, t - 2.12, 39, AMBER)
    words("25 × 20 FT   /   EXAMPLE ONLY", 26, 471, 11, SAGE, MONO)


def extras(t):
    photo("construction", 1, t, True)
    tag("02    /    ADDITIONAL COSTS", t)
    for i, s in enumerate(["Stamp duty", "Registration", "Interiors"]):
        if t > i * 0.8:
            y = 155 + i * 52
            rect(22, y - 36, 265, 46, "d30d1617")
            words("+", 33, y, 27, AMBER)
            words(s, 67, y, 27)
    ref("Actual prices vary by neighbourhood.")


def workplace(t):
    photo("work", 0, t)
    tag("03    /    THE JOBS TRAP", t)
    title("BKC", 148, t, 58, AMBER)
    title("Bandra Kurla Complex", 182, t - 0.4, 23)
    ref("Jobs cluster here. Buyers compete nearby.")


def commute(t):
    graph()
    tag("03    /    EXAMPLE COMMUTES", t)
    title("Same office.", 135, t, 35)
    title("Same size flat.", 175, t - 0.65, 33, AMBER, SERIF)
    for j, (s, minutes, delay) in enumerate([("A", NEAR, 0), ("B", FAR, 2.46)]):
        if t < delay:
            continue
        y = 244 + j * 86
        words("FLAT " + s, 27, y, 13, WHITE, MONO)
        words(f"{minutes} min", 218, y, 20, AMBER if j else WHITE)
        line(32, y + 26, 313, y + 26, "568fb4b0", 2)
        x = 32 + 278 * ease((t - delay) / 1.3) * minutes / FAR
        line(32, y + 26, x, y + 26, AMBER if j else SAGE, 8)
        ellipse(x, y + 26, 6, 6, WHITE)
    if t < 6.1:
        words("ONE WAY TO BKC", 28, 425, 12, SAGE, MONO)
    else:
        words("ROUND TRIP   /   TIME SAVED", 28, 405, 12, SAGE, MONO)
        title(f"{DAILY//60} hr {DAILY%60} min a day", 456, t - 6.1, 34, AMBER)


def route(t):
    photo("home", 1, t)
    tag("03    /    CONNECTIVITY", t)
    title("Time has a price.", 142, t, 34, AMBER, SERIF)
    ref("A shorter trip can lift housing demand.")


def budget(t):
    photo("finance", 0, t, True)
    tag("04    /    AFFORDABILITY", t)
    title("Ghar ka budget", 138, t, 34)
    if t > 1.36:
        title("Mumbai Metropolitan Region", 172, t - 1.36, 17, AMBER)
        ref("Knight Frank Affordability Index  •  Jul 2026")


def affordability(t):
    graph()
    tag("04    /    MMR AFFORDABILITY INDEX", t)
    title("EMI as a share", 134, t, 32)
    title("of household income", 171, t - 0.44, 27, AMBER, SERIF)
    r = 96
    ellipse(175, 306, r, r, None, "375359", 17)
    ratio = ease(t / 2.33) * RATIO
    arc = sk.Path()
    arc.addArc(sk.Rect.MakeXYWH(175 - r, 306 - r, r * 2, r * 2), -90, ratio * 3.6)
    a.c.drawPath(arc, a.paint(AMBER, 17))
    words(f"{round(ratio)}%", 175, 321, 47, WHITE, center=True)
    words("INDEX ESTIMATE", 175, 345, 11, SAGE, MONO, True)
    ref("Knight Frank via Times of India  •  3 Jul 2026")


def breakdown(t):
    graph()
    tag("04    /    MONTHLY EXAMPLE", t)
    title("₹1,00,000", 147, t, 49, AMBER)
    words("Household income", 28, 178, 17)
    v = ease((t - 0.77) / 2.26)
    rect(28, 216, 288, 28, SAGE)
    rect(28, 216, 288 * v * RATIO / 100, 28, AMBER)
    for j, (amount, key, delay) in enumerate(
        [(EMI, "HOME LOAN EMI", 1.3), (BALANCE, "LEFT FOR EVERYTHING ELSE", 4.63)]
    ):
        if t < delay:
            continue
        y = 290 + j * 95
        words(key, 28, y, 12, WHITE, MONO)
        title(f"₹{amount:,}", y + 52, t - delay, 43, AMBER if j == 0 else SAGE)
    words("Illustration using the index ratio", 28, 467, 13, SAGE)


def expenses(t):
    photo("finance", 1, t)
    tag("04    /    THE REST OF THE MONTH", t)
    title(f"₹{BALANCE:,}", 148, t + 0.24, 53, AMBER)
    for i, s in enumerate(["Ration", "Bijli", "School fees"]):
        if t > 0.58 * i:
            y = 226 + i * 47
            rect(24, y - 32, 188, 42, "db0c1212")
            words(s, 34, y, 24, WHITE, SERIF)


def closing(t):
    if t < 4.56:
        photo("work", 1, t, True)
        tag("THE COST OF ACCESS", t)
        title("Waqt bachaya.", 146, t + 0.12, 39, AMBER, SERIF)
    elif t < 9.18:
        photo("rail", 1, t - 4.56)
        tag("THE COST OF ACCESS", t - 4.56)
        title("Waqt chukaya.", 146, t - 4.62, 39, AMBER, SERIF)
    elif t < 12.1:
        photo("city", 0, t - 9.18, True)
        title("Access to the city.", 149, t - 9.18, 33, AMBER, SERIF)
    else:
        photo("rail", 0, t - 12.1)
        rect(0, 0, 360, 640, "560a1415")
        title("Location isn’t", 173, t - 12.1, 38)
        title("just luxury.", 219, t - 12.58, 38)
        title("It’s power.", 296, t - 14.12, 52, AMBER, SERIF)


SHOTS = [
    (0, opening),
    (9.27, question),
    (14, land),
    (19.48, rebuild),
    (22.68, paper),
    (28.32, pressure),
    (33, price),
    (42.76, flat),
    (47.76, extras),
    (51.24, lambda t: paper(t, True)),
    (56.32, workplace),
    (59.39, commute),
    (68.61, route),
    (71, budget),
    (76.75, affordability),
    (81.56, breakdown),
    (88.16, expenses),
    (92, closing),
]
CAPS = [
    (0, "Mumbai mein ek bedroom ka|ghar lene mein"),
    (2.23, "zindagi bhar ki savings|lag sakti hain."),
    (5, "Par ek hi size ke do flats ki"),
    (7.01, "keemat mein itna farq kyun?"),
    (9.36, "Builder?"),
    (10.41, "Zameen ki kami?"),
    (11.83, "Ya aapke office ka pata?"),
    (14, "Naksha dekhiye."),
    (15.15, "Mumbai samandar ke|kinaare basi hai."),
    (17.38, "Shehar har taraf|phail nahi sakta."),
    (19.48, "Toh purani building ki jagah|ooncha tower banta hai."),
    (22.72, "2020 se Mumbai mein|1,000 se zyada"),
    (25.85, "redevelopment projects|launch hue."),
    (28.36, "Phir bhi jahaan demand hai,"),
    (30.17, "wahaan naye ghar banane|mein waqt lagta hai."),
    (33, "Ab hisaab lagate hain."),
    (34.56, ""),
    (36.81, "Mumbai ka ausat rate tha"),
    (38.7, "₹14,948"),
    (41.1, "per square foot."),
    (43.04, "Iss hisaab se,|500 square feet ka flat?"),
    (45.74, "Kareeb ₹75 lakh!"),
    (47.85, "Stamp duty, registration|aur interiors alag."),
    (51.61, "Phir bhi 2025 mein, Mumbai mein"),
    (53.68, "97,000 se zyada ghar bikey."),
    (56.42, "Ab maan lo,|aapka office BKC mein hai."),
    (59.46, "Ek flat se office|20 minute door hai."),
    (62.03, "Doosre se dedh ghanta."),
    (64.36, "Dono ka size same hai."),
    (65.96, "(90 − 20) × 2 = 140 minutes"),
    (69.26, "Uss waqt ki bhi toh keemat hai."),
    (71, "Ab ghar ka budget dekhiye."),
    (72.64, "Knight Frank ke|Affordability Index mein"),
    (75, "Mumbai Metropolitan Region"),
    (76.94, "Home loan ki EMI"),
    (79.16, "69% thi."),
    (81.58, "Yaani isi anupaat mein,"),
    (83.09, "₹1 lakh ki income par"),
    (84.35, "₹69,000 EMI."),
    (86.55, "Bache ₹31,000."),
    (88.17, "Ration, bijli, school fees…"),
    (90.75, "sab isi mein."),
    (92, "Jiske paas paise hain,"),
    (93.64, "woh office ke paas rehkar|waqt bacha sakta hai."),
    (96.43, "Aur jo door rehta hai?"),
    (98, "Woh wahi keemat roz|local mein chukata hai."),
    (101.22, "You’re paying for access|to the city."),
    (104, "Because in Mumbai,|location isn’t just luxury."),
    (107.04, "It’s power."),
]


def frame(surface, t):
    a.c = surface.getCanvas()
    a.c.clear(a.color(ASH))
    start, draw = next(x for x in reversed(SHOTS) if x[0] <= t)
    with pose(0, 0, surface.width() / 360):
        draw(t - start)
        fade(0, 402, 360, 238, "00050809", "fd050809")
        cue, s = next(x for x in reversed(CAPS) if x[0] <= t)
        if s:
            rows = s.split("|")
            for j, row in enumerate(rows):
                y = 524 + 23 * (j - (len(rows) - 1) / 2) + 4 * (1 - ease((t - cue) * 7))
                w = min(294, face(SANS, 18).measureText(row))
                rect(174 - w / 2 - 6, y - 18, w + 12, 23, "df090d0f", r=1)
                words(
                    row,
                    174,
                    y,
                    18,
                    AMBER if any(k.isdigit() for k in row) else WHITE,
                    center=True,
                    limit=294,
                )
        if draw not in (
            land,
            rebuild,
            flat,
            commute,
            affordability,
            breakdown,
            pressure,
        ):
            words("AI PHOTO ILLUSTRATION", 175, 579, 8, "ece0cb", MONO, True)
        if t > 107.72:
            rect(0, 0, 360, 640, f"{int(255*ease((t-107.72)/.26)):02x}000000")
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
    parser.add_argument("--out", default=Path("outputs/access"), type=Path)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    render(args.audio, args.out, 360 if args.preview else 1080)
