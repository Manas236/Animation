"""Original background beds in fourteen styles. No samples, no licences, no network.

make(style, seconds, seed) composes a new tune each time the seed changes: the key,
chord loop and hook all move, the style's drums and instruments stay recognisable.
"""

import numpy as np
from scipy import signal

RATE = 48000
TAU = 2 * np.pi
MINOR, MAJOR = (0, 2, 3, 5, 7, 8, 10), (0, 2, 4, 5, 7, 9, 11)
# Raga-flavoured scales used by the two Hindi styles.
BHAIRAVI, YAMAN = (0, 1, 3, 5, 7, 8, 10), (0, 2, 4, 6, 7, 9, 11)

# bpm, scale, chord loops (scale degrees), root midi range, mood tags
STYLES = {
    "phonk": (138, MINOR, [(0, 0, 5, 6), (0, 3, 5, 4)], (40, 45), "hype dark"),
    "uk_drill": (142, MINOR, [(0, 5, 3, 4), (0, 0, 5, 4)], (38, 43), "dark tense"),
    "uk_grime": (140, MINOR, [(0, 0, 1, 0), (0, 5, 0, 6)], (39, 43), "hype cocky"),
    "trap": (144, MINOR, [(0, 5, 2, 6), (0, 3, 5, 4)], (38, 43), "hype cocky"),
    "boombap": (90, MINOR, [(0, 3, 6, 2), (0, 5, 3, 4)], (43, 48), "cocky warm"),
    "lofi": (76, MAJOR, [(3, 2, 1, 0), (0, 5, 1, 4)], (43, 48), "calm warm"),
    "hindi_lofi": (78, YAMAN, [(0, 4, 5, 1), (0, 1, 0, 4)], (45, 50), "calm sad romantic"),
    "sad_hindi": (70, BHAIRAVI, [(0, 5, 3, 6), (0, 1, 5, 0)], (45, 49), "sad reflective"),
    "bhangra": (100, MAJOR, [(0, 0, 3, 4), (0, 3, 0, 4)], (45, 50), "party funny"),
    "bollywood_anthem": (92, MINOR, [(0, 5, 2, 6), (0, 3, 5, 6)], (43, 47), "hope hype"),
    "cinematic": (68, MINOR, [(0, 5, 2, 6), (0, 3, 5, 4)], (41, 46), "sad reflective"),
    "uplift": (116, MAJOR, [(0, 4, 5, 3), (3, 4, 5, 0)], (43, 48), "hope warm"),
    "comedy": (124, MAJOR, [(0, 4, 0, 4), (0, 3, 4, 0)], (45, 50), "funny"),
    "investigate": (96, MINOR, [(0, 0, 5, 4), (0, 1, 0, 6)], (40, 45), "tense serious"),
}
# Same-key drops to silence are handled by the mixer, not here.


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def axis(sec):
    return np.arange(int(RATE * sec)) / RATE


def edge(x, attack=0.004, release=0.03):
    return np.minimum(1, x / attack) * np.minimum(1, (x[-1] - x) / release)


