"""Interrupt after scene one, resume, and prove valid checkpoints are reused."""
import os
import subprocess
import sys
import time
from engine.jobs import create,read,public_state,work,dump,qc

def main():
    d=create('topic','relay','paper_cutout',30,False,True)
    p=subprocess.Popen([sys.executable,'-m','engine','worker',d.name])
    try:
        for _ in range(1200):
            if (d/'scene0.json').exists(): break
            if p.poll() is not None: raise AssertionError('Worker exited before checkpoint')
            time.sleep(.025)
        else: raise TimeoutError('No first checkpoint')
        p.kill();p.wait()
        clip=d/'scene0.mp4'
        stamp=clip.stat().st_mtime_ns
        state=read(d/'state.json')
        state['updated']-=10
        dump(d/'state.json',state)
        assert public_state(d)['stage']=='interrupted'
        work(d)
        assert clip.stat().st_mtime_ns==stamp
        video=d/'video.mp4'
        ready_stamp=video.stat().st_mtime_ns
        work(d)
        assert video.stat().st_mtime_ns==ready_stamp
        dump(d/'state.json',dict(stage='interrupted',updated=time.time()))
        digest=read(d/'scene0.json')
        dump(d/'scene0.json','outdated')
        work(d)
        assert read(d/'scene0.json')==digest and clip.stat().st_mtime_ns!=stamp
        qc(video,900,360,False)
        print('PASS worker termination, checkpoint resume, idempotence and cache invalidation')
    finally:
        if p.poll() is None: p.kill();p.wait()
if __name__=='__main__': main()
