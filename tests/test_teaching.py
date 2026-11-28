import unittest
from engine.plan import plan
from engine.stage import compile_stage
class Relationships(unittest.TestCase):
    def test_unseen(self):
        text='Two carts move toward contact. One cart pushes the other. Their wheels rotate. The carts separate. The distance increases. Compare the final positions.'
        beats=plan('script',text,1)['beats']
        self.assertGreaterEqual(len({b['teaching']['relation'] for b in beats}),4)
        for b in beats:
            self.assertTrue(compile_stage(b)['actors'])
    def test_unsupported(self):
        with self.assertRaisesRegex(ValueError,'Beat'):
            plan('script','Two carts collide. Everything is beautiful. They separate. Wheels rotate. Distance increases. Compare the positions.',1)
