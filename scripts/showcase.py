"""Render one video that plays every music style over the drawing library.

python -m scripts.showcase OUTPUT_FOLDER [seed]
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy import signal

from series.beats import RATE, STYLES, make
from series.render import mux_and_check, picture
from series.score import write

SHOTS = {
    "phonk": dict(place="gym", shot="lift", actor="ravi", mood="angry"),
    "uk_drill": dict(place="street", shot="walk", actor="nico", act="phone", mood="smug", light="night", weather="rain"),
    "uk_grime": dict(place="train", shot="stand", actor="nico", act="dance", mood="angry", light="night"),
    "trap": dict(place="terrace", shot="stand", actor="ravi", act="trophy", mood="smug", light="night"),
    "boombap": dict(place="street", shot="sit", actor="dada", act="read", mood="smug", light="sunset", pet="dog"),
    "lofi": dict(place="bedroom", shot="sit", actor="asha", act="write", mood="gentle", light="night", pet="cat"),
    "hindi_lofi": dict(place="terrace", shot="stand", actor="mum", act="coffee", mood="gentle", light="sunset", pet="cat"),
    "sad_hindi": dict(place="train", shot="sit", actor="ravi", act="think", mood="sad", light="sunset"),
    "bhangra": dict(place="street", shot="pair", left="nico", right="dada", act="dance", act2="dance", mood="happy", light="day"),
    "bollywood_anthem": dict(place="street", shot="run", actor="ravi", mood="brave", light="sunset", weather="wind"),
    "cinematic": dict(place="street", shot="stand", actor="asha", act="umbrella", mood="sad", light="night", weather="rain", pet="cat"),
    "uplift": dict(place="school", shot="stand", actor="asha", act="cheer", mood="happy", light="day"),
    "comedy": dict(place="office", shot="pair", left="boss", right="ravi", act="point", act2="shrug", mood="angry", other="worry", light="day"),
    "investigate": dict(place="office", shot="sit", actor="boss", act="type", mood="curious", light="night"),
}


def main(folder, seed=3, frames=150, width=1080):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    cues, parts = [], []
    for i, style in enumerate(STYLES):
        name = style.replace("_", " ").replace("uk", "UK").capitalize()
        name = name.replace("Uk", "UK")
        scene = dict(SHOTS[style], line=f"*{i + 1}. {name}*", move="in")
        cues.append(dict(scene=scene, start=i * frames, frames=frames, seconds=frames / 30, voice=None))
        y = make(style, frames / 30, seed)
        x = np.arange(len(y)) / RATE
        parts.append(y * np.minimum(1, x * 90) * np.minimum(1, (x[-1] - x) * 7))
    (folder / "cues.json").write_text(json.dumps(cues))
    mix = np.concatenate(parts)
    # A phone-friendly level without flattening the drums.
    mix = signal.sosfilt(signal.butter(1, 40, "highpass", fs=RATE, output="sos"), mix)
    write(folder / "mix.wav", 0.93 * np.tanh(1.5 * mix))
    picture(folder, cues, width)
    mux_and_check(folder, frames * len(cues), width)


if __name__ == "__main__":
    main(sys.argv[1], *(int(v) for v in sys.argv[2:3]))
