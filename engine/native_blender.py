"""Trusted Blender entry point. Consume an already compiled job-local stage."""
import bpy
import json
import math
import sys
import os
from pathlib import Path
from mathutils import Vector

cfg=json.loads(Path(sys.argv[-1]).read_text())
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
backend=os.getenv('STUDIO_BLENDER_DEVICE','CPU').upper()
if backend not in ('CPU','OPTIX','CUDA','HIP','METAL','ONEAPI'):raise ValueError('Unknown Blender device')
if backend!='CPU':
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type=backend
        prefs.get_devices()
        available=[d for d in prefs.devices if d.type==backend]
        if available:
            for d in prefs.devices:d.use=d.type==backend
            scene.cycles.device='GPU'
    except (TypeError,RuntimeError):pass
print('Render backend:',scene.cycles.device,flush=True)
scene.cycles.samples=12 if cfg['profile']=='quality' else 4
scene.cycles.use_denoising=False
scene.cycles.max_bounces=3
scene.render.resolution_x=cfg['width']
scene.render.resolution_y=cfg['height']
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=92
scene.render.filepath=cfg['prefix']
scene.world.color=(.6,.6,.6)
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value={'studio':(.47,.50,.48,1),'cool':(.20,.34,.52,1),'warm':(.64,.45,.29,1)}[cfg.get('background','studio')]
style=cfg['style']
palette={'clay_stopmotion':[(.86,.22,.09),(.96,.64,.17),(.10,.39,.40),(.88,.68,.46)],'lowpoly_3d':[(.12,.65,.60),(.96,.46,.09),(.19,.29,.44),(.14,.20,.29)],'flat_2d':[(.24,.25,.83),(.98,.48,.18),(.25,.44,.56),(.75,.83,.94)],'paper_cutout':[(.74,.20,.13),(.91,.60,.24),(.16,.35,.33),(.83,.72,.53)]}[style]
registry=json.loads(Path(__file__).with_name('props.json').read_text())['assets']
materials={}
def material(role):
    if role in materials:return materials[role]
    mat=bpy.data.materials.new(role);mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    rgb=dict(zip(('accent','gold','muted','floor'),palette)).get(role,(.13,.32,.46))
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=.82
    if role=='leaf':bs.inputs['Base Color'].default_value=(.15,.51,.19,1)
    if role=='glass':
        bs.inputs['Base Color'].default_value=(.26,.73,.9,1)
        bs.inputs['Transmission Weight'].default_value=.22
        bs.inputs['Roughness'].default_value=.20
    if style=='clay_stopmotion':
        noise=mat.node_tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=22
        bump=mat.node_tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.22
        bump.inputs['Distance'].default_value=.045
        mat.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        mat.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    materials[role]=mat
    return mat

def mesh(kind,pos,scale,role,parent=None):
    if kind=='sphere':
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1 if style=='lowpoly_3d' else 3)
    elif kind=='cylinder': bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=1,depth=2)
    elif kind=='cone': bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=1,depth=2)
    else: bpy.ops.mesh.primitive_cube_add(size=2)
    o=bpy.context.object;o.parent=parent;o.location=pos;o.scale=scale
    o.data.materials.append(material(role))
    if kind=='sphere' and style!='lowpoly_3d':
        for face in o.data.polygons: face.use_smooth=True
    if kind=='cube' and style=='clay_stopmotion':
        mod=o.modifiers.new('Rounded clay edges','BEVEL');mod.width=.12;mod.segments=3
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o

