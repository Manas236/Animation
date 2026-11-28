"""Internal isolated scene render entry point."""
import sys
from pathlib import Path
from .doctor import encode
from .jobs import read
if __name__=='__main__':
    job=Path(sys.argv[1])
    i=int(sys.argv[2])
    r=read(job/'request.json')
    beat=read(job/'storyboard.json')['beats'][i]
    n=read(job/'timeline.json')['frames'][i]
    path=job/(sys.argv[3] if len(sys.argv)>3 else 'scene.tmp.mp4')
    w=360 if r['preview'] else 1080
    if r.get('profile','fast')=='fast': encode(path,beat,r['style'],n,w)
    else:
        from .native import render
        render(job,path,beat,r,n,w,i)
