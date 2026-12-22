"""Direct a short 2D story using the line recordings and original market assets."""

import argparse
import json
import subprocess
from math import exp, pi
from pathlib import Path

import skia as sk

from . import art as a
from .art import (
    GOLD,
    INK,
    MILK,
    TAU,
    actor,
    cart,
    chair,
    coin,
    cos,
    crate,
    ellipse,
    line,
    path,
    pose,
    rect,
    sin,
    spark,
    sunburst,
    text,
)

# Phrases are offset within each recorded sentence. Different reads need review.
CAPTIONS = {
    "run": "This guy|moved|thirty crates.",
    "idle": "His friend|moved zero.",
    "question": "So how did|his friend|end up|earning more?",
    "deal": "At the market,|each crate|you delivered|earned you|one gold coin.",
    "sprint": "Ravi grabbed|a box|and ran.",
    "chair": "Nico?|He started|tearing apart|a perfectly|good chair.",
    "lead": "By noon,|Ravi was|thirty coins|ahead.",
    "hear": "Then he|heard this.",
    "pass": "Nico rolled|past with|ten crates|in a|single trip.",
    "tie": "By sunset,|they were tied.",
    "pay": "The next|morning,|Ravi handed|Nico|two coins.",
    "why": "What for?",
    "rent": "To rent|the cart.",
    "rest": "And just|like that,|Nico was|getting paid|to sit down.",
}


