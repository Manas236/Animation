"""Bounded declarative scene compiler. Coordinates are local to the teaching panel."""
import math
import re
from PIL import Image,ImageColor,ImageDraw

SHAPES={'sphere','cube','cylinder','cone','arrow','line','label','grid','axes','polygon'}
ACTIONS={'appear','fade','translate','rotate','scale','highlight','follow_path','pulse'}
IDENTIFIER=re.compile(r'[a-z][a-z0-9_]{0,31}$')

def number(value,lo,hi):
    if type(value) not in (int,float) or not math.isfinite(value) or not lo<=value<=hi:
        raise ValueError(f'Scene value must be finite within {lo} to {hi}')
    return value
def point(v):
    if not isinstance(v,list) or len(v)!=2: raise ValueError('Expected point [x,y]')
    return [number(x,0,1) for x in v]
def visible(pos,size):
    if not size<=pos[0]<=1-size or not size<=pos[1]<=1-size:
        raise ValueError('Object exceeds the panel safe area. Move it inward or reduce its size.')
def check(scene):
    if not isinstance(scene,dict) or set(scene)-{'objects','actions','camera'}: raise ValueError('Invalid scene fields')
    objects,actions=scene.get('objects'),scene.get('actions',[])
    if not isinstance(objects,list) or not 1<=len(objects)<=40 or not isinstance(actions,list) or not 1<=len(actions)<=80: raise ValueError('Scene object/action budget exceeded or missing motion')
    ids={}
    for obj in objects:
        if not isinstance(obj,dict) or set(obj)-{'id','shape','at','size','text','points','ink'}: raise ValueError('Unknown object option')
        key=obj.get('id')
        if not isinstance(key,str) or not IDENTIFIER.fullmatch(key) or key in ids or obj.get('shape') not in SHAPES: raise ValueError('Invalid or duplicate object')
        size=number(obj.get('size'),.012,.2)
        visible(point(obj.get('at')),size)
        if obj.get('ink','accent') not in ('accent','ink','muted'): raise ValueError('Unknown colour role')
        if obj['shape']=='label' and (not isinstance(obj.get('text'),str) or not 1<=len(obj['text'])<=18): raise ValueError('Invalid label')
        if obj['shape']=='polygon':
            pts=obj.get('points')
            if not isinstance(pts,list) or not 3<=len(pts)<=12: raise ValueError('Polygon point budget exceeded')
            for pt in pts: point(pt)
        ids[key]=obj
    for a in actions:
        if not isinstance(a,dict) or set(a)-{'target','type','start','end','to','path'} or a.get('target') not in ids or a.get('type') not in ACTIONS: raise ValueError('Unknown motion or target')
        if number(a.get('start',0),0,1)>=number(a.get('end',1),0,1): raise ValueError('Empty motion interval')
        kind=a['type']
        if kind=='translate': visible(point(a.get('to')),ids[a['target']]['size'])
        if kind=='rotate': number(a.get('to'),-360,360)
        if kind=='scale': number(a.get('to'),.3,2)
        if kind=='follow_path':
            path=a.get('path')
            if not isinstance(path,list) or not 2<=len(path)<=12: raise ValueError('Invalid motion path')
            for pt in path: visible(point(pt),ids[a['target']]['size'])
    if scene.get('camera','fixed') not in ('fixed','push_in','pull_back'): raise ValueError('Unknown camera preset')
    return scene

