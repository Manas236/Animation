"""Linux benchmark; per-job child CPU time and process peak RSS from getrusage."""
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
from engine.doctor import ROOT
from engine.jobs import read

def once(args):
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    start=time.monotonic()
    result=subprocess.run([sys.executable,'-m','engine','generate',*args],capture_output=True,text=True,check=True)
    end=resource.getrusage(resource.RUSAGE_CHILDREN)
    d=Path(result.stdout.splitlines()[0])
    record=dict(job=d.name,elapsed_seconds=round(time.monotonic()-start,2),cpu_seconds=round(end.ru_utime+end.ru_stime-before.ru_utime-before.ru_stime,2),max_child_rss_kib=end.ru_maxrss,bytes=(d/'video.mp4').stat().st_size,mode=read(d/'request.json'))
    print(json.dumps(record),flush=True)
if __name__=='__main__':
    once(['--topic','ice','--style','clay_stopmotion','--duration','35'])
    once(['--script','examples/scripts/cell-lineage.txt','--style','lowpoly_3d','--duration','35','--preview'])
    once(['--script','examples/scripts/printed-layers.txt','--style','paper_cutout','--duration','35','--preview','--no-voice'])
