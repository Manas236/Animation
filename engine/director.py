"""Compile a beat's explanatory language into a bounded teaching diagram."""
import re

def object_(name,shape,x,y,size,ink='accent',**extra):
    return dict(id=name,shape=shape,at=[x,y],size=size,ink=ink,**extra)

def station_route(stops,steps,returning=False):
    xs=[.17,.5,.83]
    objs=[]
    for i,(x,label) in enumerate(zip(xs,stops)):
        objs.extend([object_(f'station_{i}','cube',x,.57,.071,'muted'),
                     object_(f'name_{i}','label',x,.82,.06,'ink',text=label)])
    route=[[xs[i],.47] for i in steps]
    if returning: route.reverse()
    objs.append(object_('packet','sphere',*route[0],.065))
    return dict(objects=objs,actions=[dict(target='packet',type='follow_path',path=route)])

def direct(beat):
    text=beat['text'].lower()
    if beat.get('stops'):
        stops=beat['stops']
        if 'cached' in text: route=[0,1,0]
        elif 'authoritative' in text or 'referral' in text: route=[1,2,1]
        elif 'resolver returns' in text: route=[2,1,0]
        elif re.search(r'first stretch|device asks',text): route=[0,1]
        elif re.search(r'fresh horse|takes over',text): route=[1,2]
        else: route=[0,1,2]
        beat['scene']=station_route(stops,route)
        beat['action']='custom'
    elif beat['action']=='spread' and re.search(r'float|rise to the surface',text):
        # Water surface and the partially submerged cross-section of an ice cube.
        objs=[object_('surface','line',.50,.43,.19,'ink'),object_('ice','cube',.50,.76,.11)]
        beat.update(action='custom',labels=['Water surface','Ice'],scene=dict(objects=objs,actions=[dict(target='ice',type='translate',to=[.50,.51])]))
    elif beat['action']=='orbit' and re.search(r'gravity|accelerat|velocity',text):
        inward=bool(re.search(r'gravity|accelerat',text))
        objs=[object_('planet','sphere',.35,.51,.18),object_('satellite','sphere',.76,.51,.06),
              object_('vector','arrow',.62 if inward else .76,.51 if inward else .30,.11,'ink')]
        beat.update(action='custom',labels=['Gravity' if inward else 'Velocity','Inward acceleration' if inward else 'Tangential velocity'],
                    scene=dict(objects=objs,actions=[dict(target='vector',type='rotate',to=180 if inward else -90,start=0,end=.02),dict(target='vector',type='appear',start=.02,end=.28),dict(target='satellite',type='highlight')]))
    return beat
