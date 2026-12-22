"""Persistent, isolated jobs with validated checkpoints."""
import contextlib
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import time
import uuid
import wave
from PIL import Image
from .doctor import ROOT,MODELS,bake,run,encode
from .draw import STYLES
from .plan import plan
from .scheduling import file_lock,capacity

def dump(path,value):
    temp=path.with_suffix('.'+uuid.uuid4().hex+'.tmp')
    temp.write_text(json.dumps(value,indent=2),encoding='utf8')
    os.replace(temp,path)

def read(path): return json.loads(path.read_text(encoding='utf8'))

def folder(key):
    if not re.fullmatch('[0-9a-f]{32}',key): raise ValueError('Invalid job id')
    return ROOT/key

def status(d,stage,**info):
    dump(d/'state.json',dict(stage=stage,updated=time.time(),**info))
    with (d/'events.jsonl').open('a') as f: f.write(json.dumps(dict(stage=stage,time=time.time(),**info))+'\n')

def create(mode='auto',value='',style='clay_stopmotion',duration=35,voice=True,preview=False,music=False,provider='baseline',seed=None,profile='fast'):
    if mode not in ('auto','topic','script') or style not in STYLES or duration not in (30,35,40): raise ValueError('Invalid mode, style or duration')
    if provider not in ('baseline','ollama','gemini'): raise ValueError('Unknown provider')
    if not isinstance(value,str) or len(value)>4000 or (mode!='auto' and not value.strip()): raise ValueError('Supply a topic or script of up to 4000 characters')
    if any(type(v)!=bool for v in (voice,preview,music)): raise ValueError('Expected boolean audio and resolution options')
    if mode=='script' and len(value.split())>duration*3: raise ValueError('Script exceeds three words per second. Shorten it or extend duration.')
    if profile not in ('fast','balanced','quality'): raise ValueError('Invalid render profile')
    req=dict(profile=profile,mode=mode,value=value,style=style,duration=duration,voice=voice,preview=preview,music=music,provider=provider,seed=secrets.randbits(32) if seed is None else int(seed),created=time.time())
    d=folder(uuid.uuid4().hex)
    d.mkdir(parents=True)
    dump(d/'request.json',req)
    status(d,'queued')
    return d

def create_episode(episode,preview=False):
    from series.story import validate
    if type(preview)!=bool: raise ValueError('Invalid preview flag')
    validate(episode)
    d=folder(uuid.uuid4().hex)
    d.mkdir(parents=True)
    dump(d/'request.json',dict(mode='episode',episode=episode,preview=preview,created=time.time()))
    status(d,'queued')
    return d

def probe(path):
    return json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',path],capture_output=True).stdout)

