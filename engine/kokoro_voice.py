"""Optional CPU narration. Only load explicitly configured local models."""

import functools
import wave
from pathlib import Path


@functools.lru_cache(maxsize=1)
def _load(directory):
    from kokoro_onnx import Kokoro

    return Kokoro(
        str(directory / "kokoro-v1.0.int8.onnx"), str(directory / "voices-v1.0.bin")
    )


def speak(text, path, directory, voice="am_michael", speed=1.1):
    import numpy as np

    if not 0.75 <= speed <= 1.4:
        raise ValueError("Narration speed must be between 0.75 and 1.4")
    engine = _load(Path(directory).resolve(strict=True))
    if voice not in engine.voices or not voice.startswith(("am_", "af_", "bm_", "bf_")):
        raise ValueError("Select a valid English Kokoro voice")
    samples, rate = engine.create(
        text,
        voice=voice,
        speed=speed,
        lang="en-gb" if voice.startswith("b") else "en-us",
    )
    active = np.flatnonzero(np.abs(samples) > 0.009)
    if not len(active):
        raise ValueError("Empty Kokoro utterance")
    samples = samples[max(0, active[0] - rate // 25) : active[-1] + rate // 12]
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", ""))
        out.writeframes((np.clip(samples, -1, 1) * 32000).astype("<i2").tobytes())
    return "kokoro/" + voice
