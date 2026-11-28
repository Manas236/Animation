"""Executed inside Blender. Bake original orthographic model views on transparent film."""
import math
import sys
from pathlib import Path

import bpy

out = Path(sys.argv[-1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 3
scene.cycles.use_denoising = False
scene.render.resolution_x = scene.render.resolution_y = 160
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.world.color = (.35, .35, .35)
bpy.ops.object.camera_add(location=(0, -6, 3))
camera = bpy.context.object
camera.rotation_euler = (-camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 2.8
scene.camera = camera
bpy.ops.object.light_add(type="AREA", location=(-3, -4, 5))
light = bpy.context.object
light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
light.data.energy = 650
light.data.shape = "DISK"
light.data.size = 4
for style in ("clay_stopmotion", "lowpoly_3d"):
    if style == "clay_stopmotion":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
        bpy.ops.object.shade_smooth()
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1)
    obj = bpy.context.object
    obj.scale = (1.06, .87, .95)
    mat = bpy.data.materials.new(style)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.94, .33, .09, 1)
    shader.inputs["Roughness"].default_value = .88
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 26
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .2
    mat.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    mat.node_tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    obj.data.materials.append(mat)
    for pose in range(8):
        obj.rotation_euler.z = pose * math.tau / 8
        scene.render.filepath = str(out / f"{style}-{pose}.png")
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(obj, do_unlink=True)

if '--studio-motion' in sys.argv:
    # Render a true 90-frame camera sequence in addition to the reusable atlas.
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.49,segments=24,ring_count=12)
    primary=bpy.context.object
    primary.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_ico_sphere_add(radius=.18,subdivisions=1)
    satellite=bpy.context.object
    scene.render.film_transparent=False
    scene.render.resolution_x=160
    scene.render.resolution_y=240
    camera.data.ortho_scale=4.2
    for f in range(1,91):
        a=math.tau*(f-1)/90
        satellite.location=(1.02*math.cos(a),.65*math.sin(a),.12)
        satellite.keyframe_insert(data_path='location',frame=f)
    scene.frame_start=1
    scene.frame_end=90
    scene.render.fps=30
    scene.render.filepath=str(out/'motion'/'frame-')
    bpy.ops.render.render(animation=True)
