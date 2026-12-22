"""Render verified 9:16 video and review files from a validated episode."""

import os
import subprocess
import time
from pathlib import Path

from engine.jobs import dump, qc
from engine.quality import measure

from .story import voice_track


def picture(d, cues, w, tick=lambda i: None):
    import skia as sk

    from .stage import draw, envelope, sets

    h = w * 16 // 9
    bg = sets(w, {cue["scene"]["place"] for cue in cues})
    surface = sk.Surface(w, h)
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
        f"{w}x{h}",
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
        str(d / "picture.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for k, cue in enumerate(cues):
            tick(k)
            n = cue["frames"]
            jaw = envelope(d / f"{k}.wav", n) if cue["voice"] else [0] * n
            for i in range(n):
                frame = draw(surface, bg, cue, i, jaw[i])
                proc.stdin.write(
                    frame.tobytes()
                    if frame.colorType() == sk.kBGRA_8888_ColorType
                    else frame.toarray(colorType=sk.kBGRA_8888_ColorType).tobytes()
                )
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Video encoder failed")


def finish(d, cues, w, tick=lambda *a: None):
    from .score import soundtrack

    tick("composing")
    soundtrack(d, series=True)
    dest = d / "final.tmp.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(d / "picture.mp4"),
            "-i",
            str(d / "mix.wav"),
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
            str(dest),
        ],
        check=True,
    )
    tick("validating")
    n = sum(c["frames"] for c in cues)
    dump(d / "ffprobe.json", qc(dest, n, w, True))
    dump(d / "quality.json", measure(dest, True))
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(dest),
            "-vf",
            f"fps={180 / n},scale=180:320,tile=3x2",
            "-frames:v",
            "1",
            str(d / "sheet.jpg"),
        ],
        check=True,
    )
    tick("finishing")
    dest.replace(d / "video.mp4")


def produce(d, data, preview=False, tick=lambda *a: None):
    model = os.environ.get("KOKORO_DIR")
    if not model:
        raise ValueError("Set KOKORO_DIR to the verified Kokoro folder. See README.md.")
    start = time.monotonic()
    dump(d / "episode.json", data)
    (d / "script.txt").write_text(
        "\n".join(
            c.get("line", "").replace("*", "").replace("|", " ") for c in data["scenes"]
        ),
        encoding="utf8",
    )
    width = 360 if preview else 1080
    cues = voice_track(data, d, Path(model), lambda i: tick("recording", i))
    speech = time.monotonic()
    picture(d, cues, width, lambda i: tick("rendering", i))
    visuals = time.monotonic()
    finish(d, cues, width, tick)
    dump(
        d / "timings.json",
        dict(
            voice=speech - start,
            picture=visuals - speech,
            mix_and_checks=time.monotonic() - visuals,
            total=time.monotonic() - start,
        ),
    )