def draw(canvas,scene,style,profile,progress,model,models,font,asset=None):
    bg,fg,accent,panel,_=profile
    scale=canvas.width/360
    width,height=round(284*scale),round(146*scale)
    layer=Image.new('RGBA',(width,height))
    p=progress
    for obj in scene['objects']:
        x,y=obj['at']
        radius=obj['size']*min(width,height)
        angle=0;opacity=1
        for act in scene['actions']:
            if act['target']!=obj['id']: continue
            t=max(0,min(1,(p-act.get('start',0))/(act.get('end',1)-act.get('start',0))))
            t=t*t*(3-2*t)
            kind=act['type']
            if kind=='translate':
                x+=(act['to'][0]-x)*t;y+=(act['to'][1]-y)*t
            elif kind=='follow_path':
                pts=act['path'];a=min(len(pts)-2,int(t*(len(pts)-1)));u=t*(len(pts)-1)-a
                x,y=[v+(w-v)*u for v,w in zip(pts[a],pts[a+1])]
            elif kind=='rotate': angle=act['to']*t
            elif kind=='scale': radius*=1+(act['to']-1)*t
            elif kind=='appear': opacity*=t
            elif kind=='fade': opacity*=1-t
            else: radius*=1+.22*math.sin(math.pi*t*(3 if kind=='pulse' else 1))**2
        n=max(6,round(radius*2))
        shape=obj['shape']
        color={'ink':fg,'accent':accent,'muted':'#889296'}[obj.get('ink','accent')]
        tile=Image.new('RGBA',(n+4,n+4));d=ImageDraw.Draw(tile)
        from .illustration import illustrate
        icon=illustrate(asset,n,accent,fg,style) if asset and obj['id']!='cargo' else None
        if icon is not None: tile=icon
        elif shape=='sphere' and style in ('clay_stopmotion','lowpoly_3d'):
            tile=model(str(models/f'{style}-{int(p*8)%8}.png')).resize(tile.size,Image.Resampling.LANCZOS)
        elif shape=='sphere': d.ellipse((1,1,n,n),fill=color)
        elif shape=='cube': d.rectangle((2,2,n,n),fill=color,outline=fg)
        elif shape=='cone': d.polygon([(n/2,1),(n,n),(1,n)],fill=color)
        elif shape=='cylinder':
            d.rectangle((1,n*.2,n,n*.8),fill=color)
            for top in (0,n*.6): d.ellipse((1,top,n,top+n*.4),fill=color,outline=fg)
        elif shape in ('line','arrow'):
            d.line((1,n/2,n,n/2),fill=color,width=max(2,n//9))
            if shape=='arrow': d.polygon([(n,n/2),(n*.66,n*.18),(n*.66,n*.82)],fill=color)
        elif shape=='polygon': d.polygon([(u*n,v*n) for u,v in obj['points']],fill=color)
        elif shape in ('grid','axes'):
            for f in ([0,.25,.5,.75,1] if shape=='grid' else [0]):
                d.line((f*n,1,f*n,n),fill=color,width=max(1,n//25))
                d.line((1,(1-f)*n,n,(1-f)*n),fill=color,width=max(1,n//25))
        elif shape=='label':
            face=font(max(10,round(12*scale)))
            tile=Image.new('RGBA',(math.ceil(face.getlength(obj['text']))+4,round(20*scale)))
            ImageDraw.Draw(tile).text((1,0),obj['text'],fill=color,font=face)
        if angle: tile=tile.rotate(angle,Image.Resampling.BICUBIC,expand=True)
        if opacity<1: tile.putalpha(tile.getchannel('A').point(lambda v: round(v*opacity)))
        offset=(round(x*width-tile.width/2),round(y*height-tile.height/2))
        if style=='paper_cutout':
            from PIL import ImageFilter
            shadow=Image.new('RGBA',tile.size,'#a79878');shadow.putalpha(tile.getchannel('A').filter(ImageFilter.GaussianBlur(max(1,scale*1.3))).point(lambda a:a*0.68))
            layer.alpha_composite(shadow,(offset[0]+2,offset[1]+3))
        layer.alpha_composite(tile,offset)
    zoom=1+.07*({'fixed':0,'push_in':p,'pull_back':1-p}[scene.get('camera','fixed')])
    if zoom>1:
        margin=(1-1/zoom)/2
        layer=layer.resize(layer.size,Image.Resampling.BICUBIC,box=(width*margin,height*margin,width*(1-margin),height*(1-margin)))
    canvas.paste(layer,(round(38*scale),round(211*scale)),layer)
