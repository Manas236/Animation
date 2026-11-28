"""Decode-time metrics. Long holds and pauses remain available for human review."""
import re
from .doctor import run

def measure(path,audio):
    args=['ffmpeg','-hide_banner','-nostats','-i',path,'-vf','scale=160:-2,blackdetect=d=0.4:pix_th=0.05,freezedetect=n=-60dB:d=2']
    if audio: args+=['-af','volumedetect,silencedetect=n=-50dB:d=1.5']
    result=run([*args,'-f','null','-'],capture_output=True)
    log=result.stderr.decode(errors='replace')
    if 'black_start:' in log: raise ValueError('Detected an unexpected black interval')
    peaks=re.findall(r'max_volume: ([-.\d]+) dB',log)
    peak=float(peaks[-1]) if peaks else None
    if audio and (peak is None or peak>=0 or peak< -60): raise ValueError('Audio peak missing, clipped or effectively silent')
    return dict(peak_dbfs=peak,black_intervals=0,
                freeze_starts=re.findall(r'freeze_start: ([-.\d]+)',log),
                silence_starts=re.findall(r'silence_start: ([-.\d]+)',log))
