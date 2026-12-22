"""Controlled Blender comparison. Use factory startup, from inside the package."""
import bpy, numpy as np, math, sys, json
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
argv=sys.argv[sys.argv.index('--')+1:]
kind=argv[0]; w=int(argv[1]); samples=int(argv[2]); outdir=Path(argv[3]).resolve()
outdir.mkdir(parents=True,exist_ok=True)
if kind=='old':
    bpy.ops.wm.open_mainfile(filepath=str(here/'data/Depot-03.blend'))
    for obj in list(bpy.context.scene.objects):
        if not obj.name.startswith(('Mortar backing','Unit shells')):bpy.data.objects.remove(obj,do_unlink=True)
elif kind=='transfer':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(here/'transfer/Depot-Relief.glb'))
    part=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    counts=json.loads((here/'transfer/result.json').read_text())
    assert len(part.data.polygons)==counts['triangles']
    assert len(part.data.vertices)==counts['vertices']
    assert len(part.data.materials)==1
    part.location=(.2,0,1.2)
    bpy.context.view_layer.update()
    assert abs(part.dimensions.x-1.2)<.0001 and abs(part.dimensions.z-.9)<.0001
    assert len(bpy.data.images)>=3 and all(tuple(i.size)==(2400,1800) for i in bpy.data.images if i.type=='IMAGE')
    print('glTF reload passed:',len(part.data.vertices),len(part.data.polygons),tuple(part.dimensions),flush=True)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    exec((here/'mesh.py').read_text())
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.cycles.samples=samples
sc.cycles.use_denoising=False
sc.cycles.max_bounces=2
sc.cycles.use_adaptive_sampling=False
sc.cycles.seed=44
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=0
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.resolution_x=w
sc.render.resolution_y=round(w*.625)
sc.world=bpy.data.worlds.new('Sky fill')
sc.world.color=(.44,.53,.68)
def point(obj,t):
    obj.rotation_euler=(Vector(t)-obj.location).to_track_quat('-Z','Y').to_euler()
def cam(name,pos,target,lens):
    bpy.ops.object.camera_add(location=pos)
    c=bpy.context.object;c.name=name
    c.data.lens=lens;c.data.clip_start=.005;c.data.clip_end=100
    point(c,target)
    return c
T=(.864,0,1.60)
main=cam('A  •  Brickwork', (1.313,-1.22,1.776),T,61)
close=cam('B  •  Pinned detail', (1.188,-.52,1.645),(1.002,0,1.571),64)
grazing=cam('C  •  Along the wall',(.286,-.33,1.712),(.788,0,1.594),86)
raking=cam('D  •  Relief review',(.246,-.238,1.712),(.788,0,1.594),86)
sc.camera=main
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object;sun.name='Key  •  Change direction'
sun.data.energy=7.25;sun.data.angle=math.radians(8);sun.data.color=(1,.847,.706)
def key(sign):
    sun.location=(T[0]+sign*1.8,-.82,T[2]+1.45)
    point(sun,T)
key(-1)
clay=bpy.data.materials.new('Diagnostic  •  Neutral plaster')
clay.use_nodes=True;clay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.32,.32,.32,1)
clay.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.9
clay.use_fake_user=True
bpy.ops.object.select_all(action='DESELECT')
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL'
        a.spaces.active.overlay.show_overlays=False
if 'save' in argv:
    sc.render.filepath='//'+kind+'-main.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(outdir/(kind+'-patch.blend')),compress=True)
for mode in argv[4:]:
    if mode=='save':continue
    sc.camera=raking if 'raking' in mode else close if 'close' in mode else grazing if 'grazing' in mode else main
    key(1 if 'right' in mode else -1)
    sc.view_layers[0].material_override=clay if 'clay' in mode else None
    sc.render.filepath=str(outdir/(kind+'-'+mode+'.png'))
    bpy.ops.render.render(write_still=True)
