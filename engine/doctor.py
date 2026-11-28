import json
import os
from pathlib import Path
import platform
import shutil
import tempfile
import subprocess
import sys
from .draw import frame,STYLES

ROOT=Path(os.getenv('STUDIO_OUTPUT','outputs')).resolve()
MODELS=ROOT/'models'
def run(args,**kw):
    return subprocess.run([str(x) for x in args],check=True,timeout=kw.pop('timeout',300),**kw)

def bake(diagnostic=False):
    if not diagnostic and all((MODELS/f'{style}-{i}.png').exists() for style in list(STYLES)[:2] for i in range(8)): return
    ROOT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        with (Path(temp)/'blender.log').open('w') as log:
            result=subprocess.run(['blender','-b','-t','2','--python-exit-code','1','-P',str(Path(__file__).with_name('model.py')),'--',*(['--studio-motion'] if diagnostic else []),temp],stdout=log,stderr=log,timeout=300)
        shutil.copyfile(Path(temp)/'blender.log',ROOT/'blender.log')
        result.check_returncode()
        expected=[f'{style}-{i}.png' for style in list(STYLES)[:2] for i in range(8)]
        if any(not (Path(temp)/name).is_file() for name in expected): raise RuntimeError('Incomplete Blender bake. Inspect blender.log.')
        if diagnostic:
            run(['ffmpeg','-v','error','-y','-framerate','30','-start_number','1','-i',Path(temp)/'motion'/'frame-%04d.png','-c:v','libx264','-pix_fmt','yuv420p',ROOT/'doctor-native-blender.mp4'])
            run(['ffprobe','-v','error','-show_entries','stream=nb_frames,codec_name,width,height',ROOT/'doctor-native-blender.mp4'])
        MODELS.mkdir(exist_ok=True)
        for name in expected: (Path(temp)/name).replace(MODELS/name)

def encode(path,beat,style,n,w):
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w*16//9}','-r','30','-i','-','-an','-c:v','libx264','-threads',str(max(1,min(8,int(os.getenv('STUDIO_THREADS','2'))))),'-preset','ultrafast','-pix_fmt','yuv420p',str(path)],stdin=subprocess.PIPE)
    try:
        for i in range(n): proc.stdin.write(frame(beat,style,i/max(n-1,1),MODELS,w).tobytes())
        proc.stdin.close()
        if proc.wait(timeout=60): raise RuntimeError('Encoder failed')
    finally:
        if proc.poll() is None: proc.kill(); proc.wait()

def doctor():
    ROOT.mkdir(parents=True,exist_ok=True)
    print(json.dumps(dict(python=sys.version,platform=platform.platform(),free_bytes=shutil.disk_usage(ROOT).free,tools={k:shutil.which(k) for k in ('ffmpeg','ffprobe','blender','node','chromium','ollama','piper','nvidia-smi')}),indent=2))
    bake(diagnostic=True)
    beat=dict(title='Orbital motion',action='orbit',labels=['Primary','Satellite'],text='The satellite follows a curved path around the primary.')
    for style in ('flat_2d','clay_stopmotion'):
        path=ROOT/f'doctor-{style}.mp4'
        encode(path,beat,style,90,360)
        run(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,codec_name',path])
    run(['ffmpeg','-v','error','-f','lavfi','-i','flite=text=ready','-f','null','-'])