class Band:
    def __init__(self, seconds, seed):
        self.n = int(RATE * seconds)
        self.dry, self.wet, self.pump = np.zeros((3, self.n))
        self.rng = np.random.default_rng(seed)
        self.cache = {}

    def add(self, t, y, gain=1.0, room=0.0):
        k = int(RATE * t)
        if k < 0 or k >= self.n:
            return
        y = y[: self.n - k] * gain
        self.dry[k : k + len(y)] += y
        if room:
            self.wet[k : k + len(y)] += y * room

    def hold(self, key, build):
        if key not in self.cache:
            self.cache[key] = build()
        return self.cache[key]

    def noise(self, sec, lo, hi):
        sos = signal.butter(2, (lo, hi), "bandpass", fs=RATE, output="sos")
        y = signal.sosfilt(sos, self.rng.normal(size=int(RATE * sec)))
        return y / (np.abs(y).max() + 1e-9)

    # --- drums
    def kick(self, t, gain=1.0, punch=52, decay=9):
        def build():
            x = axis(0.42)
            y = np.sin(TAU * (punch * x + 2.6 * (1 - np.exp(-48 * x)))) * np.exp(-x * decay)
            return np.tanh(1.9 * y) * edge(x, 0.001) + 0.12 * np.exp(-x * 300)

        self.add(t, self.hold(("k", punch, decay), build), 0.62 * gain)
        k = int(RATE * t)
        if 0 <= k < self.n:
            fall = np.exp(-axis(0.22) * 15)[: self.n - k]
            self.pump[k : k + len(fall)] = np.maximum(self.pump[k : k + len(fall)], fall)

    def snare(self, t, gain=1.0, kind="snare"):
        def build():
            x = axis(0.26)
            if kind == "clap":
                e = sum(np.exp(-90 * np.maximum(0, x - d)) * (x >= d) for d in (0, 0.011, 0.022))
                return self.noise(0.26, 900, 5200) * (0.5 * e + 0.6 * np.exp(-x * 22))
            if kind == "rim":
                return (np.sin(TAU * 1720 * x) + 0.6 * np.sin(TAU * 830 * x)) * np.exp(-x * 95)
            body = np.sin(TAU * (182 * x + 0.7 * (1 - np.exp(-60 * x)))) * np.exp(-x * 24)
            return 0.6 * body + 0.72 * self.noise(0.26, 1300, 9000) * np.exp(-x * 19)

        self.add(t, self.hold(("s", kind), build), 0.46 * gain, 0.16)

    def hat(self, t, gain=1.0, open_=False):
        def build():
            sec = 0.26 if open_ else 0.06
            x = axis(sec)
            return self.noise(sec, 7200, 15500) * np.exp(-x * (13 if open_ else 72))

        self.add(t, self.hold(("h", open_), build), 0.26 * gain)

    def tabla(self, t, stroke, gain=1.0, sa=146.8):
        def build():
            x = axis(0.55)
            if stroke == "ge":
                f = 82 + 38 * (1 - np.exp(-9 * x))
                y = np.sin(TAU * np.cumsum(f) / RATE) * np.exp(-x * 7)
            elif stroke == "ka":
                y = 0.5 * self.noise(0.55, 300, 1500) * np.exp(-x * 65)
            else:
                loss = 8 if stroke == "tin" else 17
                y = sum(
                    g * np.sin(TAU * sa * 2 * k * x) * np.exp(-x * loss * (0.7 + 0.3 * k))
                    for k, g in ((1, 0.55), (2, 0.7), (3, 0.32), (4, 0.15))
                )
                y += 0.35 * self.noise(0.55, 1800, 6000) * np.exp(-x * 160)
            return y * edge(x, 0.0008)

        self.add(t, self.hold(("t", stroke, round(sa)), build), 0.36 * gain, 0.1)

    def dhol(self, t, side, gain=1.0):
        def build():
            x = axis(0.36)
            if side == "low":
                y = np.sin(TAU * (74 * x + 1.5 * (1 - np.exp(-42 * x)))) * np.exp(-x * 11)
                return np.tanh(2 * y) + 0.2 * self.noise(0.36, 200, 1400) * np.exp(-x * 60)
            y = np.sin(TAU * 330 * x) * np.exp(-x * 34)
            return 0.5 * y + 0.7 * self.noise(0.36, 1500, 7000) * np.exp(-x * 48)

        self.add(t, self.hold(("d", side), build), 0.42 * gain, 0.12)

    # --- pitched
    def sub(self, t, m, sec, gain=1.0, to=None, drive=1.6):
        x = axis(sec)
        f = np.full(len(x), hz(m))
        if to is not None:
            f = hz(m) * (hz(to) / hz(m)) ** np.clip((x / sec - 0.55) / 0.25, 0, 1)
        y = np.tanh(drive * np.sin(TAU * np.cumsum(f) / RATE))
        self.add(t, y * edge(x, 0.004, 0.05) * np.exp(-x * 1.1), 0.34 * gain)

    def pluck(self, t, m, sec, gain=1.0, bright=1.0, room=0.3):
        def build():
            x = axis(sec)
            f = hz(m)
            y = sum(
                np.sin(TAU * f * k * x) * np.exp(-x * (2.4 + 1.7 * k / bright)) / k ** (1.5 / bright)
                for k in range(1, 9)
                if f * k < 12000
            )
            return y * edge(x, 0.002)

        self.add(t, self.hold(("p", m, round(sec, 3), bright), build), 0.13 * gain, room)

    def keys(self, t, m, sec, gain=1.0):
        def build():
            x = axis(sec)
            f = hz(m)
            mod = 0.9 * np.exp(-x * 3.5) * np.sin(TAU * f * x)
            y = np.sin(TAU * f * x + mod) + 0.15 * np.sin(TAU * f * 7 * x) * np.exp(-x * 22)
            return y * np.exp(-x * 1.3) * (1 + 0.12 * np.sin(TAU * 4.6 * x)) * edge(x, 0.006, 0.09)

        self.add(t, self.hold(("e", m, round(sec, 3)), build), 0.105 * gain, 0.22)

    def strings(self, t, m, sec, gain=1.0, attack=0.25, cut=2400):
        def build():
            x = axis(sec)
            y = sum(
                signal.sawtooth(TAU * hz(m) * d * x + p)
                for d, p in ((1, 0), (1.004, 1.3), (0.996, 2.6))
            )
            y = signal.sosfilt(signal.butter(2, cut, fs=RATE, output="sos"), y)
            return y * edge(x, attack, min(0.35, sec / 3))

        self.add(t, self.hold(("v", m, round(sec, 3), attack, cut), build), 0.036 * gain, 0.5)

    def flute(self, t, m, sec, gain=1.0, slide=0):
        x = axis(sec)
        vib = 0.16 * np.sin(TAU * 5.1 * x) * np.clip((x - 0.18) * 4, 0, 1)
        f = hz(m + slide * np.exp(-x * 17) + vib)
        ph = TAU * np.cumsum(f) / RATE
        y = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
        y += 0.05 * self.noise(sec, 1500, 5000)
        self.add(t, y * edge(x, 0.055, min(0.12, sec / 3)), 0.115 * gain, 0.55)

    def sitar(self, t, m, sec, gain=1.0, slide=0):
        x = axis(sec)
        ph = TAU * np.cumsum(hz(m + slide * np.exp(-x * 22))) / RATE
        y = sum(
            np.sin(k * ph) * np.exp(-x * (1.8 + 0.34 * k)) * (0.35 + 0.65 * abs(np.sin(k * 0.9))) / k**0.75
            for k in range(1, 15)
            if hz(m) * k < 12000
        )
        self.add(t, y * edge(x, 0.002), 0.062 * gain, 0.35)

    def bell(self, t, m, sec, gain=1.0):
        def build():
            x = axis(sec)
            f = hz(m)
            return edge(x, 0.002) * (
                np.sin(TAU * f * x) * np.exp(-x * 4)
                + 0.5 * np.sin(TAU * f * 2.76 * x) * np.exp(-x * 9)
                + 0.2 * np.sin(TAU * f * 5.4 * x) * np.exp(-x * 18)
            )

        self.add(t, self.hold(("b", m, round(sec, 3)), build), 0.115 * gain, 0.42)

    def cowbell(self, t, m, sec=0.24, gain=1.0):
        def build():
            x = axis(sec)
            f = hz(m)
            y = signal.square(TAU * f * x) + signal.square(TAU * f * 1.504 * x)
            y = signal.sosfilt(signal.butter(2, (500, 6500), "bandpass", fs=RATE, output="sos"), y)
            return np.tanh(1.5 * y) * np.exp(-x * 12) * edge(x, 0.001)

        self.add(t, self.hold(("c", m, sec), build), 0.13 * gain, 0.28)

    def reese(self, t, m, sec, gain=1.0, cut=700):
        def build():
            x = axis(sec)
            y = signal.square(TAU * hz(m) * x) + signal.sawtooth(TAU * hz(m) * 1.007 * x)
            y = signal.sosfilt(signal.butter(3, cut, fs=RATE, output="sos"), y)
            return np.tanh(y) * edge(x, 0.003, 0.03)

        self.add(t, self.hold(("r", m, round(sec, 3), cut), build), 0.17 * gain)

    def finish(self, room=0.9, pump=0.35):
        if room:
            x = axis(1.3)
            tail = np.random.default_rng(5).normal(size=len(x)) * np.exp(-x * 5.2)
            tail = signal.sosfilt(signal.butter(1, (300, 5200), "bandpass", fs=RATE, output="sos"), tail)
            tail /= np.sqrt((tail**2).sum())
            self.dry += room * signal.fftconvolve(self.wet, tail)[: self.n]
        y = self.dry * (1 - pump * self.pump)
        y = signal.sosfilt(signal.butter(2, 32, "highpass", fs=RATE, output="sos"), y)
        # Phone speakers drop everything under about 200 Hz. Keep the low end in
        # proportion, give it audible harmonics and lift the hats and hooks.
        low = signal.sosfiltfilt(signal.butter(3, 190, fs=RATE, output="sos"), y)
        mid = y - low
        rms = lambda v: np.sqrt((v**2).mean()) + 1e-9  # noqa: E731
        low *= min(1, 1.1 * rms(mid) / rms(low))
        grit = np.tanh(4 * low / (3 * rms(low)))
        grit = signal.sosfilt(
            signal.butter(2, (210, 1400), "bandpass", fs=RATE, output="sos"), grit
        )
        air = signal.sosfilt(signal.butter(2, 3500, "highpass", fs=RATE, output="sos"), mid)
        y = low + mid + 0.5 * rms(mid) * grit + 0.8 * air
        return np.tanh(y * 0.16 / rms(y))


