"""Optional local neural speech and deterministic event scoring."""
import array
import math
import os
from pathlib import Path
import subprocess
import wave

def synthesize(text,d,i,flite):
    directory=os.getenv('KOKORO_DIR')
    if directory:
        from .kokoro_voice import speak
        return speak(text,d/f'{i}.wav',directory,os.getenv('KOKORO_VOICE','am_michael'),float(os.getenv('KOKORO_SPEED','1.1')))
    model=os.getenv('PIPER_MODEL')
    if model:
        path=Path(model).resolve(strict=True)
        if not Path(str(path)+'.json').is_file():raise ValueError('Piper needs the matching .onnx.json voice configuration')
        subprocess.run([os.getenv('PIPER_BIN','piper'),'-m',str(path),'-f',str(d/f'{i}.wav')],input=text+'\n',text=True,check=True,timeout=120)
        return path.name
    voice=os.getenv('FLITE_VOICE','slt')
    if voice not in ('slt','kal','rms','awb','kal16'):raise ValueError('Invalid Flite voice')
    (d/'speech.txt').write_text(text,encoding='utf8')
    flite(['-f','lavfi','-i','flite=textfile=speech.txt:voice='+voice,'-ar','24000',f'{i}.wav'],d)
    return 'flite/'+voice

def score(path,beats,frames,voice):
    rate=24000
    samples=array.array('h',[0])*(round(sum(frames)*rate/30))
    elapsed=0
    for i,(beat,n) in enumerate(zip(beats,frames)):
        op=beat.get('teaching',{}).get('relation',beat['action'])
        freq=(146.83,174.61,220,196)[i%4]
        for j in range(round(n*rate/30)):
            t=j/rate
            envelope=min(1,t*5,max(0,n/30-t)*4)
            bed=.038*envelope*(math.sin(math.tau*freq*t)+.38*math.sin(math.tau*freq*1.5*t))
            event=t-n/30*(.55 if op=='contact' else .72)
            if op in ('contact','assembly','transfer','accumulate','layers','flow') and 0<=event<.17:
                bed+=.13*math.exp(-event*29)*math.sin(math.tau*(520 if op=='transfer' else 180)*event)
            samples[elapsed+j]=round(32767*bed)
        elapsed+=n*rate//30
    with wave.open(str(path),'wb') as out:
        out.setparams((1,2,rate,0,'NONE','not compressed'));out.writeframes(samples.tobytes())
