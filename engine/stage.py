"""Compile teaching beats into world-space actors and timed poses. No executable input."""
import math

def actor(name,asset,at,size,color,poses=(),**options):
    return dict(id=name,asset=asset,at=at,size=size,color=color,poses=list(poses),**options)

def compile_stage(b):
    action=b['action']
    phase=b.get('phase',0)
    count=b.get('phase_count',1)
    actors=[]
    shot='wide' if phase==0 else 'detail'
    if action=='custom':
        scene=b['scene']
        for o in scene['objects']:
            x,y=o['at']
            at=[(x-.5)*7,0,(1-y)*3+.18]
            poses=[]
            def world(pt): return [(pt[0]-.5)*7,0,(1-pt[1])*3+.18]
            for a in scene['actions']:
                if a['target']!=o['id']: continue
                t0,t1=a.get('start',0),a.get('end',1)
                kind=a['type']
                if kind=='follow_path':
                    for i,p in enumerate(a['path']): poses.append(dict(t=t0+(t1-t0)*i/(len(a['path'])-1),at=world(p)))
                elif kind=='translate': poses.extend([dict(t=t0,at=at),dict(t=t1,at=world(a['to']))])
                elif kind=='rotate': poses.extend([dict(t=t0,turn=0),dict(t=t1,turn=a['to'])])
                elif kind in ('appear','fade','scale'):
                    start,end=(.01,1) if kind=='appear' else (1,.01) if kind=='fade' else (1,a['to'])
                    poses.extend([dict(t=t0,scale=start),dict(t=t1,scale=end)])
                else: poses.extend([dict(t=t0,scale=1),dict(t=(t0+t1)/2,scale=1.2),dict(t=t1,scale=1)])
            asset=o['shape']
            if o['id'].startswith('station') and 'DNS' in b['title']: asset='server'
            if b.get('teaching') and o['id']!='cargo':asset=b['teaching']['asset']
            if o['id']=='ice': asset='ice'
            if o['id']=='surface': asset='water'
            actors.append(actor(o['id'],asset,at,[max(.07,o['size']*4)]*3,o.get('ink','accent'),poses,text=o.get('text',''),points=o.get('points',[])))
        shot='tracking' if any(a['type']=='follow_path' for a in scene['actions']) else 'detail'
    elif action=='spread':
        side=math.isqrt(b.get('count',16))
        for i in range(side**2):
            row,col=divmod(i,side)
            def pos(p):
                gap=.58+.40*p
                return [(col-(side-1)/2)*gap+(row%2-.5)*.24*p,(row-(side-1)/2)*gap,.48+.1*(1-p)*math.sin(i*2+p*15)]
            actors.append(actor(f'molecule{i}','molecule',pos(phase/count),[.25]*3,'accent',[dict(t=j/4,at=pos((phase+j/4)/count)) for j in range(5)]))
        shot='overhead' if phase>=count//2 else 'macro'
    elif action=='orbit':
        actors.append(actor('primary','planet',[0,0,.97],[.78]*3,'accent'))
        def pos(t):
            a=math.tau*(phase+t)/max(1,min(count,3))
            return [2.4*math.cos(a),1.5*math.sin(a),1+.30*math.sin(a)]
        actors.append(actor('satellite','satellite',pos(0),[.23]*3,'gold',[dict(t=j/16,at=pos(j/16)) for j in range(17)]))
        shot='wide'
    elif action in ('growth','layers'):
        n=7 if action=='growth' else 6
        vals=b.get('values',[1.31**i for i in range(n)])
        for i in range(n):
            height=2.5*vals[i]/max(vals) if action=='growth' else .32
            at=[(i-3)*.7,0,height/2] if action=='growth' else [0,0,(i+.5)*height]
            def pose(t):
                f=max(.002,min(1,(phase+t)*n/count-i))
                return dict(t=t,stretch=[1,1,f] if action=='growth' else [f,1,1],at=[at[0],0,height*f/2] if action=='growth' else [(f-1)*2,0,at[2]])
            actors.append(actor(f'piece{i}','cube',at,[.27 if action=='growth' else 2,.46,height/2],'accent' if i%2 else 'gold',[pose(j/8) for j in range(9)]))
        shot='reveal'
    elif action=='branch':
        for depth in range(4):
            for i in range(2**depth):
                x=(i+.5)*5/(2**depth)-2.5
                at=[x,0,2.6-depth*.72]
                parent=[(i//2+.5)*5/(2**max(0,depth-1))-2.5,0,at[2]+.72] if depth else at
                def pose(t):
                    f=min(1,max(0,(phase+t)*3/count-depth+1))
                    return dict(t=t,at=[p+(q-p)*f for p,q in zip(parent,at)],scale=max(.001,f))
                actors.append(actor(f'node{depth}_{i}','sphere',at,[.17]*3,'accent',[pose(j/6) for j in range(7)]))
                if depth:
                    actors.append(actor(f'edge{depth}_{i}','link',parent,[.035]*3,'muted',[dict(t=j/6,scale=pose(j/6)['scale']) for j in range(7)],end=at))
        shot='reveal'
    elif action=='flow':
        for i in range(3): actors.append(actor(f'stop{i}','cube',[(i-1)*2,0,.3],[.38,.38,.3],'muted'))
        actors.append(actor('traveller','sphere',[-2,0,.8],[.28]*3,'accent',[dict(t=1,at=[2,0,.8])]))
        shot='tracking'
    else: raise ValueError('No native representation for '+action)
    if any(a['asset']=='water' for a in actors):
        # Side-view water column. Its visible front wall ends below the ice;
        # the back surface establishes the fill level without hiding the subject.
        water=next(a for a in actors if a['asset']=='water')
        ice=next((a for a in actors if a['asset']=='ice'),None)
        if ice:
            water.update(at=[0,.48,.70],size=[.90,.75,.90])
            ice.update(at=[0,-.63,.48],size=[.49,.42,.48],poses=[dict(t=.65,at=[0,-.63,1.37]),dict(t=.82,at=[0,-.63,1.30]),dict(t=1,at=[0,-.63,1.33])])
        shot='close'
    return dict(version=2,shot=shot,actors=actors,stage='plinth',lighting='softbox' if shot in ('macro','close','detail') else 'daylight',camera='orthographic' if shot=='overhead' else 'perspective')
