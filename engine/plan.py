import json
import random
import re
from pathlib import Path
from .draw import lines,STYLES

CATALOG=json.loads(Path(__file__).with_name('catalog.json').read_text())
ACTIONS={'orbit','growth','spread','flow','layers','branch'}
def validate(plan):
    beats=plan['beats']
    if plan['version']!=1 or not 6<=len(beats)<=9: raise ValueError('Expected six to nine visual beats')
    for b in beats:
        if b['action'] not in ACTIONS or not 1<=len(b['text'])<=220: raise ValueError('Unsupported action or caption length')
        if len(b['labels'])!=2 or any(len(t)>25 for t in b['labels']): raise ValueError('Diagram label too long')
        if len(lines(b['title'],24,290))>3 or len(lines(b['text'],18,296))>5: raise ValueError('Text exceeds safe area')
    return plan

def plan(mode,value,seed,recent=()):
    if mode=='auto':
        choices=[x for x in CATALOG if x['topic'] not in recent] or CATALOG
        item=random.Random(seed).choice(choices)
    else:
        scores=[sum(len(re.findall(r'\b'+key+r'\w*\b',value.lower())) for key in x['keys']) for x in CATALOG]
        # Structural coverage for original scripts outside the curated subject list.
        patterns=[('layers',r'\b(layer|deposit|strat|stack)',['First layer','Later layers']),
                  ('branch',r'\b(branch|doubl|bifurcat|fork)',['Origin','Branches']),
                  ('flow',r'\b(route|transfer|relay|stage)',['Input','Output'])]
        structure=next(((a,labels) for a,rx,labels in patterns if re.search(rx,value,re.I)),None)
        if not max(scores) and mode=='script' and structure:
            item=dict(topic=' '.join(value.split()[:6]).rstrip('.,:;?!')+'…',action=structure[0],labels=structure[1],source='User-supplied script; external claims unverified',sentences=[])
        elif not max(scores): raise ValueError('No supported visual plan. Try a catalogue topic or select a configured planning provider.')
        else: item=CATALOG[scores.index(max(scores))]
    sentences=item['sentences']
    if mode=='script':
        sentences=re.split(r'(?<=[.!?])\s+|\n+',value.strip())
        while len(sentences)<6:
            i=max(range(len(sentences)),key=lambda k:len(sentences[k].split()))
            words=sentences[i].split()
            if len(words)<4: raise ValueError('Supply enough script for six visual beats')
            mid=len(words)//2
            sentences[i:i+1]=[' '.join(words[:mid]),' '.join(words[mid:])]
    beats=[]
    for i,s in enumerate(sentences):
        beats.append(dict(title=item['topic'],action=item['action'],text=s,labels=item['labels'],phase=i,phase_count=len(sentences)))
    return validate(dict(version=1,topic=item['topic'],source=item['source'],evidence='User assertions require review' if mode=='script' else 'Curated topic summary',beats=beats))
