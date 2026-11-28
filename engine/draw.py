"""Portrait diagram compositor, operating in a 360 by 640 design space."""
from functools import lru_cache
import math
from pathlib import Path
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
    a,b=beat['labels']
    txt(44,189,a,14)
    txt(315,367,b,14,anchor='ra')
    if kind=='flow':
        for x in (68,180,292):
            d.rounded_rectangle(box((x-20,263,x+20,310)),radius=round(6*s),outline=fg,width=round(2*s))
        d.line(box((68,286,292,286)),fill=fg,width=round(2*s))
        token(68+224*p,286,12,0)
    elif kind=='growth':
        for k in range(7):
            height=18*(1.31**k)*min(1,max(0,7*p-k)+.12)
            x=56+k*40
            d.rectangle(box((x,335-height,x+20,335)),fill=accent)
            token(x+10,335-height,8,k)
    elif kind=='divide':
        for k in range(8):
            x=64+33*k
            token(x,285+((k%2)*2-1)*42*p,10,k)
    elif kind=='orbit':
        d.ellipse(box((79,230,281,334)),outline=fg,width=max(1,round(s)))
        token(180,282,20,0)
        token(180+101*math.cos(p*math.tau),282+52*math.sin(p*math.tau),12,1)
    elif kind=='spread':
        for k in range(16):
            token(180+(k%4-1.5)*(25+21*p),281+(k//4-1.5)*(23+15*p),9,k)
    else: raise ValueError('Unsupported diagram action')
    rows=lines(beat['text'],18,296)
    if len(rows)>5: raise ValueError('Caption exceeds five lines. Split the sentence.')
    for i,line in enumerate(rows): txt(32,441+i*24,line,18)
    return im
