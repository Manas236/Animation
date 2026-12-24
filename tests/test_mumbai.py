"""Tests for the short-form documentary path, no speech model required."""

import unittest
from importlib.util import find_spec


@unittest.skipUnless(find_spec("skia"), "Install the series extra for Skia")
class MumbaiTests(unittest.TestCase):
    def test_numbers_and_cuts(self):
        from series.mumbai import AREA, CAPTIONS, FPS, FRAMES, RATE, SALARY, SHOTS, YEARS

        self.assertLess(FRAMES, FPS * 30)
        self.assertEqual(round(SALARY / RATE, 1), 3.3)
        self.assertEqual(round(RATE * AREA / 1e7, 2), 1.49)
        self.assertEqual(round(YEARS), 25)
        for cues in (CAPTIONS, SHOTS):
            starts = [t for t, _ in cues]
            self.assertEqual(starts[0], 0)
            self.assertLess(starts[-1], FRAMES / FPS)
            self.assertEqual(starts, sorted(set(starts)))

    def test_motion_and_canvas_reset(self):
        import skia
        from series.mumbai import SHOTS, frame

        surface = skia.Surface(180, 320)
        for start, shot in SHOTS:
            with self.subTest(shot=shot.__name__):
                first = frame(surface, start).tobytes()
                self.assertNotEqual(first, frame(surface, start + 1.5).tobytes())
                self.assertEqual(first, frame(surface, start).tobytes())

    def test_documentary_timing_and_motion(self):
        import skia
        from series.documentary import FPS, FRAMES, SHOTS, TIMES, frame

        for seq in (SHOTS, TIMES):
            starts = [t for t, _ in seq]
            self.assertEqual(starts, sorted(set(starts)))
            self.assertEqual(starts[0], 0)
            self.assertLess(starts[-1], FRAMES / FPS)

        surface = skia.Surface(180, 320)
        for start, shot in SHOTS:
            with self.subTest(shot=shot.__name__):
                first = frame(surface, start).tobytes()
                self.assertNotEqual(first, frame(surface, start + 1.4).tobytes())
                self.assertEqual(first, frame(surface, start).tobytes())

    def test_documentary_plates(self):
        from series.documentary import plate

        for name in ("city", "work", "home"):
            left, right = (plate(name, n) for n in range(2))
            self.assertGreater(left.height(), left.width())
            self.assertNotEqual(left.tobytes(), right.tobytes())
