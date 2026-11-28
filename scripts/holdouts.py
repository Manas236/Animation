"""Run against a frozen engine revision from the project root."""
from pathlib import Path
from engine.jobs import create,work
cases=[('topic','DNS lookup','flat_2d'),('topic','compound interest','lowpoly_3d'),('topic','courier relay','paper_cutout'),('script','sediment','clay_stopmotion'),('script','decision','flat_2d')]
for mode,value,style in cases:
    if mode=='script': value=Path('examples/scripts',value+'.txt').read_text()
    d=create(mode,value,style,35,False,True)
    print(d,flush=True)
    work(d)
