"""Unit tests use no models or network. Extra frame tests run with the series extra."""

import hashlib
import json
import os
import tempfile
import unittest
import wave
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from engine import jobs, sound
from scripts.install_kokoro import verify
from series.story import SHOTS, read, validate, voice_track

ROOT = Path(__file__).resolve().parents[1]


def example():
    return read(ROOT / "episodes" / "next-fifteen.json")


class EpisodeTests(unittest.TestCase):
    def test_example_scripts(self):
        for f in (ROOT / "episodes").glob("*.json"):
            self.assertTrue(read(f)["scenes"])
        self.assertEqual(len(example()["scenes"]), 13)
        self.assertEqual(set(example()["cast"]), {"narrator"})

    def test_invalid_actions_are_rejected(self):
        for fields in [
            {"shot": "../foo"},
            {"actor": "unknown"},
            {"speaker": "nico"},
            {"pause": -1},
            {"line": "abc||xyz"},
            {"sound": "nope"},
            {"move": "none"},
            {"path": "file.txt"},
            {"pause": float("nan")},
            {"mood": "surprised"},
            {"prop": "jar"},
        ]:
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                data = example()
                data["scenes"][0].update(fields)
                validate(data)

    def test_script_limits(self):
        for k, v in [
            ("scenes", []),
            ("scenes", example()["scenes"] * 4),
            ("cast", {"narrator": ["am_michael", 1.8]}),
            ("cast", {"narrator": ["../file", 1.1]}),
        ]:
            with self.assertRaises(ValueError):
                validate({**example(), k: v})

    def test_validation_before_job(self):
        with (
            tempfile.TemporaryDirectory() as temp,
            patch.object(jobs, "ROOT", Path(temp)),
        ):
            with self.assertRaises(ValueError):
                jobs.create_episode({}, False)
            self.assertFalse(list(Path(temp).iterdir()))
            d = jobs.create_episode(example(), True)
            self.assertEqual(jobs.read(d / "request.json")["episode"], example())
            self.assertTrue(jobs.read(d / "request.json")["preview"])
            (d / "cancel").touch()
            jobs.work(d)
            self.assertEqual(jobs.read(d / "state.json")["stage"], "cancelled")

    def test_measured_voice_and_pause(self):
        def record(text, path, *args):
            self.assertEqual(text, "Your phone never asks you for an hour.")
            with wave.open(str(path), "wb") as f:
                f.setparams((1, 2, 24000, 0, "NONE", ""))
                f.writeframes(bytes(48000))
            return "fake"

        data = example()
        data["scenes"] = data["scenes"][:1] + [
            dict(shot="watch", place="gym", pause=0.5)
        ]
        with (
            tempfile.TemporaryDirectory() as temp,
            patch("engine.kokoro_voice.speak", record),
        ):
            cues = voice_track(data, Path(temp), None)
            self.assertEqual(
                [(v["start"], v["frames"]) for v in cues], [(0, 35), (35, 15)]
            )
            self.assertIsNone(cues[1]["voice"])

    def test_voice_opt_in(self):
        with (
            patch.dict(
                os.environ,
                {
                    "KOKORO_DIR": "speech",
                    "KOKORO_SPEED": "1.08",
                    "KOKORO_VOICE": "am_michael",
                },
            ),
            patch("engine.kokoro_voice.speak", return_value="ok") as speak,
        ):
            self.assertEqual(sound.synthesize("Hello", Path("."), 3, None), "ok")
            speak.assert_called_once_with(
                "Hello", Path("3.wav"), "speech", "am_michael", 1.08
            )

    def test_fallback_stays_local(self):
        with tempfile.TemporaryDirectory() as t, patch.dict(os.environ, {}, clear=True):
            self.assertEqual(
                sound.synthesize("Hello", Path(t), 0, lambda *args: None), "flite/slt"
            )

    def test_reject_wrong_digest(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "voices.bin"
            p.write_bytes(b"123")
            verify(p, 3, hashlib.sha256(b"123").hexdigest())
            with self.assertRaises(ValueError):
                verify(p, 3, "0" * 64)

    @unittest.skipUnless(
        find_spec("skia") and find_spec("numpy"), "optional cartoon renderer"
    )
    def test_shot_library(self):
        import skia as sk

        from series.market import CAPTIONS
        from series.stage import draw, sets

        original = json.loads((ROOT / "series" / "market.json").read_text())
        self.assertEqual(
            [CAPTIONS[tag].replace("|", " ") for tag, _, _ in original],
            [line for _, line, _ in original],
        )
        surface = sk.Surface(180, 320)
        backgrounds = sets(180, SHOTS)
        scenes = [
            b for p in (ROOT / "episodes").glob("*.json") for b in read(p)["scenes"]
        ]
        scenes.extend(
            [
                dict(shot="run", place="market", actor="nico", prop="crate"),
                dict(shot="cart", place="market", actor="ravi"),
            ]
        )
        self.assertEqual(
            {(b["place"], b["shot"]) for b in scenes},
            {(k, v) for k, names in SHOTS.items() for v in names},
        )
        for b in scenes:
            cue = dict(scene=b, start=0, seconds=0.5, frames=30)
            self.assertNotEqual(
                draw(surface, backgrounds, cue, 0, 0.1).tobytes(),
                draw(surface, backgrounds, cue, 18, 0.7).tobytes(),
                b,
            )