def tune(rng, scale, length=8, low=0, high=9):
    """A short hook: four notes, an answer, small steps, landing on a chord tone."""
    first = [int(rng.choice([0, 2, 4, 7]))]
    while len(first) < length // 2:
        step = int(rng.choice([-2, -1, -1, 1, 1, 2, 3]))
        first.append(int(np.clip(first[-1] + step, low, high)))
    answer = first[:-1] + [int(rng.choice([0, 2, 4]))]
    return first + answer


def make(style, seconds, seed=0):
    if style not in STYLES:
        raise ValueError("Unknown music style")
    rng = np.random.default_rng([sum(map(ord, style)), seed])
    bpm, scale, loops, keys, _ = STYLES[style]
    band = Band(seconds, seed + 1)
    root = int(rng.integers(keys[0], keys[1] + 1))
    loop = loops[int(rng.integers(len(loops)))]
    hook = tune(rng, scale)
    alt = tune(rng, scale)
    beat = 60 / bpm
    s16 = beat / 4

    def deg(d, octave=0):
        return root + 12 * octave + scale[d % 7] + 12 * (d // 7)

    bars = int(seconds / (4 * beat)) + 1
    for bar in range(bars):
        t0 = bar * 4 * beat
        ch = loop[bar % 4]
        triad = (ch, ch + 2, ch + 4)
        line = hook if bar % 4 != 3 else alt
        fill = bar % 4 == 3
        at = lambda s: t0 + s * s16  # noqa: E731

        if style == "phonk":
            for s in (0, 4, 8, 12):
                band.kick(at(s), 1.05, 48, 8)
                band.hat(at(s + 2), 1.1, True)
            for s in (4, 12):
                band.snare(at(s), 0.95, "clap")
            for s in (0, 3, 6, 10, 12):
                band.sub(at(s), deg(ch, -1), 2.2 * s16, 1.15, drive=4)
            for i, s in enumerate((0, 3, 6, 8, 11, 14)):
                band.cowbell(at(s), deg(line[i], 2), gain=1.15)
        elif style == "uk_drill":
            low = deg(ch, -1)
            for s, d, to in ((0, 5, None), (6, 4, low + 12), (11, 4, low - 2 if fill else None)):
                band.sub(at(s), low, d * s16, 1.2, to, 2.4)
            for s in (0, 6, 11):
                band.kick(at(s), 0.8)
            band.snare(at(8 if bar % 2 == 0 else 12), 1.05)
            if bar % 2:
                band.snare(at(6), 0.6, "rim")
            for s in (0, 3, 6, 8, 11, 14):
                band.hat(at(s), 1.1)
            for k in range(3 if bar % 2 else 0):
                band.hat(at(12 + k * 4 / 3), 0.8)
            for i, s in enumerate((0, 3, 6, 10, 12)):
                band.pluck(at(s), deg(ch + line[i] % 5, 2), 0.9, 1.05, 0.9, 0.6)
            for d in triad[:2]:
                band.strings(at(0), deg(d, 1), 16 * s16, 0.9, 0.2, 1700)
        elif style == "uk_grime":
            for s in (0, 6, 10):
                band.kick(at(s), 0.95, 55, 11)
            for s in (4, 12):
                band.snare(at(s), 1.0, "clap")
            for s in range(0, 16, 2):
                band.hat(at(s), 0.9 if s % 4 else 0.6)
            for s, d in ((0, 2.6), (3, 1.4), (6, 2.6), (11, 1.2), (13, 2)):
                band.reese(at(s), deg(ch if s < 11 else ch + 1, -1), d * s16, 1.0)
            for i, s in enumerate((0, 2, 3, 6, 8, 10, 11)):
                band.strings(at(s), deg(line[i], 2), 1.6 * s16, 2.5, 0.006, 3600)
        elif style == "trap":
            for s in (0, 7, 10):
                band.kick(at(s), 0.9)
                band.sub(at(s), deg(ch, -1), 3.4 * s16, 1.2, drive=2.6)
            band.snare(at(8), 1.1, "clap")
            for s in np.arange(0, 16, 2):
                band.hat(at(s), 0.95)
            for k in range(6):
                band.hat(at((14 if bar % 2 else 6) + k / 3), 0.65)
            for i, s in enumerate((0, 3, 4, 8, 11, 12)):
                band.bell(at(s), deg(ch + line[i] % 5, 2), 1.1, 1.0)
            for d in triad:
                band.strings(at(0), deg(d, 1), 16 * s16, 0.55, 0.5, 1100)
        elif style in ("boombap", "lofi"):
            swing = 0.55 * s16
            for s in (0, 7, 10) if style == "boombap" else (0, 10):
                band.kick(at(s), 0.95 if style == "boombap" else 0.7)
            for s in (4, 12):
                band.snare(at(s) + 0.008, 0.95 if style == "boombap" else 0.5, "snare")
            for s in range(0, 16, 2):
                band.hat(at(s) + (swing if s % 4 else 0), 0.75 if s % 4 else 0.5)
            for k, d in enumerate(triad + (ch + 6,)):
                for s, n in ((0, 7), (7.4, 6)) if style == "lofi" else ((0, 3.5), (6, 2.5), (10, 4)):
                    band.keys(at(s) + 0.012 * k, deg(d, 1), n * s16, 0.85)
            band.sub(at(0), deg(ch, -1) + (12 if root < 45 else 0), 5 * s16, 0.75, drive=1.1)
            band.sub(at(10), deg(ch, -1) + (12 if root < 45 else 0), 4 * s16, 0.6, drive=1.1)
            if bar % 2 or style == "boombap":
                for i, s in enumerate((2, 5, 8, 13)):
                    band.pluck(at(s) + swing * (s % 4 == 2), deg(line[i], 2), 1.2, 0.7, 0.8, 0.5)
        elif style in ("hindi_lofi", "sad_hindi"):
            sad = style == "sad_hindi"
            for k, m in enumerate((7, 12, 12, 0)):
                band.sitar(at(4 * k), root + m, 1.9, 0.42)
            sa = hz(root + 12)
            # An eight-beat keherwa: dha ge na ti na ka dhin na
            for k, bol in enumerate(("dha", "ge", "na", "tin", "na", "ka", "dha", "na")):
                if sad and k in (1, 5):
                    continue
                band.tabla(at(2 * k), "na" if bol == "dha" else bol, 0.8 if not sad else 0.55, sa)
                if bol == "dha":
                    band.tabla(at(2 * k), "ge", 0.9 if not sad else 0.6, sa)
            for d in triad:
                band.strings(at(0), deg(d, 1), 16 * s16, 0.75 if sad else 0.4, 0.6, 1500)
            if not sad:
                band.kick(at(0), 0.55)
                band.snare(at(8), 0.34, "rim")
                for k, d in enumerate(triad):
                    band.keys(at(0) + 0.02 * k, deg(d, 1), 9 * s16, 0.6)
            spots = ((0, 5), (5, 3), (8, 3), (11, 5)) if bar % 2 == 0 else ((0, 9), (10, 5))
            for i, (s, n) in enumerate(spots):
                play = band.flute if sad or bar % 4 < 2 else band.sitar
                play(at(s), deg(line[i], 2 if play is band.flute else 1) , n * s16 * 1.05, 1.0, float(rng.choice([-2, -1, 1])))
        elif style == "bhangra":
            for s, side in ((0, "low"), (2, "hi"), (3, "hi"), (5, "low"), (6, "hi"), (8, "low"), (10, "hi"), (11, "hi"), (13, "low"), (14, "hi"), (15, "hi")):
                band.dhol(at(s) + (0.018 if s % 2 else 0), side, 1.0 if side == "low" else 0.72)
            for s in (4, 12):
                band.snare(at(s), 0.7, "clap")
            for i, s in enumerate((0, 2, 3, 5, 6, 8, 11, 14)):
                band.sitar(at(s), deg(line[i], 2), 0.42, 1.25, 1.0)
            band.sub(at(0), deg(ch, -1), 6 * s16, 0.8)
            band.sub(at(8), deg(ch, -1), 5 * s16, 0.7)
        elif style == "bollywood_anthem":
            for s, g in ((0, 1.1), (6, 0.7), (8, 0.95), (14, 0.7)):
                band.kick(at(s), g, 46, 6)
            for s in (2, 3, 4, 7, 10, 11, 12, 15):
                band.dhol(at(s), "hi", 0.55)
            band.snare(at(12), 0.9, "clap")
            for d in triad:
                band.strings(at(0), deg(d, 1), 16 * s16, 1.15, 0.12, 2600)
            for i in range(8):
                band.strings(at(2 * i), deg(triad[i % 3], 2), 1.7 * s16, 1.15, 0.008, 3800)
            for i, (s, n) in enumerate(((0, 6), (6, 2), (8, 4), (12, 4))):
                band.strings(at(s), deg(line[i], 2), n * s16, 1.7, 0.04, 4800)
            band.sub(at(0), deg(ch, -1), 14 * s16, 0.8)
        elif style == "cinematic":
            for i in range(8):
                band.pluck(at(2 * i), deg((triad + (ch + 7, ch + 4, ch + 9, ch + 7, ch + 4))[i], 1), 2.4, 1.0, 0.75, 0.65)
            for d in triad:
                band.strings(at(0), deg(d, 1), 16 * s16 + 0.3, 0.75 + 0.1 * min(bar, 6), 0.8, 1700)
            if bar >= 1:
                for i, (s, n) in enumerate(((0, 8), (8, 4), (12, 4))):
                    band.pluck(at(s), deg(line[i], 3), 2.6, 0.75, 0.7, 0.9)
            band.sub(at(0), deg(ch, -1), 15 * s16, 0.7, drive=1.05)
        elif style == "uplift":
            for s in (0, 4, 8, 12):
                band.kick(at(s), 0.8)
                band.hat(at(s + 2), 0.75, True)
            for s in (4, 12):
                band.snare(at(s), 0.8, "clap")
            for s in (0, 3, 6, 10, 13):
                for d in triad:
                    band.pluck(at(s), deg(d, 1), 0.9, 0.85, 1.0, 0.4)
            for i, s in enumerate((0, 2, 4, 6, 8, 10, 12, 14)):
                band.bell(at(s), deg(line[i], 2), 0.8, 0.62)
            band.sub(at(0), deg(ch, -1), 7 * s16, 0.85)
            band.sub(at(8), deg(ch, -1), 7 * s16, 0.85)
        elif style == "comedy":
            for s, d in ((0, 0), (4, 4), (8, 0), (12, 4)):
                band.reese(at(s), deg(ch + d, 0) - 12 * (d == 4), 1.8 * s16, 0.85, 420)
                for q in triad:
                    band.pluck(at(s + 2), deg(q, 1), 0.2, 0.9, 1.1, 0.12)
            for i, s in enumerate((0, 2, 3, 4, 8, 10, 11, 12)):
                band.pluck(at(s), deg(line[i], 2), 0.3, 1.75, 1.2, 0.18)
            for s in (4, 12) + ((13, 14, 15) if fill else ()):
                band.snare(at(s), 0.6, "rim")
        elif style == "investigate":
            for s in range(0, 16, 2):
                band.reese(at(s), deg(ch, 0 if root < 43 else -1), 1.2 * s16, 0.75 if s % 4 else 1, 480)
                band.hat(at(s), 0.5)
            for s in (0, 8):
                band.kick(at(s), 0.65, 44, 6)
            band.snare(at(12), 0.5, "rim")
            for d in triad[:2]:
                band.strings(at(0), deg(d, 1), 16 * s16, 1.0, 0.7, 1300)
            for i, s in enumerate((0, 6, 12) if bar % 2 == 0 else (4, 10)):
                band.bell(at(s), deg(line[i], 2), 1.4, 0.65)
    out = band.finish(
        room=0.5 if style in ("phonk", "comedy", "uk_grime") else 0.9,
        pump=0.45 if style in ("phonk", "uplift") else 0.25,
    )
    if style in ("lofi", "hindi_lofi"):
        # Gentle top roll-off and sparse vinyl ticks.
        out = signal.sosfilt(signal.butter(1, 5200, fs=RATE, output="sos"), out)
        ticks = rng.random(len(out)) < 5 / RATE
        out = out + 0.03 * signal.lfilter([1], [1, -0.72], ticks * rng.normal(size=len(out)))
    return out
