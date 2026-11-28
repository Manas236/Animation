"""Validate compiled staging before Blender receives any transforms."""
import math
import re

def check_stage(stage):
    actors=stage['actors']
    if not 1<=len(actors)<=60:raise ValueError('Expected 1..60 visible actors')
    ids=set()
    for a in actors:
        if not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,40}',a['id']) or a['id'] in ids:raise ValueError('Invalid stage object identity')
        ids.add(a['id'])
        for p in [a,*a['poses']]:
            for field in ('at','size','stretch'):
                if field not in p:continue
                v=p[field]
                if len(v)!=3 or any(type(k) not in (int,float) or not math.isfinite(k) or abs(k)>12 for k in v):raise ValueError('Non-finite or unbounded actor transform')
                if field!='at' and min(v)<=0:raise ValueError('Actor dimensions must be positive')
            if 't' in p and not 0<=p['t']<=1:raise ValueError('Pose outside scene time')
    if not any(a['poses'] for a in actors):raise ValueError('No animated actors')
    return stage
