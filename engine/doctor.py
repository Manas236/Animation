import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from .draw import frame,STYLES

ROOT=Path(os.getenv('STUDIO_OUTPUT','outputs')).resolve()
MODELS=ROOT/'models'
def run(args,**kw):
    return subprocess.run([str(x) for x in args],check=True,timeout=kw.pop('timeout',300),**kw)

def bake():
    if all((MODELS/f'{style}-{i}.png').exists() for style in list(STYLES)[:2] for i in range(8)): return
    MODELS.mkdir(parents=True,exist_ok=True)
    with (ROOT/'blender.log').open('w') as log:
        run(['blender','-b','-t','2','--python-exit-code','1','-P',Path(__file__).with_name('model.py'),'--',MODELS],stdout=log,stderr=log)
    if not (MODELS/'lowpoly_3d-7.png').exists(): raise RuntimeError('Model bake failed. Inspect blender.log.')

def encode(path,beat,style,n,w):
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w*16//9}','-r','30','-i','-','-an','-c:v','libx264','-threads','2','-preset','ultrafast','-pix_fmt','yuv420p',str(path)],stdin=subprocess.PIPE)
    try:
        for i in range(n): proc.stdin.write(frame(beat,style,i/max(n-1,1),MODELS,w).tobytes())
        proc.stdin.close()
        if proc.wait(timeout=60): raise RuntimeError('Encoder failed')
    finally:
        if proc.poll() is None: proc.kill(); proc.wait()

def doctor():
    ROOT.mkdir(parents=True,exist_ok=True)
    print(json.dumps(dict(python=sys.version,platform=platform.platform(),free_bytes=shutil.disk_usage(ROOT).free,tools={k:shutil.which(k) for k in ('ffmpeg','ffprobe','blender','node','chromium','ollama','piper','nvidia-smi')}),indent=2))
    bake()
    beat=dict(title='Orbital motion',action='orbit',labels=['Primary','Satellite'],text='The satellite follows a curved path around the primary.')
    for style in ('flat_2d','clay_stopmotion'):
        path=ROOT/f'doctor-{style}.mp4'
        encode(path,beat,style,90,360)
        run(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,codec_name',path])
    run(['ffmpeg','-v','error','-f','lavfi','-i','flite=text=ready','-f','null','-'])
