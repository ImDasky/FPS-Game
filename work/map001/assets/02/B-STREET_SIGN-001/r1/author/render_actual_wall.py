"""Actual selected original near Wicklow architecture source with exact registered PBR plus actual Vellwick Row plaque."""
from pathlib import Path
import sys,json,hashlib,bpy
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];R=Path(args[0]).resolve();H=Path(args[1]).resolve();views=args[2:];s=bpy.context.scene
reg=json.loads((R/'proof/registered-wall-visual-stock.json').read_text());obs=[o for o in bpy.data.objects if o.type=='MESH'];assert len(obs)==12 and sum(len(o.data.polygons)for o in obs)==5880
for o in obs:o.location+=Vector((2.,-.25,2.66))
for q in reg['material_bodies']:
 p=H/q['filename']if q['filename'].endswith('.tres')else H/'textures'/q['filename'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
def mat(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m,b,n
def tx(nt,n,cs):
 a=nt.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(H/'textures'/n),check_existing=True);a.image.colorspace_settings.name=cs;return a
mats={}
for fam in ('Plaster_Painted','Stone_Plinth'):
 m,b,n=mat('Exact original Wicklow '+fam,(.4,.4,.4),.7);prefix='TEX_URB_'+fam+'_001_'
 n.links.new(tx(n,prefix+'BaseColor.png','sRGB').outputs[0],b.inputs['Base Color']);n.links.new(tx(n,prefix+'Roughness.png','Non-Color').outputs[0],b.inputs['Roughness'])
 nm=n.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1.;n.links.new(tx(n,prefix+'NormalGL.png','Non-Color').outputs[0],nm.inputs['Color']);n.links.new(nm.outputs[0],b.inputs['Normal']);mats[fam]=m
for q in reg['mesh_bodies']:
 f=H/'assets/map001/architecture/A-WALL-008'/q['filename'];assert hashlib.sha256(f.read_bytes()).hexdigest()==q['sha256']
 before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y')
 for o in set(bpy.data.objects)-before:
  if o.type=='MESH':o.data.materials.clear();o.data.materials.append(mats['Plaster_Painted'if 'SplayedOpeningShell'in q['filename']else 'Stone_Plinth'])
floor,_,_=mat('Diagnostic ground only',(.24,.24,.22),.83);bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.0003));bpy.context.object.data.materials.append(floor)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,e,w,h,c,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t)
world=bpy.data.worlds.new('Overcast daylight');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.73,.78,.82,1);world.node_tree.nodes['Background'].inputs[1].default_value=.44;s.world=world
area('Broad daylight',(0,-3.4,4.8),405,2.4,2.4,(1,.95,.9),(2,-.48,2.68))
area('Courtyard bounce',(4.7,-1.6,2.0),95,1.8,1.5,(.86,.94,1),(2,-.47,2.66))
cam=bpy.data.cameras.new('Actual selected source assembly camera');o=bpy.data.objects.new('Actual source camera',cam);s.collection.objects.link(o);s.camera=o;cam.clip_start=.02
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=128;s.cycles.adaptive_threshold=.015;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'wall-player-eye':((2.24,-1.87,1.65),(2,-.27,2.66),54,660,540),
       'wall-legibility-close':((2.10,-1.22,2.56),(2,-.27,2.66),48,720,440),
       'wall-oblique-seating':((3.04,-.83,2.71),(2,-.27,2.66),52,690,470)}
for name in views:
 p,t,l,w,h=poses[name];o.location=p;aim(o,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(R/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('VELLWICK_ACTUAL_WALL',name,flush=True)
