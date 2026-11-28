import json
import math
import os
from pathlib import Path
import tempfile
from PIL import Image,ImageDraw
from .draw import lines,font,STYLES
from .doctor import run
from .inspection import check_stage
from .stage import compile_stage

def render(d,path,beat,r,n,w,index):
    style=r['style']
    fps=8 if style in ('paper_cutout','clay_stopmotion') else 15
    poses=max(2,math.ceil(n*fps/30))
    stage=check_stage(compile_stage(beat))
    for name,allowed in {'stage':('plinth','floor','bare'),'lighting':('softbox','daylight'),'camera':('perspective','orthographic')}.items():
        value=os.getenv('STUDIO_'+name.upper(),stage[name])
        if value not in allowed:raise ValueError('Invalid stage setting: '+name)
        stage[name]=value
    stage['background']=os.getenv('STUDIO_BACKGROUND','studio')
    if stage['background'] not in ('studio','warm','cool'):raise ValueError('Invalid studio background')
    height=w*16//9
    stage_h=(height*59//100)//2*2
    with tempfile.TemporaryDirectory(dir=d) as td:
        tmp=Path(td)
        cfg=dict(**stage,profile=r['profile'],style=style,width=w,height=stage_h,poses=poses,prefix=str(tmp/'pose-'),framing_report=str(d/f'framing-{index}.json'))
        manifest=d/f'native-{index}.json'
        manifest.write_text(json.dumps({k:v for k,v in cfg.items() if k not in ('prefix','framing_report')},indent=2))
        config=tmp/'config.json';config.write_text(json.dumps(cfg))
        with (d/f'blender-{index}.log').open('w') as log:
            run(['blender','-b','-t','4','--python-exit-code','1','-P',Path(__file__).with_name('native_blender.py'),'--',config],stdout=log,stderr=log,timeout=1500)
        bg,fg,accent,_,_=STYLES[style]
        layout=Image.new('RGB',(w,height),bg)
        draw=ImageDraw.Draw(layout);s=w/360
        def block(text,y,size):
            for i,line in enumerate(lines(text,size,304)):
                draw.text((round(28*s),round((y+i*size*1.25)*s)),line,font=font(round(size*s)),fill=fg)
        title=beat['title']; title_size=22 if len(lines(title,22,304))<=2 else 17
        block(title,15,title_size);block(beat['text'],467,17)
        layout.save(tmp/'layout.png')
        run(['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','30','-i',tmp/'layout.png','-framerate',str(fps),'-start_number','1','-i',tmp/'pose-%04d.jpg','-filter_complex',f'[1:v]scale=in_range=full:out_range=tv,hqdn3d=4:3:0:0,format=yuv420p,fps=30[v];[0:v][v]overlay=0:{round(83*s)}','-frames:v',str(n),'-c:v','libx264','-threads','2','-pix_fmt','yuv420p','-color_range','tv',path])