def qc(path,n,w,audio):
    info=probe(path)
    video=next(s for s in info['streams'] if s['codec_type']=='video')
    if (video['codec_name'],video['pix_fmt'],video['width'],video['height'],video['r_frame_rate'],int(video['nb_frames']))!=('h264','yuv420p',w,w*16//9,'30/1',n): raise ValueError('Unexpected video format or frame count')
    aud=[s for s in info['streams'] if s['codec_type']=='audio']
    if bool(aud)!=audio or (aud and (aud[0]['codec_name']!='aac' or abs(float(aud[0]['duration'])-n/30)>.12)): raise ValueError('Audio validation failed')
    run(['ffmpeg','-v','error','-xerror','-i',path,'-f','null','-'])
    return info

def ff(args,d):
    run(['ffmpeg','-loglevel','error','-y',*args],cwd=d)

def timing(d,beats,r):
    weights=[]
    for i,b in enumerate(beats):
        if r['voice']:
            from .sound import synthesize
            voice_name=synthesize(b['text'],d,i,ff)
            dump(d/'voice.json',dict(voice=voice_name,timing='measured utterances'))
            with wave.open(str(d/f'{i}.wav')) as wav: weights.append(wav.getnframes()/wav.getframerate())
        else: weights.append(max(2,len(b['text'].split())/2.9))
    total=r['duration']*30
    speed=max(1,sum(weights)/(r['duration']-.65))
    if speed>1.23: raise ValueError('Script needs more reading time. Select a longer duration or shorten the script.')
    spare=(total-sum(weights)*30/speed)/len(beats)
    bounds=[0]+[round(sum(weights[:i])*30/speed+spare*i) for i in range(1,len(beats)+1)]
    return [b-a for a,b in zip(bounds,bounds[1:])],speed

def check_cancel(d):
    if (d/'cancel').exists(): raise InterruptedError('Cancelled by user')

def public_state(d):
    state=read(d/'state.json')
    if state['stage'] in ('ready','failed','cancelled') or time.time()-state['updated']<5: return state
    try:
        with file_lock(d/'lock'):
            episode=read(d/'request.json').get('mode')=='episode'
            hint='Resume to restart the cartoon.' if episode else 'Resume to use verified scene checkpoints.'
            return dict(state,stage='interrupted',error='Worker stopped. '+hint)
    except (BlockingIOError,PermissionError): return state

def work(d,redo=None):
    with file_lock(d/'lock'):
        if redo is not None:
            if read(d/'request.json').get('mode')=='episode': raise ValueError('Edit the episode JSON and render a new job.')
            story=read(d/'storyboard.json')
            if not 1<=redo<=len(story['beats']):raise ValueError('Scene number outside this storyboard')
            (d/f'scene{redo-1}.json').unlink(missing_ok=True)
            (d/'cancel').unlink(missing_ok=True)
        if redo is None and (d/'state.json').exists() and read(d/'state.json')['stage']=='ready' and (d/'video.mp4').exists(): return
        try:
            status(d,'queued')
            with capacity(ROOT,lambda:(d/'cancel').exists()): produce(d)
        except InterruptedError as e: status(d,'cancelled',error=str(e))
        except Exception as e:
            status(d,'failed',error=str(e))
            raise

def produce(d):
    r=read(d/'request.json')
    check_cancel(d)
    if r['mode']=='episode':
        from series.render import produce as animate
        def progress(stage,index=None):
            check_cancel(d)
            status(d,stage,scene=None if index is None else index+1,total=len(r['episode']['scenes']))
        animate(d,r['episode'],r['preview'],progress)
        status(d,'ready',elapsed=time.time()-r['created'])
        return
    status(d,'planning')
    if (d/'storyboard.json').exists(): story=read(d/'storyboard.json')
    else:
        histories=sorted(ROOT.glob('*/storyboard.json'),key=lambda p:p.stat().st_mtime,reverse=True)
        recent=[read(p)['topic'] for p in histories[:3]]
        if r['provider']=='baseline': story=plan(r['mode'],r['value'],r['seed'],recent)
        else:
            from .providers import generate
            story=generate(r)
        dump(d/'storyboard.json',story)
    from .review import review
    dump(d/'director-review.json',review(story))
    beats=story['beats']
    (d/'script.txt').write_text(r['value'] if r['mode']=='script' else ' '.join(b['text'] for b in beats),encoding='utf8')
    dump(d/'sources.json',dict(source=story['source'],review=story['evidence'],claims=[dict(id=f'c{i+1}',claim=b['text'],source=story['source']) for i,b in enumerate(beats)]))
    dump(d/'style.json',dict(name=r['style'],profile=STYLES[r['style']],version=1))
    if r.get('profile','fast')=='fast' and r['style'] in list(STYLES)[:2]: bake()
    status(d,'timing')
    frames,speed=timing(d,beats,r)
    dump(d/'timeline.json',dict(frames=frames,speech_speed=speed,fps=30))
    w=360 if r['preview'] else 1080
    assets=list(MODELS.glob(r['style']+'-*.png'))
    dump(d/'assets.json',[dict(path=p.name,creator='Procedural engine/model.py',sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in assets])
    manifest=read(d/'assets.json')
    for module in ('draw.py','extensions.py','scene_dsl.py','props.json','native_blender.py','stage.py'):
        source=Path(__file__).with_name(module)
        manifest.append(dict(path='engine/'+module,creator='Studio procedural illustrations',licence='Repository source',sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
    from .draw import font
    face=Path(font(18).path)
    manifest.append(dict(path=face.name,creator='System font',licence='Installed font licence; font file is not redistributed',sha256=hashlib.sha256(face.read_bytes()).hexdigest()))
    dump(d/'assets.json',manifest)
    engine_hash=hashlib.sha256(b''.join(p.read_bytes() for p in sorted(Path(__file__).parent.glob('*.py')))).hexdigest()
    for i,(b,n) in enumerate(zip(beats,frames)):
        check_cancel(d)
        status(d,'rendering',scene=i+1,total=len(beats))
        clip=d/f'scene{i}.mp4'
        stamp=d/f'scene{i}.json'
        digest=hashlib.sha256(json.dumps([b,n,w,r.get('profile','fast'),{k:os.getenv(k) for k in ('STUDIO_STAGE','STUDIO_LIGHTING','STUDIO_CAMERA','STUDIO_BACKGROUND','STUDIO_BLENDER_DEVICE')},r['style'],r['seed'],engine_hash,read(d/'assets.json')],sort_keys=True).encode()).hexdigest()
        reuse=False
        if stamp.exists() and read(stamp)==digest and clip.exists():
            try: qc(clip,n,w,False); reuse=True
            except (ValueError,subprocess.SubprocessError): pass
        if not reuse:
            tmp=d/f'scene-{uuid.uuid4().hex}.tmp.mp4'
            for attempt in range(2):
                try:
                    run([sys.executable,'-m','engine.render_scene',d,i,tmp.name],timeout=1800)
                    qc(tmp,n,w,False)
                    break
                except (subprocess.SubprocessError,ValueError) as error:
                    status(d,'scene_retry' if not attempt else 'scene_error',scene=i+1,attempt=attempt+1,error=str(error)[:300])
                    if attempt: raise
            tmp.replace(clip)
            dump(stamp,digest)
        if r['voice']:
            ff(['-i',f'{i}.wav','-af',f'atempo={speed},loudnorm=I=-18:TP=-2:LRA=7,aresample=24000,apad,atrim=end_sample={n*800}','-ar','24000',f'a{i}.wav'],d)
    check_cancel(d)
    status(d,'composing')
    args=['-f','concat','-safe','1','-i','videos.txt']
    (d/'videos.txt').write_text(''.join(f"file scene{i}.mp4\n" for i in range(len(beats))))
    if r['voice']:
        (d/'voices.txt').write_text(''.join(f"file a{i}.wav\n" for i in range(len(beats))))
        args+=['-f','concat','-safe','1','-i','voices.txt']
    if r['music']:
        from .sound import score
        score(d/'score.wav',beats,frames,r['voice'])
        args+=['-i','score.wav']
        if r['voice']: args+=['-filter_complex','[1:a]asplit[v][key];[2:a][key]sidechaincompress=threshold=0.015:ratio=6:attack=15:release=250[bed];[v][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.88,apad[a]','-map','0:v','-map','[a]']
    ff([*args,'-c:v','copy','-c:a','aac','-t',str(r['duration']),'-movflags','+faststart','final.tmp.mp4'],d)
    status(d,'validating')
    dump(d/'ffprobe.json',qc(d/'final.tmp.mp4',sum(frames),w,r['voice'] or r['music']))
    from .quality import measure
    dump(d/'quality.json',measure(d/'final.tmp.mp4',r['voice'] or r['music']))
    ff(['-i','final.tmp.mp4','-vf',f'fps=1/{r["duration"]/6},scale=180:320,tile=3x2','-frames:v','1','sheet.jpg'],d)
    check_cancel(d)
    (d/'final.tmp.mp4').replace(d/'video.mp4')
    status(d,'ready',elapsed=time.time()-r['created'])

def launch(d):
    with (d/'worker.log').open('ab') as log:
        subprocess.Popen([sys.executable,'-m','engine','worker',d.name],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=os.name!='nt')

