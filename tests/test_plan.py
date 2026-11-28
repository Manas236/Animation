import unittest
from engine.jobs import create,folder
from engine.plan import plan,validate
from engine.providers import generate

class Planning(unittest.TestCase):
    def test_unknown(self):
        with self.assertRaises(ValueError): plan('topic','unknown thing',1)
    def test_schema(self):
        p=plan('auto','',5)
        p['beats'][0]['action']='import os'
        with self.assertRaises(ValueError): validate(p)
    def test_paths(self):
        with self.assertRaises(ValueError): folder('../escape')
    def test_budget(self):
        with self.assertRaises(ValueError): create('script','word '*150)
    def test_cloud_opt_in(self):
        with self.assertRaises(ValueError): generate({'provider':'gemini'})
