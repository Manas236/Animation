"""Mix original Sound recordings, retaining the pause between speakers."""

import argparse
import subprocess
from pathlib import Path

from .mumbai import FPS, FRAMES


def mix(voice, score, fx, dest):
    # Lift the softer second half and open space for the closing line.
    duration = FRAMES / FPS
    filters = (
        "[0:a]highpass=f=76,volume='if(lt(t,14.6),8,12)':eval=frame:precision=float,"
        "volume=0.39,acompressor=threshold=0.12:ratio=2.6:attack=3:release=140:makeup=1.72[v];"
        "[1:a]atempo=0.89,volume='if(between(t,12.8,15.2),0.55,1.4)':eval=frame,"
        "afade=t=out:st=27.65:d=1.1[m];"
        "[2:a]asplit=3[p][q][r];"
        "[p]atrim=0:1,asetpts=PTS-STARTPTS,adelay=320:all=1,volume=0.42[s1];"
        "[q]atrim=1.05:1.8,asetpts=PTS-STARTPTS,adelay=6630:all=1,volume=0.6[s2];"
        "[r]atrim=3:4.6,asetpts=PTS-STARTPTS,adelay=20500:all=1,volume=0.64[s3];"
        "[v][m][s1][s2][s3]amix=inputs=5:duration=first:normalize=0,"
        "alimiter=limit=0.78:level=false:latency=true[out]"
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            voice,
            "-i",
            score,
            "-i",
            fx,
            "-filter_complex",
            filters,
            "-map",
            "[out]",
            "-t",
            str(duration),
            "-ar",
            "48000",
            dest,
        ],
        check=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("voice", "score", "effects", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    mix(args.voice, args.score, args.effects, args.out)
