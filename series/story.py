"""Read bounded, declarative episode files. No script execution or media URLs."""

import json
import math
import re
import wave

PEOPLE = {"ravi": "r", "nico": "n", "mum": "m", "asha": "a", "dada": "d", "boss": "b"}
MOODS = "happy tired worry angry smug shock relief gentle curious sad brave".split()
SHOTS = {
    "gym": set(
        "feed watch swipe rush focus power rack shoe rope lift sprint press start".split()
    ),
    "market": {"bell", "solo", "pair", "run", "cart"},
    "home": {"window", "bell", "table", "solo", "serve", "split"},
}
# Mix-and-match sets. Any act, light and pet works with any of these shots.
WORLD = ("street", "office", "school", "bedroom", "train", "terrace")
WORLD_SHOTS = {"wide", "stand", "walk", "run", "sit", "close", "pair"}
SHOTS.update({p: WORLD_SHOTS | ({"sleep"} if p == "bedroom" else set()) for p in WORLD})
ACTS = (
    "idle wave point phone call read umbrella coffee eat think cheer facepalm shrug "
    "clap namaste bag box torch stretch dance type write trophy"
).split()
CHOICES = {
    "act": ACTS,
    "act2": ACTS,
    "light": ("day", "sunset", "night"),
    "weather": ("rain", "wind"),
    "pet": ("cat", "dog"),
}
PROPS = {
    "solo": {"jar", "crumbs", "coin", "bread"},
    "pair": {"jar", "cookies", "coin"},
    "table": {"share", "touch", "halves"},
    "run": {"crate"},
}
SOUNDS = "chime swish ding double drop rain plate resonate tear slide last resolve steps coin wheels tap tick wind stop slam metal plant skip steel go".split()
FIELDS = (
    "shot place speaker line pause actor left right mood other prop move sound "
    "act act2 light weather pet".split()
)


def number(value, lo, hi):
    return type(value) in (int, float) and lo <= value <= hi


def validate(data):
    if not isinstance(data, dict) or set(data) - {"music"} != {
        "scenes",
        "title",
        "cast",
    }:
        raise ValueError("An episode needs title, cast and scenes")
    if "music" in data:
        from .beats import STYLES

        if data["music"] != "none" and data["music"] not in STYLES:
            raise ValueError("Unknown music style")
    if not isinstance(data["title"], str) or not 1 <= len(data["title"]) <= 90:
        raise ValueError("Give the episode a short title")
    cast = data["cast"]
    if not isinstance(cast, dict) or set(cast) - {"narrator", *PEOPLE}:
        raise ValueError("Unknown cast")
    for name, v in cast.items():
        if not (
            isinstance(v, list)
            and len(v) == 2
            and isinstance(v[0], str)
            and re.fullmatch("[ab][mf]_[a-z0-9]+", v[0])
            and number(v[1], 0.75, 1.4)
        ):
            raise ValueError(f"Invalid voice or speed for {name}")
    if not isinstance(data["scenes"], list) or not 1 <= len(data["scenes"]) <= 48:
        raise ValueError("Use 1 to 48 shots")
    for i, b in enumerate(data["scenes"], 1):

        def require(ok, why, index=i):
            if not ok:
                raise ValueError(f"Shot {index} — {why}")

        require(isinstance(b, dict) and not set(b) - set(FIELDS), "unknown field")
        require(
            all(isinstance(v, str) for k, v in b.items() if k != "pause"),
            "invalid field",
        )
        shot = b.get("shot")
        require(shot in SHOTS.get(b.get("place"), ()), "unsupported shot or place")
        keys = (
            ["left", "right"]
            if shot in ("table", "pair")
            else ["actor"]
            if shot
            in (
                "solo",
                "run",
                "cart",
                "feed",
                "swipe",
                "focus",
                "power",
                "rack",
                "rope",
                "lift",
                "sprint",
                "press",
                "stand",
                "walk",
                "sit",
                "close",
                "sleep",
            )
            else []
        )
        require(
            all(b.get(k) in PEOPLE for k in keys)
            and len(set(b[k] for k in keys)) == len(keys),
            "check cast positions",
        )
        require(
            all(k in keys for k in ("actor", "left", "right") if k in b),
            "unexpected character",
        )
        require(
            b.get("move", "in") in ("in", "out", "punch", "still"),
            "invalid camera move",
        )
        world = b["place"] in WORLD
        require(
            "prop" not in b or (not world and b["prop"] in PROPS.get(shot, ())),
            "invalid prop",
        )
        for k, allowed in CHOICES.items():
            require(k not in b or (world and b[k] in allowed), f"invalid {k}")
        require("act2" not in b or shot == "pair", "act2 needs a pair")
        require(
            "act" not in b or shot not in ("wide", "sleep"), "this shot has no action"
        )
        require(
            "weather" not in b or b["place"] in ("street", "terrace"),
            "weather needs an outdoor place",
        )
        require("sound" not in b or b["sound"] in SOUNDS, "unknown effect")
        require(
            all(b.get(k, "happy") in MOODS for k in ["mood", "other"]),
            "unknown expression",
        )
        line = b.get("line", "")
        require(len(line) <= 200 and all(x.isprintable() for x in line), "invalid line")
        if line:
            speaker = b.get("speaker", "narrator")
            require(
                speaker in cast
                and (speaker == "narrator" or speaker in [b[k] for k in keys]),
                "invalid speaker",
            )
            require(
                all(0 < len(p.replace("*", "").strip()) <= 24 for p in line.split("|")),
                "split long captions with |",
            )
        require(number(b.get("pause", 0.12), 0 if line else 0.25, 6), "invalid pause")
    return data


def read(path):
    if path.stat().st_size > 65536:
        raise ValueError("Episode exceeds 64 KiB")
    return validate(json.loads(path.read_text(encoding="utf8")))


def voice_track(data, d, model, tick=lambda i: None):
    from engine.kokoro_voice import speak

    cues = []
    clock = 0
    for i, scene in enumerate(validate(data)["scenes"]):
        tick(i)
        line = scene.get("line", "").replace("*", "").replace("|", " ")
        sec = 0
        take = None
        if line:
            voice, speed = data["cast"][scene.get("speaker", "narrator")]
            take = speak(line, d / f"{i}.wav", model, voice, speed)
            with wave.open(str(d / f"{i}.wav")) as f:
                sec = f.getnframes() / f.getframerate()
        n = math.ceil((sec + scene.get("pause", 0.12)) * 30)
        if clock + n > 5400:
            raise ValueError("Episode exceeds three minutes")
        cues.append(dict(scene=scene, start=clock, frames=n, seconds=sec, voice=take))
        clock += n
    (d / "cues.json").write_text(json.dumps(cues, indent=2), encoding="utf8")
    return cues
