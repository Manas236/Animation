"""Generate line takes and a source-timed shot list."""

import json
import wave
from pathlib import Path

from engine.kokoro_voice import speak


def record(script, directory, model, voice, speed):
    directory.mkdir(exist_ok=True, parents=True)
    clock = 0
    cues = []
    for index, (tag, line, pause) in enumerate(
        json.loads(script.read_text(encoding="utf8"))
    ):
        filename = directory / f"{index}.wav"
        name = speak(line, filename, model, voice, speed)
        with wave.open(str(filename)) as f:
            seconds = f.getnframes() / f.getframerate()
        frames = round((seconds + pause) * 30)
        cues.append(
            dict(
                shot=tag,
                line=line,
                start=clock,
                frames=frames,
                seconds=seconds,
                file=filename.name,
                voice=name,
            )
        )
        print(tag, round(clock / 30, 2), round(seconds, 2), frames, flush=True)
        clock += frames
    (directory / "cues.json").write_text(json.dumps(cues, indent=2), encoding="utf8")
    print(clock, clock / 30)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    for arg in ("script", "directory", "model"):
        p.add_argument(arg, type=Path)
    p.add_argument("--voice", default="am_michael")
    p.add_argument("--speed", type=float, default=1.1)
    record(**vars(p.parse_args()))
