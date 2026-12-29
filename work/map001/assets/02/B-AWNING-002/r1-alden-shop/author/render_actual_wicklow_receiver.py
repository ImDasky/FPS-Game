"""Actual selected original Wicklow architecture source meshes and exact PBR inputs + actual current Alden canopy; no claim of full native scene or GPU parity."""
from pathlib import Path
import sys,json,hashlib,bpy
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];R=Path(args[0]).resolve();host=Path(args[1]).resolve();s=bpy.context.scene
reg=json.loads((R/'proof/actual-wicklow-visual-receiver.json').read_text());obs=[o for o in bpy.data.objects if o.type=='MESH'];assert len(obs)==18 and sum(len(o.data.polygons)for o in obs)==3244
for o in obs:o.location+=Vector((2.,-.25,2.90))
for a in reg['material_bodies']:
 p=host/a['filename']if a['filename'].endswith('.tres')else host/'textures'/a['filename'];assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']
def mat(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m,b,n
def tx(nt,name,cs):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(host/'textures'/name),check_existing=True);n.image.colorspace_settings.name=cs;return n
mats={}
for fam in ('Plaster_Painted','Stone_Plinth'):
 m,b,n=mat('Exact registered Wicklow '+fam,(.4,.4,.4),.7);prefix='TEX_URB_'+fam+'_001_'
 n.links.new(tx(n,prefix+'BaseColor.png','sRGB').outputs[0],b.inputs['Base Color'])
 n.links.new(tx(n,prefix+'Roughness.png','Non-Color').outputs[0],b.inputs['Roughness'])
 nm=n.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1.;n.links.new(tx(n,prefix+'NormalGL.png','Non-Color').outputs[0],nm.inputs['Color']);n.links.new(nm.outputs[0],b.inputs['Normal']);mats[fam]=m
# Original AO inputs verified but not multiplied into color; actual raytraced contact shadows. No native shading parity claim.
for row in reg['mesh_bodies']:
 f=host/'assets/map001/architecture/A-WALL-008'/row['filename'];assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
 before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y')
 for obj in set(bpy.data.objects)-before:
  if obj.type=='MESH':
   obj.data.materials.clear();obj.data.materials.append(mats['Plaster_Painted' if 'SplayedOpeningShell' in row['filename']else 'Stone_Plinth'])
floor,_,_=mat('Separate diagnostic ground only',(.20,.22,.20),.84)
bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.0002));bpy.context.object.data.materials.append(floor)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,w,sx,sy,c,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=w;d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t)
world=bpy.data.worlds.new('Soft actual source receiving light');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.73,.78,.83,1);world.node_tree.nodes['Background'].inputs[1].default_value=.33;s.world=world
area('Broad daylight',(0,-3.7,4.8),380,2.4,2.4,(1,.96,.90),(2,-.6,2.7));area('Courtyard bounce',(4.7,-1.4,2.6),150,1.9,1.6,(.88,.94,1),(2,-.4,2.68))
cam=bpy.data.cameras.new('Actual assembled source view');o=bpy.data.objects.new('Actual assembled source camera',cam);s.collection.objects.link(o);s.camera=o;cam.clip_start=.02
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=132;s.cycles.adaptive_threshold=.015;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'wicklow-actual-upper-fit':((3.18,-2.45,2.50),(2,-.52,2.72),48,670,520),'wicklow-actual-player-eye':((3.09,-2.60,1.65),(2,-.38,2.53),45,670,560)}
for k,(p,t,l,w,h)in poses.items():
 o.location=p;aim(o,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;(R/'previews').mkdir(exist_ok=True);s.render.filepath=str(R/'previews'/(k+'.png'));bpy.ops.render.render(write_still=True);print('ALDEN_ACTUAL_WICKLOW_MESH_RENDER',k,flush=True)
