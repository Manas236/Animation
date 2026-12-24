"""Edit chapter recordings on pause boundaries and mix the original score."""

from pathlib import Path
import argparse
import subprocess
import numpy as np
from .mumbai_mix import read, HZ
from .access import DURATION

# In, out, timeline position and average level in dB.
CUTS = [
    [(0, 9.18, 0, -22), (9.18, 14, 9.18, -22)],
    [(0, 9, 14, -22), (9, 19, 23, -22)],
    [
        (0, 1.46, 33, -22),
        (5.54, 11.62, 36.7, -22),
        (11.62, 16.49, 42.78, -22),
        (16.49, 20, 47.65, -22),
    ],
    [
        (0, 5.16, 51.21, -22),
        (5.16, 12.55, 56.37, -22),
        (12.72, 14.69, 64.02, -22),
        (19.21, 21, 69.12, -22),
    ],
    [
        (0, 3.97, 71, -22),
        (6, 7.55, 76.88, -22),
        (8.85, 10.47, 79.26, -22),
        (10.47, 15.34, 81.47, -22),
        (15.34, 21, 86.34, -22),
    ],
    [(0, 4.48, 92, -22), (4.48, 9.2, 96.48, -22), (9.2, 16, 101.2, -22)],
]


def mix(parts, score, fx, out):
    target = np.zeros((DURATION * HZ, 2))

    def lay(x, begin, end, at, level):
        clip = x[round(begin * HZ) : round(end * HZ)].copy()
        rms = np.mean(clip**2) ** 0.5
        if not rms or len(clip) < round((end - begin) * HZ) - 1:
            raise ValueError("Check input duration or silence")
        clip *= 10 ** (level / 20) / rms
        ramp = np.linspace(0, 1, 360)[:, None]
        clip[:360] *= ramp
        clip[-360:] *= ramp[::-1]
        i = round(at * HZ)
        target[i : i + len(clip)] += clip

    for file, cuts in zip(parts, CUTS, strict=True):
        x = read(file)
        for cut in cuts:
            lay(x, *cut)
    bed = read(score)
    gain = np.interp(
        np.arange(len(bed)) / HZ,
        [
            0,
            3,
            32,
            33.9,
            34.6,
            36.2,
            37,
            65.6,
            66,
            68.3,
            69,
            71,
            78,
            81,
            91,
            94,
            100,
            105,
            107.99,
        ],
        [
            1,
            0.8,
            0.85,
            0.86,
            1.6,
            1.6,
            0.9,
            0.83,
            1.5,
            1.5,
            0.75,
            0.85,
            0.92,
            0.7,
            0.75,
            1,
            0.86,
            0.82,
            0,
        ],
    )
    lay(bed * gain[:, None], 0, DURATION, 0, -33)
    effects = read(fx)
    for t in (9.7, 22.35, 33.94, 51.18, 82.4):
        lay(effects, 0, 0.82, t, -38)
    for t in (11.42, 56.17, 66.06, 97.42):
        lay(effects, 3, 4.7, t, -35)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "f32le",
            "-ar",
            str(HZ),
            "-ac",
            "2",
            "-i",
            "-",
            "-af",
            "highpass=f=65,acompressor=threshold=0.11:ratio=2.4:attack=4:release=135:makeup=1.93,alimiter=limit=0.77:level=false:latency=true",
            "-ar",
            str(HZ),
            out,
        ],
        input=target.astype("<f4").tobytes(),
        check=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapters", nargs=6, type=Path)
    for name in ("score", "effects", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    mix(args.chapters, args.score, args.effects, args.output)