def ease(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


def punch(t):
    return 1 - exp(-7 * max(0, t)) * cos(11 * max(0, t))


def label(x, y, word, p, s=1):
    if p <= 0:
        return
    with pose(x, y, punch(p * 2) * s):
        w = a.font(31).measureText(word)
        rect(-w / 2 - 34, -23, w + 55, 47, "d32b1d26", INK, 2.5, 23)
        coin(-w / 2 - 11, -1, 14)
        text(word, 9, 10, 31, GOLD, INK, 2.3)


def streaks(t, side=1):
    for i in range(12):
        y = 151 + ((i * 137) % 309)
        x = (
            360 - ((t * 600 + i * 97) % 510)
            if side == 1
            else (t * 600 + i * 97) % 510 - 150
        )
        line(x, y, x + 35 + 6 * (i % 6), y, "b5fff5cd", 1.3 + i % 3)


def dust(x, y, t, side=-1):
    for i in range(7):
        m = (t * 1.7 + i / 7) % 1
        ellipse(
            x + side * m * 112,
            y - 33 * m - 8 * sin(25 * i),
            12 * m + 4,
            10 * m + 3,
            f"{int(185 * (1 - m)):02x}fff2cc",
        )


def backdrop(w, sunset):
    s = sk.Surface(w * 3, w * 16 // 9)
    a.c = s.getCanvas()
    a.c.scale(w / 360, w / 360)
    a.c.translate(360, 0)
    a.street(sunset)
    return s.makeImageSnapshot()


def shot(tag, t, u, g, bg):
    # t is local seconds, u is normalized shot progress, g is the master clock.
    dx = 0
    if tag in ("run", "sprint"):
        dx = 330 - t * 360
    if tag == "pass":
        dx = 233 - 472 * u
    if tag == "rent":
        dx = 160 - 285 * u
    if tag == "deal":
        dx = -54 * u
    if tag == "chair":
        dx = 30 - 50 * u
    if tag == "pay":
        dx = -26 * u
    a.c.drawImageRect(
        bg,
        sk.Rect.MakeXYWH(-360 + dx, 0, 1080, 640),
        sk.SamplingOptions(sk.FilterMode.kLinear),
    )
    for i in range(3):
        x = (g * 39 + i * 162) % 440 - 30
        y = 44 + 15 * i + 7 * sin(g * 2 + i)
        path(
            [(x - 7, y - 3), (x, y - 4, x, y), (x + 2, y - 4, x + 8, y - 3)],
            None,
            "88513232",
            1.45,
        )
    if tag in ("run", "sprint"):
        r = tag == "run"
        streaks(t)
        dust(130, 465, g)
        actor(
            "r",
            162 + 15 * u if r else 78 + 232 * ease(u),
            462,
            1.29 if r else 1.2,
            g,
            "tired" if r else "angry",
            1,
            1,
            True,
        )
        if r:
            label(180, 78, "30", t - 0.54)
            if t > 0.78:
                spark(233, 78, abs(sin((t - 0.78) * 5)))
    elif tag == "idle":
        actor("n", 180, 488, 1.34 + 0.11 * ease(u), g, "smug", -1, hold=True)
        label(180, 83, "0", t - 0.56)
        if t > 0.81:
            for j in range(3):
                line(252 + 5 * j, 83 + 8 * j, 265 + 8 * j, 78 + 12 * j, INK, 2.5)
    elif tag == "question":
        actor("r", 93, 448, 1.02, g, "worry", 1, carry=True)
        actor("n", 268, 448, 1.02, g, "smug", -1)
        with pose(180, 133 - 14 * sin(5 * t), 1 + 0.09 * sin(t * 7), 8 * sin(t * 6)):
            coin(0, 0, 52, 0.46 * sin(t * 4))
            text("?", 0, 19, 61, MILK, INK, 5)
            spark(-46, -37, 0.92 + 0.3 * sin(7 * t))
            spark(50, 37, 0.81 + 0.4 * sin(9 * t))
    elif tag == "deal":
        if u < 0.56:
            for j in range(2):
                for k in range(2 - j):
                    crate(42 + 77 * k, 437 - j * 56, 0.83)
            actor("r", 235, 456, 1.04, g, "happy", -1, hold=True)
            crate(158, 425 - 88 * ease((u - 0.23) * 3), 1.03, 5 * sin(3 * t))
        else:
            sunburst(180, 284, t, 600, "68fff3ac")
            ellipse(189, 436, 83, 11, "55271924")
            coin(
                180,
                278 - 10 * sin(6 * t),
                94 + 14 * ease(u),
                TAU * ease((u - 0.56) / 0.36),
            )
            for x, y, b in [(86, 192, 0), (286, 287, 1), (129, 375, 2), (264, 171, 3)]:
                spark(x, y, 0.6 + 1.6 * abs(sin(t * 4 + b)))
    elif tag == "chair":
        if t < 0.62:
            actor("n", 177, 554, 1.96, g, "smug", 1)
            spark(237, 217, abs(sin(5 * t)) * 1.5)
        else:
            actor("n", 106, 435, 1.08, g, "angry", 1, hammer=True)
            chair(233, 438, 1.16, t, ease((t - 1.3) * 0.9))
            if 1.07 < t < 2.9:
                for j in range(4):
                    phase = (t * 2.7) % 1
                    with pose(191, 344, 1, j * 38 - 60):
                        line(
                            0,
                            -12 - 28 * phase,
                            0,
                            -29 - 37 * phase,
                            "ffef75",
                            4 * (1 - phase),
                        )
            if t > 2.5:
                a.wheel(
                    264 + (t - 2.5) * 91,
                    438 - 47 * abs(sin((t - 2.5) * 5)),
                    17,
                    t * 465,
                )
    elif tag == "lead":
        actor("r", 177, 455, 1.21, g, "tired", 1)
        for j in range(3):
            for h in range(10):
                f = (j * 10 + h) / 30
                m = ease((u - f * 0.56 - 0.11) * 9)
                if m:
                    coin(87 + 87 * j, 476 - h * 5 - 128 * (1 - m), 15 * m, f * 17)
        label(180, 97, "30", t - 0.94)
    elif tag == "hear":
        # A hard cut to the reaction, followed by two quick tremors.
        k = ease((t - 0.66) * 3)
        if t > 1:
            for j in range(6):
                x = 16 + j * 15
                line(x, 186 + (j % 3) * 50, x + 24, 187 + (j % 3) * 50, "fff6dc", 3)
        actor(
            "r",
            189 + 5 * k * sin(t * 65),
            526 + 78 * k,
            1.7 + 0.56 * k,
            g,
            "shock" if t > 0.68 else "tired",
            -1,
        )
    elif tag == "pass":
        f = ease(u * 1.1)
        streaks(t)
        if u < 0.48:
            actor("r", 269 - 357 * f, 371, 0.76, g, "shock", -1)
        x = 54 + 227 * f + 188 * ease((u - 0.78) / 0.22)
        dust(x - 87, 460, t)
        actor("n", x - 176, 460, 0.99, g, "smug", 1, 0.82, hold=True)
        cart(x, 459 + 1.6 * sin(t * 39), 0.90, t)
        if 1.0 < t < 2.52:
            with pose(x, 113, punch((t - 1) * 2)):
                text("×10", 0, 0, 37, GOLD, INK, 5)
    elif tag == "tie":
        actor("r", 91, 459, 1.06, g, "tired", 1)
        actor("n", 267, 459, 1.06, g, "smug", -1)
        label(91, 153, "30", t - 0.07, 0.86)
        label(267, 153, "30", t - 0.53, 0.86)
        if t > 0.86:
            text("=", 180, 163, 32, MILK, INK, 4)
    elif tag == "pay":
        actor("r", 84, 451, 1.02, g, "worry", 1, hold=True)
        actor("n", 271, 451, 1.02, g, "happy", -1, hold=True)
        for j in range(2):
            f = ease((t - 1.32 - j * 0.44) / 0.79)
            if f > 0:
                coin(143 + 68 * f, 334 - 114 * sin(pi * f) - j * 17, 16, TAU * f)
        if t > 2.55:
            label(267, 148, "+2", t - 2.55, 0.88)
    elif tag == "why":
        actor("r", 170, 570, 2.04, g, "worry", 1)
        text("?", 281, 156 + 8 * sin(t * 7), 66, GOLD, INK, 5)
    elif tag == "rent":
        x = 225 + 97 * u
        dust(x - 115, 454, t)
        actor("r", x - 182, 451, 1.01, g, "happy", 1, 0.86, hold=True)
        cart(x, 452 + 2 * sin(35 * t), 0.95, t, 6)
    elif tag == "rest":
        # The cart crosses behind Nico, who has found a seat on a crate.
        x = -70 + 610 * ease(u * 1.2)
        actor("r", x - 96, 372, 0.61, g, "happy", 1, 0.92, hold=True)
        cart(x, 373, 0.54, t, 6)
        crate(171, 484, 1.33)
        actor(
            "n",
            169,
            477,
            1.26,
            g,
            "relief" if t > 1.85 else "smug",
            1,
            hold=True,
            sit=True,
        )
        # The front chair rail conceals the knees.
        ellipse(169, 417, 43, 8, "753d2a")
        for k in [-1, 1]:
            with pose(170 + 26 * k, 416 + 4 * sin(7 * t + k)):
                limb_y = 22 + 5 * sin(t * 6 + k)
                a.limb((0, -10), (k * 8, limb_y), 14, "513b46")
                rect(k * 8 - 15, limb_y - 6, 33, 16, "683d32", INK, 3, 7)
                rect(k * 8 - 15, limb_y + 4, 33, 7, MILK, INK, 2, 3)
        cycle = (t * 1.06) % 1
        coin(255, 332 - 108 * 4 * cycle * (1 - cycle), 17, t * 6)
        if cycle < 0.6:
            spark(280, 201, 1.12 * sin(pi * cycle / 0.6))
    else:
        raise ValueError("Unknown shot " + tag)


def caption(cue, local):
    groups = CAPTIONS[cue["shot"]].split("|")
    assert " ".join(groups) == cue["line"]
    weights = [
        len(v.replace(" ", "")) ** 0.62 + (0.65 if v.endswith((",", "?")) else 0)
        for v in groups
    ]
    duration = cue["seconds"]
    if local > duration + 0.13:
        return
    for word, weight in zip(groups, weights):
        interval = duration * weight / sum(weights)
        if local < interval or word == groups[-1]:
            accent = word in (
                "thirty crates.",
                "moved zero.",
                "earning more?",
                "one gold coin.",
                "ten crates",
                "two coins.",
                "the cart.",
                "to sit down.",
            )
            size = 25
            while a.font(size).measureText(word) > 300:
                size -= 1
            with pose(177, 518, 0.92 + 0.08 * punch(local * 4)):
                text(word, 0, 11, size, GOLD if accent else "ffffff", INK, 5)
            return
        local -= interval


def frame(surface, bgs, cue, idx):
    w = surface.width()
    a.c = surface.getCanvas()
    local = idx / 30
    g = (idx + cue["start"]) / 30
    u = idx / cue["frames"]
    tag = cue["shot"]
    with pose(0, 0, w / 360):
        # Zoom about the subject. Captions stay anchored to the screen.
        with pose(
            180,
            320,
            1.02 + 0.06 * u if tag not in ("pay", "question") else 1.01 + 0.03 * u,
        ):
            a.c.translate(-180, -320)
            shot(tag, local, u, g, bgs[tag == "tie"])
        a.fade(0, 465, 360, 175, "002b1624", "90301c2c")
        caption(cue, local)
    return surface.makeImageSnapshot()


def render(directory, w, check=False):
    assert w % 18 == 0
    cues = json.loads((directory / "cues.json").read_text())
    bgs = [backdrop(w, sunset) for sunset in (False, True)]
    s = sk.Surface(w, w * 16 // 9)
    if check:
        for cue in cues:
            frame(s, bgs, cue, int(cue["frames"] * 0.60)).save(
                str(directory / (cue["shot"] + ".png")), sk.kPNG
            )
        return
    dest = directory / "picture.mp4"
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        f"{w}x{w * 16 // 9}",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "veryfast",
        "-threads",
        "4",
        "-pix_fmt",
        "yuv420p",
        str(dest),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for cue in cues:
            print(cue["shot"], flush=True)
            for i in range(cue["frames"]):
                image = frame(s, bgs, cue, i)
                proc.stdin.write(image.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Video encoder failed")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--check", action="store_true")
    render_args = vars(p.parse_args())
    render(render_args["directory"], render_args["width"], render_args["check"])
