import copy
import unittest
from pathlib import Path
from engine.scene_dsl import check
from engine.draw import frame

SCENE=dict(objects=[dict(id='cargo',shape='cube',at=[.2,.5],size=.12)],actions=[dict(target='cargo',type='translate',to=[.8,.5])],camera='push_in')
class DSL(unittest.TestCase):
    def test_render(self):
        b=dict(scene=check(SCENE),title='Transport',text='The cargo moves across the platform.',labels=['Origin','Destination'],action='custom')
        self.assertNotEqual(frame(b,'flat_2d',0,Path('.'),360).tobytes(),frame(b,'flat_2d',1,Path('.'),360).tobytes())
    def test_bad(self):
        for key,value in [('type','exec'),('target','../../x'),('to',[float('nan'),.4]),('end',0)]:
            s=copy.deepcopy(SCENE)
            s['actions'][0][key]=value
            with self.assertRaises(ValueError): check(s)
