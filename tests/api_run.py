"""Real HTTP integration with worker and independent restart. Run in a fresh output root."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
from engine.jobs import qc

url='http://127.0.0.1:18766'
def request(route,body=None):
    data=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request(url+route,data,{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as r: return r.read()
def start():
    p=subprocess.Popen([sys.executable,'-m','engine','serve','--port','18766'])
    for _ in range(50):
        try:
            if b'Animated Education Studio' in request('/'): return p
        except OSError: time.sleep(.1)
    raise RuntimeError('API failed startup')
def wait(job,stage):
    for _ in range(600):
        r=json.loads(request(f'/jobs/{job}/state'))
        if r['stage']==stage: return
        if r['stage']=='failed': raise AssertionError(r)
        time.sleep(.3)
    raise TimeoutError(job)
def main():
    p=start()
    try:
        job=json.loads(request('/jobs',dict(mode='auto',preview=True)))['id']
        base=f'/jobs/{job}/'
        request(base+'cancel',{})
        wait(job,'cancelled')
        request(base+'resume',{})
        p.terminate();p.wait();p=start()
        wait(job,'ready')
        dst=Path(os.environ['STUDIO_OUTPUT'])/'download.mp4'
        dst.write_bytes(request(base+'video'));qc(dst,1050,360,True)
        job=json.loads(request('/jobs',dict(mode='script',value=Path('examples/scripts/decision.txt').read_text(),preview=True,style='flat_2d',voice=False,music=True)))['id']
        wait(job,'ready')
        dst.write_bytes(request(f'/jobs/{job}/video'));qc(dst,1050,360,True)
        job=json.loads(request('/jobs',dict(mode='topic',value='unknown')))['id']
        wait(job,'failed')
        print('PASS: auto and script HTTP generation, cancel/resume, restart, download decode, failure state')
    finally: p.terminate();p.wait()
if __name__=='__main__': main()
