"""Compose shots from the episode vocabulary. No episode title or shot index dispatch."""

import wave
from math import cos, exp, pi, sin

import numpy as np
import skia as sk

from . import art as a
from .art import GOLD, INK, actor, coin, ellipse, pose, spark, text
from .gym import gymshot, studio
from .market import backdrop, dust, ease, punch, streaks
from .props import bell, bread, cookie, counter, half, hand, jar, plate, rain, room
from .story import PEOPLE


def envelope(path, n):
    # Per-frame RMS with a very short attack/release. Jaw follows the actual speaker.
    with wave.open(str(path)) as f:
        pcm = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(float)
        rate = f.getframerate()
    blocks = np.arange(n + 1) * rate // 30
    power = np.r_[0, (pcm**2).cumsum()]
    amp = np.sqrt(np.diff(power[blocks.clip(max=len(pcm))]) / np.diff(blocks))
    return np.convolve(
        (amp / max(1, np.percentile(amp, 87))).clip(0, 1), [0.16, 0.68, 0.16], "same"
    )


def sets(w, places):
    views = {}
    for name in places:
        if name == "market":
            views[name] = backdrop(w, False)
        else:
            surface = sk.Surface(w, w * 16 // 9)
            a.c = surface.getCanvas()
            a.c.scale(w / 360, w / 360)
            if name == "gym":
                studio()
            else:
                room()
            views[name] = surface.makeImageSnapshot()
    return views


def subtitle(line, t, duration):
    if not line or t >= duration + 0.11:
        return
    phrases = line.split("|")
    weights = [
        len(x.strip("* ")) ** 0.7 + 0.5 * x.endswith((".", ",", "?")) for x in phrases
    ]
    for i, (phrase, w) in enumerate(zip(phrases, weights)):
        sec = w * duration / sum(weights)
        if t < sec or i == len(phrases) - 1:
            size = 24
            words = phrase.replace("*", "").strip()
            while size > 8 and a.font(size).measureText(words) > 296:
                size -= 1
            with pose(177, 509, 0.91 + 0.09 * punch(5 * t)):
                text(words, 0, 8, size, GOLD if "*" in phrase else "ffffff", INK, 5)
            return
        t -= sec


def draw(surface, views, cue, i, jaw):
    a.c = surface.getCanvas()
    b = cue["scene"]
    shot = b["shot"]
    place = b["place"]
    home = place == "home"
    move = b.get("move", "in")
    prop = b.get("prop")
    sound = b.get("sound")
    g = (cue["start"] + i) / 30
    t = i / 30
    u = i / cue["frames"]
    delta = t - cue["seconds"] - 0.1

    def ring(time):
        return exp(-3.65 * time) if time >= 0 else 0

    ding = ring(delta) if sound in ("ding", "double", "chime") else 0
    if sound == "double":
        ding += ring(delta - 0.24)
    if sound == "chime":
        ding += ring(t - 0.06) * 0.63
    if sound in ("resonate", "last"):
        ding = ring(t - 0.065) * (0.75 if sound == "last" else 0.24)
    zoom = {
        "in": 1.018 + 0.115 * ease(u),
        "still": 1.02,
        "out": 1.16 - 0.14 * ease(u),
        "punch": 1.11 + 0.08 * u + (0.09 * ding if not home else 0),
    }[move]
    with pose(0, 0, surface.width() / 360):
        with pose(180 + ding * sin(t * 61) * (0 if home else 3.5), 320, zoom):
            a.c.translate(-180, -320)
            bg = views[place]
            pan = -30 * u if shot != "run" and shot != "cart" else 310 - (t * 330) % 620
            a.c.drawImageRect(
                bg,
                sk.Rect.MakeXYWH(
                    0 if place != "market" else -360 + pan,
                    0,
                    360 if place != "market" else 1080,
                    640,
                ),
                sk.SamplingOptions(sk.FilterMode.kLinear),
            )
            if home:
                rain(g)
            elif place == "market":
                for k in range(3):
                    x = (g * 43 + 147 * k) % 403 - 18
                    y = 67 + 13 * k + 5 * sin(g * 2 + k)
                    a.path(
                        [
                            (x - 8, y - 2),
                            (x, y - 5, x, y),
                            (x + 3, y - 5, x + 8, y - 2),
                        ],
                        None,
                        "94503439",
                        1.3,
                    )

            def cast(key, x, y, scale, look, mood, **kw):
                who = b[key]
                talk = jaw if b.get("speaker") == who else 0
                tilt = 2.6 * talk * look
                if mood in ("sad", "brave"):
                    tilt += look * (6 - 4 * ease(u))
                if sound in ("ding", "double") and delta > 0:
                    mood = "sad" if home else "shock"
                    tilt += look * ding * (5 if home else 13)
                    if sound == "double":
                        mood = "tired" if delta > 0.25 else "worry"
                        tilt -= 15 * ease(delta * 3.5)
                if mood == "curious":
                    tilt = -8
                tear = 0
                if prop == "touch":
                    if key == "right":
                        tear = ease((t - 0.58) * 0.74)
                        tilt = look * 7 * ease(t - 0.2)
                    if t > 1.56:
                        mood = "relief" if key == "left" else "brave"
                actor(
                    PEOPLE[who],
                    x,
                    y,
                    scale,
                    g,
                    mood,
                    look,
                    talk=talk,
                    tilt=tilt,
                    tear=tear,
                    free_arm=prop in ("touch", "share")
                    and (prop == "touch" or key == "left"),
                    **kw,
                )

            mood = b.get("mood", "happy")
            other = b.get("other", "happy")
            if place == "gym":
                gymshot(
                    b,
                    g,
                    t,
                    u,
                    jaw if b.get("speaker") == b.get("actor") and "actor" in b else 0,
                )
            elif shot == "bell":
                counter(home, 335)
                if not home:
                    a.sunburst(180, 278, g, 670, "52fff2a5")
                    for j in range(6):
                        phi = j * pi / 3 + t * 0.37
                        spark(
                            180 + 122 * sin(phi),
                            266 + 122 * cos(phi),
                            0.7 + abs(cos(t * 5 + j)),
                        )
                bell(
                    180,
                    367,
                    (2.32 if not home else 1.89)
                    * (0.85 + 0.15 * punch(t * 2.3) if not home else 1),
                    g,
                    ding,
                )
            elif shot == "solo":
                look = -1 if b["actor"] in ("mum", "nico") else 1
                x = 179 + (-10 if look > 0 else 10)
                y = 608 if home else 578
                s = 1.95 if home else 1.88
                if mood == "brave":
                    s = 2.22
                    y = 663
                if sound == "double":
                    x += 26 * ease(u)
                    s = 1.55
                    y = 529
                cast("actor", x, y, s, look, mood)
                counter(home, 397 if not home else 426)
                if prop == "crumbs":
                    for j in range(6):
                        v = (j * 43 + 11) % 37
                        xx = x - 37 + j * 11 + 3 * sin(g * 5)
                        yy = y - s * 151 + v + min(130, 500 * max(0, delta) ** 2)
                        ellipse(xx, yy, 2.7, 2.3, "874425")
                    bell(244, 440, 1.03, t, ding)
                if prop == "jar":
                    jar(104, 429, 1.42)
                if prop == "coin":
                    coin(99, 386, 38, g)
                if prop == "bread":
                    bread(187, 420, 1.32)
                if home and b["actor"] == "mum":
                    bell(79, 460, 0.87, t, ding)
            elif shot in ("pair", "table"):
                cast("left", 94, 456, 1.09, 1, mood)
                cast(
                    "right", 265, 461, 1.27 if b["right"] == "mum" else 1.10, -1, other
                )
                counter(home, 350)
                if not home:
                    if prop == "jar":
                        jar(96, 392, 1.1)
                    if prop == "coin":
                        coin(101, 354, 34, g)
                    if prop == "cookies":
                        for j in range(5):
                            f = max(0, 1 - t * 3 + 0.36 * j)
                            cookie(
                                275 + (j % 2) * 15 - 17,
                                395 - 10 * j - 70 * f,
                                0.77,
                                18 * j + f * 62,
                            )
                    if prop in ("jar", "cookies") or ding:
                        bell(180, 410, 1.19, t, ding)
                else:
                    plate(94, 403, 0.95)
                    plate(269, 403, 0.95)
                    if prop in ("touch", "share", "halves"):
                        transfer = ease((u - 0.12) * 1.64) if prop == "share" else 1
                        half(93, 381, 0.82, -1, -6)
                        xx = 113 + 138 * transfer
                        half(xx, 383 - sin(transfer * pi) * 20, 0.81, 1, -8 * transfer)
                        if prop == "share":
                            a.limb(
                                (86, 349),
                                (xx - 9, 363 - sin(transfer * pi) * 20),
                                16,
                                "c33b35",
                            )
                            ellipse(
                                xx - 9,
                                363 - sin(transfer * pi) * 20,
                                12,
                                12,
                                a.SKIN,
                                INK,
                                3,
                            )
                        if prop == "touch":
                            f = ease((t - 0.23) * 0.9)
                            for x, v, col in (
                                (103, 169, "be3f32"),
                                (254, 241 - 66 * f, "9c3551"),
                            ):
                                a.limb(
                                    (x, 338),
                                    (v, 359 - 16 * sin(f * pi) * (x == 254)),
                                    15,
                                    col,
                                )
                                ellipse(
                                    v,
                                    359 - 16 * sin(f * pi) * (x == 254),
                                    14,
                                    11,
                                    a.SKIN,
                                    INK,
                                    2.4,
                                )
                    else:
                        bread(94, 381, 0.97)
                    bell(180, 451, 0.7, t, ding)
            elif shot == "window":
                cast_window = 1.03 + 0.29 * ease(u)
                actor(
                    "m",
                    127 + 52 * ease(u),
                    470,
                    cast_window,
                    g,
                    "gentle",
                    1,
                    0.23 * (1 - ease(u * 1.8)),
                    free_arm=True,
                )
                counter(True, 368)
                xx = 201 + 22 * ease(u)
                yy = 345 + 27 * ease((u - 0.45) * 2)
                a.limb((147 + 52 * ease(u), 338), (xx + 29, yy + 5), 17, "a63350")
                bread(xx, yy, 1.16)
                ellipse(xx + 29, yy + 5, 13, 11, a.SKIN, INK, 2)
            elif shot == "serve":
                counter(True, 188)
                f = ease(u * 1.7)
                xx = 312 - f * 140
                plate(xx, 338, 1.87)
                bread(xx, 306, 1.93)
                hand(xx + 107 + ease((u - 0.57) * 3) * 123, 332, 1, "ad3556", 1.53)
                bell(62, 215, 0.89, g)
            elif shot == "split":
                counter(True, 191)
                plate(180, 375, 1.89)
                f = ease((u - 0.32) * 3.35)
                y = 300 - 26 * sin(u * pi)
                if f == 0:
                    bread(180, y, 2.23)
                else:
                    for j in (-1, 1):
                        half(180 + j * f * 52, y + f * 7, 2.16, j, j * f * 17)
                    for j in range(14):
                        progress = min(1, max(0, (u - 0.38) * 2.1))
                        if progress > 0:
                            ellipse(
                                180 + sin(j * 6.9) * 43 * progress,
                                min(376 + j % 11, y + 17 + progress**2 * (153 + 4 * j)),
                                2.7,
                                3,
                                "f1b653",
                                "9f452d",
                                1,
                            )
                for j in (-1, 1):
                    hand(180 + j * (79 + f * 46), y + 14, j, "d93830", 1.52)
            elif shot in ("run", "cart"):
                streaks(g)
                x = 118 + 95 * ease(u)
                if shot == "cart":
                    x -= 82
                dust(x, 451, g)
                cast(
                    "actor",
                    x,
                    452,
                    1.1,
                    1,
                    mood,
                    run=0.85,
                    carry=prop == "crate",
                    hold=shot == "cart",
                )
                if shot == "cart":
                    a.cart(x + 171, 454, 0.83, t, 6)
            else:
                raise ValueError("Unhandled shot")
        a.fade(0, 450, 360, 190, "00131624", "b02b1325")
        subtitle(b.get("line", ""), t, cue["seconds"])
    return surface.makeImageSnapshot()
