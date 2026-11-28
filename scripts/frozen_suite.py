"""Replay the five-input final evaluation against the current checkout."""
from pathlib import Path
from engine.jobs import create,work
def main():
    cases=[('script','family-tree','lowpoly_3d'),('script','paint','clay_stopmotion'),
           ('topic','DNS','flat_2d'),('topic','relay','paper_cutout'),('topic','compound interest','lowpoly_3d')]
    for mode,name,style in cases:
        value=Path('examples/scripts',name+'.txt').read_text() if mode=='script' else name
        d=create(mode,value,style,35,False,True)
        print(d.name,flush=True)
        work(d)
if __name__=='__main__': main()
