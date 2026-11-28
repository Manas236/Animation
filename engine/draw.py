"""Portrait diagram compositor, operating in a 360 by 640 design space."""
from functools import lru_cache
import math
from pathlib import Path
from .extensions import EXTENSIONS
from PIL import Image, ImageDraw, ImageFont

STYLES = {
    'clay_stopmotion': ('#ede1c8','#352f2b','#a54c32','#fdf5e6',10),
    'lowpoly_3d': ('#172d43','#f5efe1','#65d8c1','#233e54',30),
    'paper_cutout': ('#f3e6c9','#243b44','#ae4d37','#fff6da',12),
    'flat_2d': ('#f4f6ff','#15234a','#494fd9','#ffffff',30),
}

@lru_cache(maxsize=32)
def font(size):
    for name in ('DejaVuSans.ttf', 'arial.ttf'):
        try:
            return ImageFont.truetype(name,size)
        except OSError:
            continue
    raise RuntimeError("Install DejaVu Sans or Arial")

@lru_cache(maxsize=32)
def model(path):
    with Image.open(path) as im:
        return im.convert('RGBA')

def lines(text, size, width):
    rows = []
    for word in text.split():
        if font(size).getlength(word)>width:
            raise ValueError('Word exceeds caption safe area')
        if rows and font(size).getlength(rows[-1]+' '+word)<=width:
            rows[-1]+=' '+word
        else:
            rows.append(word)
    return rows

def frame(beat,style,progress,models,w):
    bg,fg,accent,panel,cadence=STYLES[style]
    s=w/360
    im=Image.new('RGB',(w,round(640*s)),bg)
    d=ImageDraw.Draw(im)
    def box(coords): return tuple(round(v*s) for v in coords)
    def txt(x,y,value,size,col=fg,anchor='la'):
        d.text(box((x,y)),value,font=font(round(size*s)),fill=col,anchor=anchor)
    title=lines(beat['title'],24,290)
    for i,line in enumerate(title): txt(30,56+i*30,line,24)
    p=min(1,progress)
    if cadence<30: p=int(p*cadence*4)/(cadence*4)
    d.rounded_rectangle(box((24,165,336,405)),radius=round(16*s),fill=panel)
    def token(x,y,r,k):
        if style in ('clay_stopmotion','lowpoly_3d'):
            tile=model(str(models/f'{style}-{int(p*8+k)%8}.png')).resize((round(2.7*r*s),)*2,Image.Resampling.LANCZOS)
            im.paste(tile,(round(x*s-tile.width/2),round(y*s-tile.height/2)),tile)
        elif style=='paper_cutout':
            pts=[(x+r*math.cos(a*.9),y+r*math.sin(a*.9)) for a in range(7)]
            for off,color in [(3,'#beae91'),(0,accent)]:
                d.polygon([box((a+off,b+off)) for a,b in pts],fill=color)
        else: d.ellipse(box((x-r,y-r,x+r,y+r)),fill=accent)
    kind=beat['action']
    phase=beat.get('phase',0)
    count=beat.get('phase_count',1)
    if kind in ('growth','spread','layers','branch'):
        p=(phase+p)/count
    if kind=='orbit':
        p=(phase+p)/max(1,min(count,3))
    if kind=='flow' and beat.get('reverse',False):
        p=1-p
    # Give motion a physical reference: a cut-paper shelf or a fine coordinate field.
    if style=='paper_cutout':
        d.polygon([box((24,340)),box((336,322)),box((336,400)),box((24,400))],fill='#eee0bf')
        d.line(box((27,343,332,325)),fill='#d2c29e',width=max(1,round(s)))
    elif style=='flat_2d':
        for xx in range(48,328,24):
            for yy in range(222,354,24):
                d.ellipse(box((xx,yy,xx+1.4,yy+1.4)),fill='#c4cbe0')
    a,b=beat['labels']
    txt(44,189,a,14)
    txt(315,367,b,14,anchor='ra')
    if kind=='custom':
        from .scene_dsl import draw
        draw(im,beat['scene'],style,STYLES[style],p,model,models,font,beat.get('teaching',{}).get('asset'))
    elif kind=='flow':
        for x in (68,180,292):
            d.rounded_rectangle(box((x-20,263,x+20,310)),radius=round(6*s),outline=fg,width=round(2*s))
        d.line(box((68,286,292,286)),fill=fg,width=round(2*s))
        stops=beat.get('stops',[])
        for position,label in zip((68,180,292),stops):
            txt(position,325,label,11,anchor='ma')
        token(68+224*p,286,12,0)
    elif kind in EXTENSIONS:
        EXTENSIONS[kind](d,box,token,p,accent,beat.get('values'))
    elif kind=='orbit':
        d.ellipse(box((79,230,281,334)),outline=fg,width=max(1,round(s)))
        token(180,282,20,0)
        token(180+101*math.cos(p*math.tau),282+52*math.sin(p*math.tau),12,1)
    elif kind=='spread':
        side=math.isqrt(beat.get('count',16))
        for k in range(side**2):
            disorder=max(0,1-p*1.7)
            row,col=divmod(k,side)
            x=180+(col-(side-1)/2)*(25+18*p)+(row%2-.5)*14*p
            y=281+(row-(side-1)/2)*(23+12*p)
            token(x+disorder*5*math.sin(17*p+k*2),y+disorder*5*math.cos(13*p+k*3),9,k)
    elif kind=='layers':
        for k in range(6):
            fill=min(1,max(0,p*6-k))
            if fill:
                y=344-k*19
                d.rounded_rectangle(box((60,y-17,60+236*fill,y)),radius=round(4*s),fill=accent if k%2 else fg)
        k=min(5,int(p*6))
        token(60+236*(p*6-k),315-k*19,7,k)
    elif kind=='branch':
        for depth in range(4):
            count_nodes=2**depth
            y=222+depth*34
            for k in range(count_nodes):
                x=49+(k+.5)*262/count_nodes
                if depth:
                    parent=49+(k//2+.5)*262/(count_nodes/2)
                    t=min(1,max(0,p*3-depth+1))
                    if t<=0: continue
                    x=parent+(x-parent)*t
                    d.line(box((parent,y-34,x,y-34+34*t)),fill=fg,width=round(2*s))
                    token(x,y-34+34*t,6,k)
                else: token(x,y,7,k)
    else: raise ValueError('Unsupported diagram action')
    rows=lines(beat['text'],18,296)
    if len(rows)>5: raise ValueError('Caption exceeds five lines. Split the sentence.')
    for i,line in enumerate(rows): txt(32,441+i*24,line,18)
    return im
