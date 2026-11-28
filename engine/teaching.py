"""Review a claim against a small vocabulary of explanatory relationships."""
import re
from .director import object_
from .scene_dsl import check

# Evidence for a relation must occur in the supplied words.
RULES=[
 ('contact',r'collid|collision|strik|impact|touch|contact|pushes|push against','Before contact','After contact'),
 ('assembly',r'connect|assembl|join|combine|fit together','Separate parts','Assembly'),
 ('separation',r'separat|disassembl|split|divid','Whole','Parts'),
 ('rotation',r'rotat|spins?|turns? an axle|revolv','Axis','Rotation'),
 ('growth',r'expand|increas|enlarg|grow|multiply','Initial size','Change in size'),
 ('contraction',r'contract|shrink|compress','Initial size','Smaller size'),
 ('transfer',r'transfer|moves? (from|through|toward)|transport|carr(y|ies)|flows?|passes? (to|through)|send|receiv','Origin','Destination'),
 ('accumulate',r'accumulat|collect|deposit|stack|add.*layer','First addition','Accumulation'),
 ('compare',r'larger|smaller|greater|fewer|less than|more than|compare|twice','First quantity','Second quantity'),
 ('branch',r'branch|fork|diverg|two paths','Origin','Paths')]
ASSETS=[('plant',r'plant|leaf|stem|seedling|root'),('cell',r'cells?|nucleus'),('wheel',r'wheel|axle|gear|pulley'),('cart',r'cart|vehicle|truck|wagon'),('planet',r'planet|moon|orbit'),('server',r'packet|server|network'),('molecule',r'molecule|particle|atom'),('beaker',r'beaker|flask'),('person',r'person|worker|rider|people'),('house',r'house|building|town'),('book',r'book|pages?|manuscript')]
def relation(text):
    return next((r for r in RULES if re.search(r[1],text,re.I)),None)
def identify(text):
    return next((name for name,rx in ASSETS if re.search(rx,text,re.I)),'sphere')

def represent(rule,asset):
    op,_,left,right=rule
    shape='cube' if asset in ('cart','house','server','book') else 'sphere'
    def obj(name,x,y,sz=.085): return object_(name,shape,x,y,sz)
    def move(name,end,a=0,b=1):return dict(target=name,type='translate',to=end,start=a,end=b)
    objs=[obj('subject',.26,.62),obj('recipient',.74,.62)]
    acts=[]
    if op=='contact':
        acts=[move('subject',[.58,.62],0,.55),move('recipient',[.84,.62],.55,1)]
    elif op in ('assembly','separation'):
        inward=op=='assembly'
        if not inward:objs[0]['at'][0]=.43;objs[1]['at'][0]=.57
        acts=[move('subject',[.43 if inward else .2,.62]),move('recipient',[.57 if inward else .8,.62])]
    elif op=='rotation':
        objs=[object_('subject','arrow',.5,.5,.17)]
        acts=[dict(target='subject',type='rotate',to=300)]
    elif op in ('growth','contraction','compare'):
        objs[1]['ink']='muted'
        acts=[dict(target='subject',type='scale',to=.48 if op=='contraction' else 1.7)]
    elif op=='accumulate':
        objs=[obj(f'item_{i}',.21,.37,.06) for i in range(5)]
        acts=[move(o['id'],[.68,.82-i*.12],i/6,(i+2)/6) for i,o in enumerate(objs)]
    elif op=='branch':
        objs=[obj('subject',.5,.74),obj('recipient',.5,.74)]
        acts=[move('subject',[.25,.28]),move('recipient',[.75,.28])]
    else:
        objs.append(obj('cargo',.26,.48,.045))
        acts=[dict(target='cargo',type='follow_path',path=[[.26,.48],[.5,.28],[.74,.48]])]
    camera='push_in' if op in ('contact','assembly','rotation') else 'pull_back' if op in ('branch','separation') else 'fixed'
    return check(dict(objects=objs,actions=acts,camera=camera)),[left,right]

def teach(b,context):
    rule=relation(b['text'])
    if not rule: return False
    asset=identify(b['text'])
    if asset=='sphere':asset=identify(context)
    scene,labels=represent(rule,asset)
    b.update(action='custom',scene=scene,labels=labels,teaching=dict(relation=rule[0],asset=asset,claim=b['text'],goal=f'Observe {labels[0].lower()} and {labels[1].lower()}',basis='Matched explanatory wording'))
    return True
