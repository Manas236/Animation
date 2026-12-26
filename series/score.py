"""Original score and Foley synthesizer for timed shots. No external samples."""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy import signal

from .beats import make
from .story import WORLD

RATE = 48000
TAU = np.pi * 2


def write(path, samples):
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes((np.clip(samples, -1, 1) * 32760).astype("<i2").tobytes())


def soundtrack(folder, series=False, style=None, seed=0):
    cues = json.loads((folder / "cues.json").read_text())
    size = sum(c["frames"] for c in cues) * 1600
    voice, fx, music = np.zeros((3, size))
    starts = {} if series else {item["shot"]: item["start"] / 30 for item in cues}
    rng = np.random.default_rng(112)

    def add(track, t, y):
        k = round(RATE * t)
        if k >= len(track):
            return
        if k < 0:
            y = y[-k:]
            k = 0
        track[k : k + len(y)] += y[: size - k]

    def axis(d):
        return np.arange(round(RATE * d)) / RATE

    def note(track, t, f, d, gain, kind="wood"):
        x = axis(d)
        fall = np.exp(-x * 6 / d) * np.minimum(1, x * 620)
        if kind == "bell":
            tone = (
                np.sin(TAU * x * f)
                + 0.46 * np.sin(TAU * x * f * 2.71) * np.exp(-18 * x)
                + 0.18 * np.sin(TAU * x * f * 4.15)
            )
        elif kind == "wood":
            tone = (
                np.sin(TAU * x * f)
                + 0.55 * np.sin(TAU * x * f * 2.02) * np.exp(-17 * x)
                + 0.21 * np.sin(TAU * x * f * 3.88)
            )
        else:
            tone = (
                np.sin(TAU * x * f)
                + 0.27 * np.sin(TAU * x * f * 2)
                + 0.15 * np.sin(TAU * x * f * 3)
            )
        add(track, t, gain * fall * tone)

    def noise(x, f, q=0.8):
        y = signal.lfilter(*signal.iirpeak(f, q, fs=RATE), rng.normal(size=len(x)))
        return y / (np.std(y) + 1e-6)

    def hit(t, mag=1, f=128):
        x = axis(0.22)
        add(
            fx,
            t,
            mag
            * (
                0.045 * noise(x, 1350, 1.8) * np.exp(-x * 59)
                + 0.15 * np.sin(TAU * (f * x - 105 * x * x)) * np.exp(-x * 28)
            ),
        )
        note(fx, t, f * 2.8, 0.12, 0.068 * mag)

    def coins(t, mag=1):
        for sec, freq in [(0, 1175), (0.085, 1760)]:
            note(fx, t + sec, freq, 0.43, 0.13 * mag, "bell")
            note(fx, t + sec, freq * 1.008, 0.32, 0.045 * mag, "bell")
        hit(t, 0.27, 460)

    def swish(t, mag=1, length=0.32):
        x = axis(length)
        g = x / length
        add(
            fx,
            t,
            0.039
            * mag
            * np.sin(g * np.pi) ** 2
            * (
                (1 - g) * noise(x, 1900)
                + g * noise(x, 390)
                + 1.2 * np.sin(TAU * x * (290 - 130 * g))
            ),
        )

    def slide(t, start, end, d, mag):
        x = axis(d)
        add(
            fx,
            t,
            mag
            * np.sin(np.pi * x / d) ** 0.7
            * np.sin(TAU * (start * x + 0.5 * (end - start) * x * x / d)),
        )

    def rolling(t, d, mag):
        x = axis(d)
        add(fx, t, 0.034 * mag * noise(x, 123, 1.5) * np.sin(np.pi * x / d) ** 0.5)
        for i, u in enumerate(np.arange(0, d, 0.104)):
            hit(t + u, mag * rng.uniform(0.23, 0.62), rng.uniform(119, 208))
            if i % 5 == 0:
                slide(t + u, 655, 926, 0.091, 0.042 * mag)

    for index, item in enumerate(cues):
        if series and item["voice"] is None:
            continue
        with wave.open(str(folder / f"{index}.wav")) as f:
            a = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2") / 32768.0
            a = signal.resample_poly(a, RATE, f.getframerate())
        a = signal.sosfilt(
            signal.butter(2, 74, fs=RATE, btype="highpass", output="sos"), a
        )
        a = 0.61 * np.tanh(a * 0.27 / (np.std(a) + 1e-6))
        add(voice, item["start"] / 30, a)
    if series:

        def brass(t, volume=1, pitch=1, d=1.64):
            x = axis(d)
            # Bell modes decay independently. The last strike uses a softer attack.
            for f, amp, loss in [
                (932, 0.125, 2.7),
                (938, 0.074, 3.7),
                (1412, 0.042, 4.2),
                (2256, 0.058, 6),
                (3283, 0.038, 11),
                (5020, 0.011, 18),
            ]:
                env = (
                    np.minimum(1, x * 450)
                    * np.exp(-x * loss)
                    * np.minimum(1, (x[-1] - x) * 30)
                )
                add(fx, t, volume * amp * env * np.sin(TAU * f * pitch * x))
            hit(t, 0.43 * volume, 513)

        def piano(t, m, d, gain):
            x = axis(d)
            f = 440 * 2 ** ((m - 69) / 12)
            y = sum(
                (np.sin(TAU * x * f * k) + 0.65 * np.sin(TAU * x * (f + 0.36) * k))
                * np.exp(-x * (1.45 + k * 0.76) / d)
                / k**1.85
                for k in [1, 2, 3, 4, 6]
            )
            add(
                music,
                t,
                gain * y * np.minimum(1, x * 65) * np.minimum(1, (x[-1] - x) * 8),
            )

        def air(t, d, band, gain):
            x = axis(d)
            add(fx, t, gain * noise(x, band, 1.1) * np.sin(np.pi * x / d) ** 1.5)

        prev = None
        phrase = 0
        for cue in cues:
            b = cue["scene"]
            place = b["place"]
            t = cue["start"] / 30
            duration = cue["frames"] / 30
            sound = b.get("sound")
            if prev != place:
                phrase = 0
                if prev:
                    swish(t - 0.24, 0.41, 0.46)
                prev = place
            if place == "gym":
                if sound in ("tap", "tick"):
                    for q in np.arange(0, duration, 0.32):
                        hit(t + q, 0.27, 420 if sound == "tap" else 836)
                        note(fx, t + q, 1450, 0.086, 0.036)
                elif sound == "wind":
                    for h in range(11):
                        hz = 725 + 58 * h
                        delay = duration * 0.84 * (1 - (1 - h / 11) ** 1.75)
                        note(fx, t + delay, hz, 0.075, 0.091)
                    swish(t + duration - 0.37, 1.12, 0.37)
                elif sound == "stop":
                    hit(t, 0.85, 91)
                    slide(t, 420, 52, 0.34, 0.067)
                elif sound == "slam":
                    swish(t + 0.08, 1.1, 0.51)
                    hit(t + 0.43, 1.4, 99)
                    air(t + 0.37, 0.44, 450, 0.039)
                elif sound in ("metal", "steel"):
                    for v in (0.04, 0.84 * duration):
                        hit(t + v, 0.71, 162)
                        for f in (638, 1190, 2397):
                            note(fx, t + v, f, 0.37, 0.052, "bell")
                        note(fx, t + v + 0.052, 1022, 0.28, 0.035, "bell")
                elif sound == "plant":
                    hit(t + duration * 0.37, 1.4, 112)
                    slide(t + duration * 0.38, 1030, 584, 0.12, 0.039)
                    air(t + duration * 0.35, 0.12, 588, 0.048)
                elif sound == "skip":
                    for j in np.arange(0.0, duration, 0.408):
                        swish(t + j - 0.06, 0.57, 0.19)
                        hit(t + j, 0.35, 143)
                elif sound == "go":
                    for q, f in [(0, 622), (0.17, 932), (0.34, 1244)]:
                        note(fx, t + q, f, 0.54, 0.076, "bell")
                    hit(t, 0.81, 97)
                if sound not in ("stop", "slam", "wind", "go") and phrase > 0:
                    swish(t - 0.15, 0.38, 0.21)
            elif place == "market":
                beat = 0.205
                motif = [74, 78, 81, 83, 81, 78, 74, 73, 71, 74, 78, 81, 83, 78, 76, 73]
                for h in range(round(t / beat), round((t + duration) / beat)):
                    m = motif[h % len(motif)]
                    if h % 4 == 0:
                        note(
                            music,
                            h * beat,
                            440 * 2 ** ((m - 93) / 12),
                            0.51,
                            0.063,
                            "bass",
                        )
                    if h % 8 not in (1, 5, 7):
                        note(music, h * beat, 440 * 2 ** ((m - 69) / 12), 0.24, 0.034)
                    if h % 4 == 2:
                        hit(h * beat, 0.093, 321)
                if phrase and sound != "swish":
                    swish(t - 0.105, 0.36, 0.19)
            elif place in WORLD:
                if b.get("weather") == "rain" or place == "train":
                    x = axis(duration)
                    fade_edges = np.minimum(1, x * 25) * np.minimum(1, (x[-1] - x) * 25)
                    wet = b.get("weather") == "rain"
                    wash = noise(x, 2600 if wet else 210, 0.4)
                    add(fx, t, (0.011 if wet else 0.016) * wash * fade_edges)
                    if wet:
                        for h in np.arange(0, duration, 0.11):
                            note(fx, t + h, rng.uniform(900, 2200), 0.05, 0.005, "bell")
                    else:
                        for h in np.arange(0.1, duration, 0.86):
                            hit(t + h, 0.3, 96)
                            hit(t + h + 0.13, 0.24, 104)
                if b["shot"] in ("walk", "run"):
                    gap = 0.336 if b["shot"] == "walk" else 0.185
                    for j, v in enumerate(np.arange(0.05, duration, gap)):
                        hit(t + v, 0.2 if b["shot"] == "walk" else 0.34, 130 + 26 * (j % 2))
            else:
                x = axis(duration)
                rain = signal.sosfilt(
                    signal.butter(2, 1350, fs=RATE, output="sos"), noise(x, 490, 0.92)
                )
                add(
                    fx,
                    t,
                    0.0027
                    * rain
                    * np.minimum(1, x * 50)
                    * np.minimum(1, (x[-1] - x) * 50),
                )
                for h in np.arange(0, duration, 0.174):
                    note(
                        fx,
                        t + h + rng.uniform(0.01, 0.09),
                        rng.uniform(590, 1400),
                        0.086,
                        0.004,
                        "bell",
                    )
                chord = [
                    (50, 57, 66, 69, 74),
                    (47, 54, 62, 66, 71),
                    (43, 50, 59, 62, 69),
                    (45, 52, 61, 64, 69),
                ][phrase % 4]
                if (
                    sound not in ("ding", "last", "resonate", "resolve")
                    and duration > 1.1
                ):
                    for k, m in enumerate(chord):
                        piano(t + 0.07 + k * 0.216, m, 2.16, 0.036 if k < 2 else 0.023)
            phrase += 1
            at = t + cue["seconds"] + 0.10
            if sound in ("ding", "double", "chime"):
                brass(at, 0.88 if place == "market" else 0.72)
            if sound == "chime":
                brass(t + 0.06, 0.67)
            if sound == "double":
                brass(at + 0.24, 0.80, 1.126)
            if sound == "swish":
                swish(t - 0.17, 0.78)
            if sound == "drop":
                for j in range(5):
                    hit(t + 0.28 + j * 0.12, 0.52, 295 + j * 31)
            if sound == "rain":
                for j in range(3):
                    hit(t + 0.2 + j * 0.38, 0.28, 121 + j * 21)
                for j in range(9):
                    note(
                        fx,
                        t + 0.15 + j * 0.36,
                        1080 + 370 * np.sin(j),
                        0.145,
                        0.012,
                        "bell",
                    )
            if sound == "plate":
                air(t + 0.14, duration * 0.51, 650, 0.023)
                hit(t + duration * 0.565, 0.6, 269)
                note(fx, t + duration * 0.565, 1655, 0.31, 0.071, "bell")
            if sound == "tear":
                air(t + 0.33 * duration, 0.47, 890, 0.032)
                for j in range(12):
                    air(
                        t + 0.36 * duration + 0.023 * j,
                        0.048,
                        1860 + 340 * np.sin(j),
                        0.047,
                    )
            if sound == "slide":
                air(t + 0.13 * duration, 0.56 * duration, 530, 0.032)
                hit(t + 0.73 * duration, 0.34, 206)
            if sound == "last":
                brass(t + 0.065, 0.84, 1, 2.58)
            if sound == "resolve":
                for k, (m, delay) in enumerate(
                    [
                        (43, 0),
                        (50, 0.08),
                        (62, 0.31),
                        (71, 0.69),
                        (74, 1.35),
                        (69, 1.95),
                        (66, 2.19),
                        (50, 2.24),
                        (62, 2.38),
                    ]
                ):
                    piano(t + delay, m, 2.81, 0.046 if k != 4 else 0.054)
            if sound == "steps":
                for j, v in enumerate(np.arange(0, duration, 0.185)):
                    hit(t + v, 0.38, 137 + 30 * (j % 2))
            if sound == "coin":
                coins(t + 0.12)
            if sound == "wheels":
                rolling(t, duration, 0.74)
        # A single downbeat ties the montage together across arbitrary cuts.
        if any(c["scene"]["place"] == "gym" for c in cues):
            downbeat = next(
                (
                    c["start"] / 30 + 0.43
                    for c in cues
                    if c["scene"]["place"] == "gym"
                    and c["scene"].get("sound") == "slam"
                ),
                0,
            )
            step = 60 / 142 / 2
            for h in range(
                -int(downbeat / step), int((size / RATE - downbeat) / step) + 1
            ):
                t = downbeat + h * step
                scene = next(
                    (
                        v["scene"]
                        for v in cues
                        if v["start"] <= t * 30 < v["start"] + v["frames"]
                    ),
                    {},
                )
                if scene.get("place") != "gym" or scene.get("sound") == "stop":
                    continue
                energy = 0.47 if h < 0 else 0.48 if scene.get("sound") == "go" else 1
                base = [38, 34, 41, 36][(h // 8) % 4]
                f = 440 * 2 ** ((base - 69) / 12)
                if h % 4 in (0, 3) and (h % 4 == 0 or h % 8 == 3):
                    length = 0.62 if h % 4 == 0 else 0.21
                    x = axis(length)
                    tail = (
                        np.minimum(1, x * 130) * np.minimum(1, (x[-1] - x) * 13)
                    ) * np.exp(-x * 2.6)
                    bass = np.tanh(
                        1.38 * np.sin(TAU * x * f)
                        + 0.4 * np.sin(TAU * x * 2 * f)
                        + 0.21 * np.sin(TAU * x * 3 * f)
                    )
                    add(music, t, 0.145 * energy * tail * bass)
                    x = axis(0.32)
                    add(
                        music,
                        t,
                        0.18
                        * energy
                        * np.sin(TAU * (53 * x + 1.85 * (1 - np.exp(-72 * x))))
                        * np.exp(-x * 14),
                    )
                if h % 4 == 2:
                    x = axis(0.155)
                    add(
                        music,
                        t,
                        energy
                        * (0.048 * noise(x, 1810, 1.03) + 0.056 * np.sin(TAU * 189 * x))
                        * np.exp(-x * 29),
                    )
                if h >= 0:
                    x = axis(0.07)
                    add(
                        music, t, 0.018 * energy * noise(x, 7450, 2.1) * np.exp(-x * 72)
                    )
                if h % 8 in (0, 2, 3, 6):
                    high = base + [24, 31, 36, 34, 36, 29, 31, 26][h % 8]
                    note(
                        music,
                        t,
                        440 * 2 ** ((high - 69) / 12),
                        0.51,
                        0.065 * energy,
                        "bell",
                    )
                    note(
                        music,
                        t + 0.16,
                        440 * 2 ** ((high - 69) / 12),
                        0.35,
                        0.018 * energy,
                    )
                if h % 8 == 0:
                    piano(t, base + 19, 1.54, 0.033 * energy)
                    piano(t, base + 27, 1.33, 0.026 * energy)
        if style is None and all(c["scene"]["place"] in WORLD for c in cues):
            style = "lofi"
        if style == "none":
            # Voice and effects only, ready for a song attached by Instagram.
            music[:] = 0
        elif style:
            bed = make(style, size / RATE + 0.1, seed)[:size]
            gate = np.ones(size)
            for cue in cues:
                if cue["scene"].get("sound") == "stop":
                    k = cue["start"] * 1600
                    gate[k : k + cue["frames"] * 1600] = 0
            talk = signal.sosfilt(
                signal.butter(1, 3.2, fs=RATE, output="sos"), np.abs(voice)
            )
            duck = 1 - 0.68 * np.clip(talk / (np.percentile(talk, 90) + 1e-6), 0, 1)
            smooth = signal.sosfiltfilt(signal.butter(1, 9, fs=RATE, output="sos"), gate)
            music[:] = 0.56 * bed * duck * smooth
        clock = axis(size / RATE)
        mix = voice + music + fx
        write(
            folder / "mix.wav",
            0.93 * np.tanh(1.34 * mix) * np.minimum(1, (clock[-1] - clock) * 2.6),
        )
        return
    for tag in ("run", "sprint"):
        t = starts[tag]
        for j in range(9):
            hit(t + 0.09 + np.pi * j / 17, 0.57 if j % 2 else 0.42, 124 + 33 * (j % 2))
    for tag in (
        "idle",
        "question",
        "deal",
        "sprint",
        "chair",
        "lead",
        "pass",
        "tie",
        "pay",
        "why",
        "rent",
        "rest",
    ):
        swish(starts[tag] - 0.19, 0.62 if tag != "pass" else 1.32)
    coins(0.61)
    slide(starts["idle"] + 0.62, 340, 102, 0.36, 0.14)
    slide(starts["question"] + 0.18, 375, 850, 0.19, 0.075)
    swish(starts["deal"] + 1.91, 1.1)
    coins(starts["deal"] + 2.56)
    t = starts["chair"]
    coins(t + 0.22, 0.48)
    for i in range(5):
        hit(t + (7 + 2 * i) * np.pi / 17, 1.15, 245 + i * 17)
        note(fx, t + (7 + 2 * i) * np.pi / 17, 781 + i * 10, 0.19, 0.066, "bell")
    rolling(t + 2.65, 0.72, 0.7)
    for i in range(11):
        coins(starts["lead"] + 0.28 + 0.13 * i, 0.36)
    t = starts["hear"]
    slide(t + 0.82, 381, 780, 0.126, 0.10)
    rolling(t + 1.10, 1.32, 1.6)
    rolling(starts["pass"] + 0.4, 2.46, 0.61)
    coins(starts["pass"] + 1.11)
    swish(starts["pass"] + 2.60, 1.2)
    coins(starts["tie"] + 0.12, 0.66)
    coins(starts["tie"] + 0.6, 0.88)
    for j in (0, 1):
        slide(starts["pay"] + 1.4 + 0.44 * j, 430, 950, 0.26, 0.05)
        coins(starts["pay"] + 2.06 + 0.44 * j, 0.89)
    slide(starts["why"] + 0.44, 378, 592, 0.19, 0.09)
    rolling(starts["rent"], 1.31, 0.99)
    rolling(starts["rest"], 2.21, 0.48)
    for j in range(4):
        coins(starts["rest"] + 0.93 * j, 0.49)
    # Plucked bass, syncopated wood notes, soft brush and a brief musical stop.
    pulse = 60 / 114
    roots = [50, 46, 43, 45]
    pattern = [12, 19, 24, 27, 19, 15, 12, 19, 24, 22, 19, 15, 19, 22, 24, 27]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    for i, t in enumerate(np.arange(0, size / RATE, pulse / 2)):
        if (
            starts["hear"] - 0.09 < t < starts["pass"]
            or starts["why"] - 0.05 < t < starts["rent"]
            or t > size / RATE - 0.93
        ):
            continue
        root = roots[(i // 8) % 4]
        if i % 4 in (0, 3):
            note(
                music,
                t,
                hz(root - 12 + (7 if i % 4 else 0)),
                0.54,
                0.093 if i % 4 == 0 else 0.054,
                "bass",
            )
        if i % 8 not in (2, 5):
            note(music, t, hz(root + pattern[i % 16]), 0.31, 0.032 if i % 2 else 0.047)
        x = axis(0.10)
        add(music, t, 0.008 * np.exp(-x * 64) * noise(x, 5400))
        if i % 4 == 2:
            note(music, t, 268, 0.11, 0.044)
    for j, n in enumerate([50, 57, 62, 65, 69, 74]):
        note(music, size / RATE - 0.89 + j * 0.063, hz(n), 0.60, 0.053)
    t = axis(size / RATE)
    mix = voice + fx + music
    write(
        folder / "mix.wav", 0.93 * np.tanh(1.34 * mix) * np.minimum(1, (t[-1] - t) * 16)
    )


def finish(folder):
    from engine.jobs import dump, qc
    from engine.quality import measure

    soundtrack(folder)
    target = folder / "market.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(folder / "picture.mp4"),
            "-i",
            str(folder / "mix.wav"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            str(target),
        ],
        check=True,
    )
    n = sum(cue["frames"] for cue in json.loads((folder / "cues.json").read_text()))
    dump(folder / "ffprobe.json", qc(target, n, 1080, True))
    dump(folder / "quality.json", measure(target, True))


if __name__ == "__main__":
    import sys

    finish(Path(sys.argv[1]))
