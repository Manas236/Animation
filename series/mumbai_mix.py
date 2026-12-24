"""Edit the two narration takes, sound effects and score for the Mumbai episode."""

import argparse
import subprocess
import wave
from pathlib import Path

import numpy as np
from .mumbai import FRAMES, FPS

HZ = 48000


def read(file):
    with wave.open(str(file)) as f:
        if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (HZ, 2, 2):
            raise ValueError("Use stereo 48 kHz 16-bit WAV files")
        return (
            np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").reshape(-1, 2)
            / 32768
        )


def mix(one, two, score, fx, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    result = np.zeros((round(FRAMES / FPS * HZ), 2))

    def place(src, start, stop, at, db):
        sample = src[round(start * HZ) : round(stop * HZ)].copy()
        i = round(at * HZ)
        if len(sample) < round((stop - start) * HZ) - 1:
            raise ValueError("Recording too short")
        ramp = np.linspace(0, 1, 480)[:, None]
        sample[:480] *= ramp
        sample[-480:] *= ramp[::-1]
        rms = np.sqrt(np.mean(sample**2))
        if not rms:
            raise ValueError("Silent clip")
        result[i : i + len(sample)] += sample * 10 ** (db / 20) / rms

    # Take, in, out, timeline start. Cuts fall in pauses.
    for src, start, stop, at in [
        (one, 0, 3.33, 0),
        # Reuse the clean first "teen" for the decimal.
        (two, 3.8, 4.54, 3.31),
        (two, 3.95, 4.21, 4.06),
        (two, 4.80, 5.56, 4.30),
        (one, 5.18, 7.25, 5.10),
        (one, 7.28, 9.48, 7.25),
        (one, 9.48, 11.47, 9.45),
        (two, 12.24, 13.75, 11.42),
        (two, 13.9, 15.35, 12.87),
        (one, 13.98, 16.15, 14.1),
        (one, 16.17, 19.03, 16.21),
        (two, 20.32, 22.2, 19.07),
        (two, 22.38, 24.18, 21.17),
        (two, 24.66, 26.95, 23.85),
        (two, 26.96, 28.8, 26.44),
    ]:
        place(src, start, stop, at, -23)
    place(score, 0, 28.8, 0, -35)
    for start, stop, at in [(0, 1, 0.1), (1.03, 1.76, 5.31), (3, 4.6, 19.12)]:
        place(fx, start, stop, at, -34)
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
            "highpass=f=65,acompressor=threshold=0.12:ratio=2.5:attack=4:release=100:makeup=2.1,alimiter=limit=0.78:level=false:latency=true",
            "-ar",
            str(HZ),
            str(out),
        ],
        input=result.astype("<f4").tobytes(),
        check=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("take1", "take2", "score", "fx", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    mix(*(read(p) for p in [args.take1, args.take2, args.score, args.fx]), args.output)
