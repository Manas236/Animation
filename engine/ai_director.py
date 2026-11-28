"""Model-facing intent contract; trusted compiler owns all geometry."""
from .teaching import RULES,ASSETS,represent
from .plan import validate
RELATIONS={r[0]:r for r in RULES}
ASSET_NAMES=[name for name,_ in ASSETS]+['sphere']
FIELDS={
 'text':{'type':'string','minLength':1,'maxLength':170},
 'goal':{'type':'string','minLength':5,'maxLength':120},
 'relation':{'type':'string','enum':list(RELATIONS)+['orbit','layers','branch','spread','unsupported']},
 'asset':{'type':'string','enum':ASSET_NAMES},
 'labels':{'type':'array','minItems':2,'maxItems':2,'items':{'type':'string','minLength':1,'maxLength':24}}
}
SCHEMA={'type':'object','properties':{'topic':{'type':'string','minLength':1,'maxLength':65},'beats':{'type':'array','minItems':6,'maxItems':6,'items':{'type':'object','properties':FIELDS,'required':list(FIELDS),'additionalProperties':False}}},'required':['topic','beats'],'additionalProperties':False}
def compile_intents(data):
    if not isinstance(data,dict) or not isinstance(data.get('beats'),list) or len(data['beats'])!=6:raise ValueError('Return exactly six beats')
    beats=[]
    for i,p in enumerate(data['beats']):
        if not isinstance(p,dict) or set(p)!=set(FIELDS):raise ValueError(f'Incomplete visual intent at beat {i+1}')
        op=p['relation'];asset=p['asset']
        if asset not in ASSET_NAMES or not isinstance(p['goal'],str) or not 5<=len(p['goal'])<=120:raise ValueError('Invalid goal or asset')
        if op=='unsupported':raise ValueError(f'No supported visual mechanism at beat {i+1}')
        if op not in FIELDS['relation']['enum']:raise ValueError('Unknown teaching relationship')
        b=dict(text=p['text'],title=data['topic'],labels=p['labels'],action=op,phase=i,phase_count=6)
        if op in RELATIONS:
            scene,_=represent(RELATIONS[op],asset)
            b.update(action='custom',scene=scene,teaching=dict(asset=asset,relation=op,claim=p['text'],goal=p['goal']))
        beats.append(b)
    return validate(dict(version=1,topic=data['topic'],beats=beats))
