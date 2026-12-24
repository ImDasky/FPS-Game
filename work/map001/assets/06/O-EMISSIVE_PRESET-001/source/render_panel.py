"""Actual authored material properties read from delivered .tres, mapped onto actual
coupon OBJ. Blender CPU display only, no native GI or Godot renderer claim."""
import bpy,os,re
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;world=bpy.data.worlds.new('Neutral stage ambient');scene.world=world
world.use_nodes=True;bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.82,.84,.86,1)
bg.inputs[1].default_value=.13
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=128;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.014;scene.cycles.max_bounces=4
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.resolution_x=740;scene.render.resolution_y=500
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
def place(v):return Vector((v[0],-v[2],v[1]))
def linear(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def get_col(s):
    v=[float(x) for x in re.search(r'Color\(([^)]+)',s).group(1).split(',')]
    return tuple(linear(x) for x in v[:3])
def fields(p):return {k:v for k,v in [line.strip().split(' = ',1) for line in p.read_text().splitlines() if ' = ' in line]}
props=fields(root/'production/MAT_URB_InteriorSoftPanel_001.tres')
def make(n,c,r,met=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;node=m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*c,1);node.inputs['Roughness'].default_value=r;node.inputs['Metallic'].default_value=met
    return m
def set_cam(obj,pt,at,mm):
    obj.location=place(pt);obj.rotation_euler=(place(at)-obj.location).to_track_quat('-Z','Y').to_euler();obj.data.lens=mm;obj.data.clip_start=.01
def cube(n,pt,dim,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=place(pt));o=bpy.context.object;o.name=n;o.scale=(dim[0],dim[2],dim[1]);o.data.materials.append(mat);return o
# Diagnostic backdrop matches source native receiver geometry exactly.
wall=make('matte gray neutral receiving wall',tuple(linear(x) for x in (.30,.31,.29)),.85)
frame=make('charcoal diagnostic perimeter',tuple(linear(x) for x in (.13,.148,.143)),.53,.15)
cube('BackingWall',(0,1.60,-.05),(2.0,1.55,.1),wall)
cube('DiagnosticFrame',(0,1.62,.010),(.45,.176,.020),frame)
bpy.ops.wm.obj_import(filepath=str(root/'production/inspection/panel_coupon.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
obj=bpy.context.selected_objects[0];obj.name='ActualDiagnosticBeveledCoupon';obj.location+=place((0,1.62,.020))
m=make('Actual native neutral-low source property material',get_col(props['albedo_color']),float(props['roughness']),float(props['metallic']));obj.data.materials.clear();obj.data.materials.append(m)
bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(*get_col(props['emission']),1)
# Direct display-only emission gate in this companion prevents adding fabricated indirect
# illumination to wall/trim. Actual Godot GL indirect remains unmeasured.
nt=m.node_tree;lightpath=nt.nodes.new('ShaderNodeLightPath');multiply=nt.nodes.new('ShaderNodeMath');multiply.operation='MULTIPLY'
nt.links.new(lightpath.outputs['Is Camera Ray'],multiply.inputs[0]);nt.links.new(multiply.outputs[0],bs.inputs['Emission Strength'])
energy=float(props['emission_energy_multiplier'])
cd=bpy.data.cameras.new('ActualCouponReviewCamera');cam=bpy.data.objects.new('ActualCouponReviewCamera',cd);scene.collection.objects.link(cam);scene.camera=cam
set_cam(cam,(.28,1.53,1.04),(0,1.62,.025),65)
def render(n,value):
    multiply.inputs[1].default_value=value
    scene.render.filepath=str(root/'previews'/n)
    bpy.ops.render.render(write_still=True)
render('01-dim-preset-on.png',energy)
render('02-dim-preset-off.png',0)
render('03-dim-overbright-negative.png',1.6)
bg.inputs[1].default_value=.55
render('04-neutral-preset-on.png',energy)
render('05-neutral-preset-off.png',0)
print('Actual delivered .tres display colour/roughness and emission strength sampled in Blender; sample-only diagnostic geometry; no native pixels or GI.')
