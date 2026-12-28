"""Photograph the genuine native Fenwick OBJ files with the production PBR PNGs. CPU Cycles source inspection, not a Godot framebuffer. Each photograph uses separate lights, no 2D painted relief, texture overlays or generative images."""
import bpy,json,sys,math,os as _os
from pathlib import Path
from mathutils import Vector
ix=sys.argv.index('--');R=Path(sys.argv[ix+1]).resolve();shots=sys.argv[ix+2:];P=R/'production';A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-002';cfg=json.loads((R/'proof/finish-roles.json').read_text());geo=json.loads((R/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
def base(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;return m,b,nt
def tex(nt,p,space):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/p),check_existing=True);n.image.colorspace_settings.name=space;n.extension='REPEAT';n.interpolation='Linear';return n.outputs['Color']
mats={}
for k,role in cfg.items():
 m,b,nt=base(role['description'],tuple(role['base_multiplier_linear']),role['roughness_multiplier']);mats[k]=m;b.inputs['Metallic'].default_value=role['metallic'];t=role['texture_paths']
 for sk,ch in [('BaseColor','Base Color'),('Roughness','Roughness'),('Metallic','Metallic')]:
  if sk in t:nt.links.new(tex(nt,t[sk],('sRGB' if sk=='BaseColor' else 'Non-Color')),b.inputs[ch])
 if 'NormalGL' in t:
  nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=role['normal_scale'];nt.links.new(tex(nt,t['NormalGL'],'Non-Color'),nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
clay,_,_=base('Neutral textureless solid: no bump normal roughness images',(.39,.39,.39,1),.67)
wire,wb,wn=base('Wireframe genuine topology',(.12,.18,.18,1),.8);fac=wn.nodes.new('ShaderNodeWireframe');fac.use_pixel_size=True;fac.inputs['Size'].default_value=.55;mix=wn.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.60,.61,.57,1);mix.inputs[2].default_value=(.03,.04,.04,1);wn.links.new(fac.outputs[0],mix.inputs[0]);wn.links.new(mix.outputs[0],wb.inputs['Base Color'])
objs={};count=0
for role in cfg:
 before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/('SM_Fenwick_'+role+'_Near.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
 os=[o for o in set(bpy.data.objects)-before if o.type=='MESH'];objs[role]=os
 for o in os:o.data.materials.clear();o.data.materials.append(mats[role]);count+=len(o.data.polygons)
assert count==geo['Near']['triangles'],count
ground,_,_=base('Neutral stage not an inventory asset',(.18,.184,.176,1),.83);bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.00005));bpy.context.object.data.materials.append(ground)
def aim(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,trgt,w,sz,col,sy=None):
 d=bpy.data.lights.new(n,'AREA');d.shape='DISK' if sy is None else 'RECTANGLE';d.energy=w;d.size=sz
 if sy is not None:d.size_y=sy
 d.color=col;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=pos;aim(o,trgt);return o
s=bpy.context.scene;wo=bpy.data.worlds.new('Open inspection room');s.world=wo;wo.use_nodes=True;bg=wo.node_tree.nodes['Background'];bg.inputs[0].default_value=(.66,.70,.77,1);bg.inputs[1].default_value=.26
keys=[area('Long broad warm key',(-1.47,-1.05,2.31),(0,0,.52),190,1.65,(1,.944,.87),1.14),area('Soft blue sky return',(1.13,.87,1.95),(0,0,.54),94,1.4,(.84,.92,1)),area('Tall reflected aperture',(-1.18,.61,1.05),(0,0,.60),34,.46,(1,.97,.91),1.40)]
cam=bpy.data.cameras.new('Calibrated perspective camera');cam.clip_start=.004;eye=bpy.data.objects.new('Source inspection view',cam);bpy.context.collection.objects.link(eye);s.camera=eye;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=160;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.render.resolution_x=800;s.render.resolution_y=810;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
tr=[('beauty',(.58,-1.38,1.21),(0,0,.397),58),('alternate',(-.96,.90,.91),(0,0,.40),53),('neutral',(0,-1.63,1.01),(0,0,.403),61),('rim-close',(.397,-.484,.946),(.022,-.069,.721),55),('cast-close',(.215,-.536,.555),(.016,-.165,.43),65),('clay',(.58,-1.38,1.21),(0,0,.397),58),('wire',(.70,-1.57,1.12),(0,0,.397),62),('first-person',(-.68,-1.13,1.61),(0,0,.42),52)]
for k in shots:
 if k=='pack':
  # Source geometry + shaders only, no external paths required. Save as LFS/Library if explicitly scheduled.
  bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'Fenwick_Source_R1.blend'),compress=True);continue
 spec=next(i for i in tr if i[0]==k);eye.location=spec[1];aim(eye,spec[2]);cam.lens=spec[3]
 for j,os in objs.items():
  for o in os:o.data.materials[0]=clay if k=='clay' else wire if k=='wire' else mats[j]
 if k=='clay':
  keys[0].location=(-1.95,-.39,.95);aim(keys[0],(0,0,.4))
 else:
  keys[0].location=(-1.47,-1.05,2.31);aim(keys[0],(0,0,.52))
 destination=Path(_os.environ.get('FENWICK_CAPTURE_DIR',str(R/'previews')));destination.mkdir(parents=True,exist_ok=True);s.render.filepath=str(destination/(k+'.png'));bpy.ops.render.render(write_still=True);print('FENWICK_ACTUAL_CPU_FRAME',k,count,flush=True)
