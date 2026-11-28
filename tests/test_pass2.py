import copy
import unittest
from engine.stage import actor
from engine.inspection import check_stage
from engine.ai_director import compile_intents
from engine.review import review

class PassTwo(unittest.TestCase):
    def test_invalid_transform(self):
        stage=dict(actors=[actor('x','sphere',[0,0,0],[1]*3,'ink',[dict(t=.7,at=[float('nan'),0,0])])])
        with self.assertRaises(ValueError):check_stage(stage)
    def test_unsupported_model(self):
        beat=dict(text='One item moves toward another.',goal='See the material move.',asset='cart',relation='unsupported',labels=['Before','After'])
        raw=dict(topic='Transport',beats=[copy.deepcopy(beat) for _ in range(6)])
        with self.assertRaisesRegex(ValueError,'No supported'):compile_intents(raw)
        for b in raw['beats']:b['relation']='transfer'
        plan=compile_intents(raw)
        self.assertEqual(len(review(plan)),6)
