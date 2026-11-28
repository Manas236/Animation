"""Orthographic cut-paper/ink projections of the same compound native props."""
import json
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter

@lru_cache(maxsize=1)
def registry():
    return json.loads(Path(__file__).with_name('props.json').read_text())['assets']

def illustrate(asset,n,accent,ink,style):
    parts=registry().get(asset)
    if not parts:return None
    tile=Image.new('RGBA',(n+4,n+4))
    d=ImageDraw.Draw(tile)
    colors={'accent':accent,'muted':'#47777a','gold':'#d5a451','leaf':'#588057','ink':ink,'glass':'#80b5b7'}
    for kind,(x,y,z),(w,depth,h),role in sorted(parts,key=lambda v:-v[1][1]):
        u=n*(.5+.32*x+.09*y);v=n*(.55-.32*z-.08*y)
        box=(u-w*n*.32,v-h*n*.32,u+w*n*.32,v+h*n*.32)
        color=colors[role]
        if kind=='cube':d.rounded_rectangle(box,radius=max(1,n//22),fill=color)
        elif kind=='cone':d.polygon([(u,box[1]),(box[2],box[3]),(box[0],box[3])],fill=color)
        else:d.ellipse(box,fill=color)
    return tile
