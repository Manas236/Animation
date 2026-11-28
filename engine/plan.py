import json
import random
import re
from pathlib import Path
from .examples import personalize
from .director import direct
from .teaching import teach,relation,ASSETS,RULES
from .scene_dsl import check
from .draw import lines,STYLES

CATALOG=json.loads(Path(__file__).with_name('catalog.json').read_text())
ACTIONS={'orbit','growth','spread','flow','layers','branch','custom'}
def validate(plan):
    if not isinstance(plan,dict) or not isinstance(plan.get('topic'),str) or not 1<=len(plan['topic'])<=120: raise ValueError('Invalid topic')
    beats=plan.get('beats')
    if not isinstance(beats,list): raise ValueError('Expected beat list')
    if plan.get('version')!=1 or not 6<=len(beats)<=9: raise ValueError('Expected six to nine visual beats')
    for b in beats:
        if not isinstance(b,dict) or not all(isinstance(b.get(k),str) for k in ('action','title','text')): raise ValueError('Malformed beat')
        if not b['title'].strip() or not b['text'].strip() or not isinstance(b.get('labels'),list) or not all(isinstance(t,str) and t.strip() for t in b['labels']): raise ValueError('Invalid beat labels')
        if set(b)-{'title','text','action','labels','phase','phase_count','stops','reverse','scene','values','count','teaching'}: raise ValueError('Unknown scene fields')
        phase,count=b.get('phase',0),b.get('phase_count',1)
        if type(phase)!=int or type(count)!=int or not 0<=phase<count<=9: raise ValueError('Invalid phase')
        stops=b.get('stops',[])
        if not isinstance(stops,list) or len(stops)>3 or any(not isinstance(t,str) or len(t)>12 for t in stops): raise ValueError('Invalid route labels')
        if type(b.get('reverse',False))!=bool: raise ValueError('Invalid route direction')
        if 'teaching' in b:
            meta=b['teaching']
            if not isinstance(meta,dict) or meta.get('asset') not in {name for name,_ in ASSETS}|{'sphere'} or meta.get('relation') not in {r[0] for r in RULES} or meta.get('claim')!=b['text']:raise ValueError('Invalid teaching relationship')
        if 'count' in b and (type(b['count'])!=int or b['count'] not in (9,16,25)): raise ValueError('Unsupported molecule count')
        if 'values' in b:
            vals=b['values']
            if not isinstance(vals,list) or len(vals)!=7 or any(type(v) not in (float,int) or not 0<v<=1e8 for v in vals): raise ValueError('Invalid chart values')
        if b['action']=='custom': check(b.get('scene'))
        elif 'scene' in b: raise ValueError('Unexpected custom scene')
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
            item=dict(topic={'layers':'Building layer by layer','branch':'Tracing a branching path','flow':'Following a transfer'}[structure[0]],action=structure[0],labels=structure[1],source='User-supplied script; external claims unverified',sentences=[])
        elif not max(scores) and mode=='script' and relation(value):
            item=dict(topic=' '.join(value.split()[:5]).rstrip('.,:;?!'),action='semantic',labels=[],source='User-supplied script; factual review required',sentences=[])
        elif not max(scores): raise ValueError('No supported visual plan. Try a catalogue topic or select a configured planning provider.')
        else: item=CATALOG[scores.index(max(scores))]
    sentences,details=personalize(item,random.Random(seed)) if mode=='auto' else (item['sentences'],{})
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
        if item.get('stops'):
            beats[-1]['stops']=item['stops']
            beats[-1]['reverse']=bool(re.search(r'\b(reply|replying|returns|response)\b',s,re.I))
        beats[-1].update(details)
        if item['action']=='semantic':
            if not teach(beats[-1],value):raise ValueError(f'Beat {i+1} lacks a supported visible relationship. Describe the change, cause or comparison.')
        else: direct(beats[-1])
    return validate(dict(version=1,topic=item['topic'],source=item['source'],evidence='User assertions require review' if mode=='script' else 'Curated topic summary',beats=beats))