def build(a):
    root=bpy.data.objects.new(a['id'],None);scene.collection.objects.link(root)
    k=a['asset'];role=a['color']
    def part(kind,pos,size,color=role):return mesh(kind,pos,size,color,root)
    if k=='water':
        part('cube',(0,0,0),(2.45,.92,.72),'glass')
        for x in (-2.49,2.49):part('cube',(x,0,.05),(.045,1,.80),'muted')
        part('cube',(0,0,-.75),(2.55,1,.05),'muted')
    elif k in registry:
        for kind,pos,size,color in registry[k]:part(kind,pos,size,color)
    elif k=='ice':
        part('cube',(0,0,0) if k=='ice' else (0,0,-.52),(1,1,1) if k=='ice' else (3.2,1.45,.56),'glass')
    elif k=='molecule':
        part('sphere',(0,0,0),(1,1,1))
        for x in (-.86,.86):part('sphere',(x,0,.61),(.50,)*3,'gold')
    elif k=='satellite':
        part('cube',(0,0,0),(.8,.7,.8))
        for x in (-1.5,1.5):part('cube',(x,0,0),(.7,.75,.08),'muted')
    elif k=='server':
        part('cube',(0,0,0),(1,.7,1.35))
        for z in (-.7,0,.7):part('cube',(0,-.72,z),(.7,.03,.09),'gold')
    elif k=='link':
        vec=Vector(a['end'])-Vector(a['at'])
        rod=part('cylinder',vec/2,(.035,.035,vec.length/2))
        rod.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
    elif k=='label':
        bpy.ops.object.text_add();o=bpy.context.object;o.parent=root;o.rotation_euler.x=math.pi/2
        o.data.body=a['text'];o.data.align_x='CENTER';o.data.size=.72;o.data.materials.append(material('ink'))
    elif k in ('arrow','line','axes','grid'):
        part('cube',(0,0,0),(1,.05,.09))
        if k=='arrow':
            tip=part('cone',(.82,0,0),(.27,.27,.48));tip.rotation_euler.y=math.pi/2
        if k in ('axes','grid'):part('cube',(-.9,0,.8),(.07,.05,.9))
        if k=='grid':
            for t in (-.5,0,.5,1):part('cube',(t,0,.1),(.025,.03,1));part('cube',(0,0,t),(1,.03,.025))
    elif k=='polygon':
        verts=[(x*2-1,0,1-y*2) for x,y in a['points']]
        geom=bpy.data.meshes.new('cut shape');geom.from_pydata(verts,[],[tuple(range(len(verts)))])
        o=bpy.data.objects.new('cut shape',geom);scene.collection.objects.link(o);o.parent=root;geom.materials.append(material(role))
    elif k in ('planet','sphere','cube','cone','cylinder'):part('sphere' if k=='planet' else k,(0,0,0),(1,1,1))
    else:raise ValueError('Unknown asset '+k)
    base=[1,1,1] if k=='link' else a['size']
    root.location=a['at'];root.scale=base
    for prop in ('location','scale','rotation_euler'):root.keyframe_insert(data_path=prop,frame=1)
    for pose in a['poses']:
        f=1+round(pose['t']*(cfg['poses']-1))
        if 'at' in pose:root.location=pose['at'];root.keyframe_insert(data_path='location',frame=f)
        if 'turn' in pose:root.rotation_euler.y=math.radians(-pose['turn']);root.keyframe_insert(data_path='rotation_euler',frame=f)
        if 'stretch' in pose or 'scale' in pose:
            root.scale=[u*v for u,v in zip(base,pose.get('stretch',[pose.get('scale',1)]*3))];root.keyframe_insert(data_path='scale',frame=f)
    return root

roots={a['id']:build(a) for a in cfg['actors']}
if cfg['stage']!='bare':mesh('cube',(0,1,-.34),(30,30,.22),'floor')
if cfg['stage']=='plinth':mesh('cylinder',(0,0,-.11),(3.8,2.7,.11),'muted')
def light(pos,energy,size):
    bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object
    o.data.energy=energy;o.data.size=size;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
light((-4,-5,7),700,6 if cfg['lighting']=='softbox' else 3);light((4,3,5),480,4)
shot=cfg['shot']
bpy.ops.object.camera_add()
cam=bpy.context.object;scene.camera=cam
cam.data.type='ORTHO' if cfg['camera']=='orthographic' else 'PERSP'
cam.data.ortho_scale=6.8
for f,x,z,lens in [(1,-.45,4.8,39),(cfg['poses'],.45,4.6,41)]:
    cam.location=(x,-8.6,z) if shot!='overhead' else (x,-1.9,8)
    if shot=='tracking':cam.location.x=x*1.6
    if shot in ('macro','close'):cam.location.y=-7.6
    if shot=='reveal':cam.location.z+=.6*(1-f/cfg['poses'])
    cam.rotation_euler=(Vector((cam.location.x*.14,0,.95))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=f)
    cam.data.keyframe_insert(data_path='lens',frame=f)
scene.frame_start=1;scene.frame_end=cfg['poses']
from bpy_extras.object_utils import world_to_camera_view
report=[]
for f in (1,max(1,cfg['poses']//2),cfg['poses']):
    scene.frame_set(f)
    for name,root in roots.items():
        pos=world_to_camera_view(scene,cam,root.matrix_world.translation)
        if pos.z<=0 or not -.03<=pos.x<=1.03 or not -.03<=pos.y<=1.03:
            report.append(dict(frame=f,actor=name,center=list(pos)))
if cfg.get('framing_report'):Path(cfg['framing_report']).write_text(json.dumps(dict(outside_centers=report)))
if report:raise ValueError('Camera misses actor center: '+str(report[:3]))
bpy.ops.render.render(animation=True)
