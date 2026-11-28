import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
import urllib.error
from engine import jobs
from engine.plan import validate,plan
from engine.providers import generate
from engine.draw import frame
from engine.quality import measure

class Quality(unittest.TestCase):
    def test_invalid_video(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'bad.mp4'
            p.write_text('broken')
            with self.assertRaises(subprocess.CalledProcessError): jobs.qc(p,90,360,False)
    def test_invalid_schema(self):
        for bad in (None,{},dict(topic='test',version=1,beats=[{}]*6)):
            with self.assertRaises(ValueError): validate(bad)
    def test_new_script(self):
        s=Path('examples/scripts/sediment.txt').read_text()
        p=plan('script',s,1)
        self.assertEqual(' '.join(b['text'] for b in p['beats']),s.strip())
    def test_models(self):
        r=dict(provider='ollama',mode='topic',value='orbit',duration=35,seed=3)
        for err in (TimeoutError(),urllib.error.HTTPError('http://localhost',429,'quota',{},None)):
            opener=MagicMock()
            opener.open.side_effect=err
            with patch.dict('os.environ',{'OLLAMA_MODEL':'sample'}),patch('urllib.request.build_opener',return_value=opener),patch('time.sleep'),self.assertRaises(RuntimeError):
                generate(r)
            self.assertEqual(opener.open.call_count,2)
    def test_style_route(self):
        p=plan('topic','interest',1)['beats'][2]
        self.assertNotEqual(frame(p,'paper_cutout',.1,Path('.'),360).tobytes(),frame(p,'flat_2d',.1,Path('.'),360).tobytes())
    def test_cancel_state(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(jobs,'ROOT',Path(temp)):
            d=jobs.create()
            (d/'cancel').touch()
            jobs.work(d)
            self.assertEqual(jobs.read(d/'state.json')['stage'],'cancelled')

    def test_seeded_auto_example(self):
        a=plan('auto','',1)
        self.assertEqual(a,plan('auto','',1))
        self.assertEqual(a['beats'][0]['values'][:2],[200,210])
