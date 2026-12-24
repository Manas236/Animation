"""Long-form documentary checks, without model or network dependencies."""

from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec("skia"), "Requires the series extra")
class DocumentaryTests(unittest.TestCase):
    def test_market_example_and_budget(self):
        from series import access as d

        self.assertEqual(d.PRICE, 7474000)
        self.assertEqual(d.EMI, 69000)
        self.assertEqual(d.BALANCE, 31000)
        self.assertEqual(d.INCOME, d.EMI + d.BALANCE)
        self.assertEqual(d.DAILY, 140)
        self.assertEqual(d.FRAMES, 3240)

    def test_cue_bounds(self):
        from series.access import SHOTS, CAPS, DURATION
        from series.access_mix import CUTS
        from series.access_titles import subtitles

        for cues in [SHOTS, CAPS]:
            starts = [t for t, _ in cues]
            self.assertEqual(starts, sorted(set(starts)))
            self.assertEqual(starts[0], 0)
            self.assertLess(starts[-1], DURATION)
        for chapter in CUTS:
            for start, end, at, _ in chapter:
                self.assertLess(start, end)
                self.assertGreaterEqual(at, 0)
                self.assertLessEqual(at + end - start, DURATION + 0.00001)
        self.assertEqual(subtitles().count("-->"), sum(bool(s) for _, s in CAPS))
        self.assertIn("00:01:48,000", subtitles())

    def test_all_shots_and_covers(self):
        import skia
        from series.access import SHOTS, frame
        from series.access_titles import cover, COVERS

        surf = skia.Surface(180, 320)
        for start, fn in SHOTS:
            with self.subTest(shot=fn.__name__):
                first = frame(surf, start).tobytes()
                self.assertNotEqual(first, frame(surf, start + 1.1).tobytes())
                self.assertEqual(first, frame(surf, start).tobytes())
        for i in range(len(COVERS)):
            pic = cover(i)
            self.assertEqual((pic.width(), pic.height()), (1080, 1920))
