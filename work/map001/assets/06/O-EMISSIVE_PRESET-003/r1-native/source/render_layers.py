"""Render actual original 3D native source meshes for the detached screen-transmission material. This is a CPU source-equation witness, not native framebuffer evidence. Batch one camera at a time."""
from pathlib import Path
import bpy,sys,os,math,hashlib,json
from mathutils import Vector,Matrix
import numpy as np
r=Path(__file__).resolve().parents[1];q=r/'production/inspection';m=r/'production/material';ev=r/'evidence'
lab=os.environ.get('ETCH_CAMERA','front');study=int(os.environ.get('ETCH_STUDY','0'));tag=('study-' if study else 'final-')+lab;out=r/'fixture'/('render-'+tag);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24 if study else 104
sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.035 if study else .018
sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
sc.render.resolution_x=416 if study else 800;sc.render.resolution_y=256 if study else 492;sc.render.resolution_percentage=100
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('ESH_THREADS',4))
sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='16';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.exr_codec='ZIP';sc.view_settings.view_transform='AgX';sc.render.film_transparent=True
world=bpy.data.worlds.new('diffuse reference studio');sc.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.60,.669,.74,1);world.node_tree.nodes['Background'].inputs[1].default_value=.31
def camera(pos,target,name,lens):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos
 forward=(Vector(target)-o.location).normalized();right=forward.cross(Vector((0,1,0))).normalized();up=right.cross(forward).normalized();o.rotation_euler=Matrix((right,up,-forward)).transposed().to_euler();d.lens=lens;d.sensor_width=36;d.clip_start=.004;d.clip_end=6;return o
if lab=='front':cam=camera((.013,.013,.448),(.0,.0,-.009),'unmoved front camera',51.)
elif lab=='return':cam=camera((.226,.055,.319),(.017,.0,-.008),'oblique 6mm end',52.)
elif lab=='service':cam=camera((.034,.048,.406),(.0,-.001,-.012),'original Rook mug behind a privacy sample',53.)
elif lab=='macro':cam=camera((.010,-.014,.173),(-.058,.006,-.004),'etched reveal macro',64.)
else:raise ValueError(lab)
sc.camera=cam
def srgb(x):return ((x+.055)/1.055)**2.4 if x>.04045 else x/12.92
def lin(c):return tuple(srgb(x) for x in c)
def area(label,pos,target,e,w,h):
 d=bpy.data.lights.new(label,'AREA');d.energy=e;d.shape='RECTANGLE';d.size=w;d.size_y=h
 o=bpy.data.objects.new(label,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
area('long upper return',(-.16,.20,.21),(.01,0,-.023),1.78,.27,.072);area('vertical opposite softbox',(.26,.12,.19),(.0,-.015,-.02),.72,.075,.24)
def mat(name,color,rough):
 p=bpy.data.materials.new(name);p.use_nodes=True;s=p.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*lin(color),1);s.inputs['Roughness'].default_value=rough;return p
def loadobj(path,ob):
 p=[];uv=[];no=[];faces=[];nids=[];uids=[]
 for line in path.read_text().splitlines():
  z=line.split()
  if not z:continue
  if z[0]=='v':p.append(tuple(map(float,z[1:])))
  elif z[0]=='vt':uv.append(tuple(map(float,z[1:3])))
  elif z[0]=='vn':no.append(tuple(map(float,z[1:])))
  elif z[0]=='f':
   ts=[a.split('/') for a in z[1:]];faces.append([int(a[0])-1 for a in ts]);uids+=([int(a[1])-1 for a in ts] if ts[0][1] else []);nids.extend([int(a[2])-1 for a in ts])
 me=bpy.data.meshes.new(ob);me.from_pydata(p,[],faces);me.update()
 if uv:
  layer=me.uv_layers.new(name='Exact native OBJ indexed XY UV')
  for f in me.polygons:
   for k in f.loop_indices:layer.data[k].uv=uv[uids[k]]
 for f in me.polygons:f.use_smooth=True
 me.normals_split_custom_set([no[i] for i in nids])
 o=bpy.data.objects.new(ob,me);sc.collection.objects.link(o);return o
panel=loadobj(q/'infill_coupon_256x128x6.obj','actual 256mm etched infill');base=loadobj(q/'folded_louver_witness.obj','original folded louver temporary');base.hide_render=True
chart=bpy.data.images.load(str(m/'TX_URB_Etched_IvoryInfill_Mask.png'));chart.colorspace_settings.name='Non-Color'
def shbase(label,kind):
 p=bpy.data.materials.new(label);p.use_nodes=True;t=p.node_tree;t.nodes.clear()
 endpoint=t.nodes.new('ShaderNodeOutputMaterial');s=t.nodes.new(kind);t.links.new(s.outputs[0],endpoint.inputs[0])
 tnode=t.nodes.new('ShaderNodeTexImage');tnode.image=chart;tnode.extension='EXTEND';tnode.interpolation='Linear'
 sep=t.nodes.new('ShaderNodeSeparateColor');t.links.new(tnode.outputs[0],sep.inputs[0])
 return p,t,s,tnode,sep
def connect(t,v,input):
 if isinstance(v,(list,tuple)):input.default_value=v
 elif isinstance(v,(int,float)):input.default_value=v
 else:t.links.new(v,input)
def mathn(t,op,a,b):n=t.nodes.new('ShaderNodeMath');n.operation=op;connect(t,a,n.inputs[0]);connect(t,b,n.inputs[1]);return n.outputs[0]
def colscale(t,c,f):
 n=t.nodes.new('ShaderNodeVectorMath');n.operation='SCALE';connect(t,c,n.inputs[0]);connect(t,f,n.inputs[3]);return n.outputs[0]
def colmix(t,c1,c2,f):
 n=t.nodes.new('ShaderNodeMixRGB');n.blend_type='MIX';connect(t,f,n.inputs[0]);connect(t,c1,n.inputs[1]);connect(t,c2,n.inputs[2]);return n.outputs[0]
p,t,s,tex,ch=shbase('derived diffuse and Fresnel of actual native shield','ShaderNodeBsdfPrincipled')
B=ch.outputs[2];G=ch.outputs[1]
n=t.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';connect(t,B,n.inputs['Value']);n.inputs['From Min'].default_value=.02;n.inputs['From Max'].default_value=.32;n.inputs['To Min'].default_value=1.;n.inputs['To Max'].default_value=0.;rim=n.outputs['Result']
nontrans=mathn(t,'SUBTRACT',1.,B);strength=mathn(t,'ADD',.15,mathn(t,'MULTIPLY',G,.85))
frost=colscale(t,lin((.61,.66,.66)),strength);body=colmix(t,frost,(*lin((.322,.335,.341)),1),rim);connect(t,colscale(t,body,nontrans),s.inputs['Base Color'])
raw=mathn(t,'ADD',.14,mathn(t,'MULTIPLY',G,.4));rr=mathn(t,'ADD',raw,mathn(t,'MULTIPLY',rim,mathn(t,'SUBTRACT',.47,raw)));connect(t,rr,s.inputs['Roughness']);s.inputs['IOR'].default_value=1.43;bodymat=p
p,t,s,tex,sep=shbase('actual front chart aov','ShaderNodeEmission');connect(t,tex.outputs[0],s.inputs['Color']);chartmat=p
p,t,s,tex,sep=shbase('actual front UV aov','ShaderNodeEmission');uv=t.nodes.new('ShaderNodeTexCoord');connect(t,uv.outputs['UV'],s.inputs['Color']);uvmat=p
# Opaque background conditions read from same editable contract used by the native two detached test sets.
data=json.loads((q/'optical_witness_dimensions.json').read_text());groups={};mats={k:mat(k,c,.63 if 'Plate' in k else .34) for k,c in data['field_palette'].items()}
for letter in ['A','B']:
 prm=data[letter];grp=[]
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,data['plate_z']));o=bpy.context.object;o.name='actual '+letter+' host plate';o.dimensions=(data['width'],data['height'],data['depth']);o.data.materials.append(mats[letter+'_Plate']);grp.append(o)
 for i,x in enumerate(prm['centers_x_m']):
  o=bpy.data.objects.new('actual '+letter+' fold '+str(i),base.data);sc.collection.objects.link(o);o.location=(x,0,prm['z_m']);o.rotation_euler.z=math.radians(prm['tilt_about_z_deg'])
  if not o.data.materials:o.data.materials.append(mats[letter+'_Folds'])
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=mats[letter+'_Folds'];grp.append(o)
 groups[letter]=grp
# Real existing project object in a third, optional holdout. No source rescale or new prop; 114x86mm mug is placed behind the material on a neutral support. This is a tabletop optical test, not a fitted building.
donorpins={}
if lab=='service':
 import os
 chunk=Path(os.environ['ROOK_R3_ROOT']).resolve()
 witness=loadobj(chunk/'meshes/SM_RookMug_Near.obj','original Rook R3 native Near')
 # The original mark faces -Z and the handle +X. Rotate sufficiently to show both rather than transfer new art.
 witness.location=(-.003,-.051,-.078);witness.rotation_euler.y=math.radians(157.)
 p=mat('source Rook actual original atlas',(.28,.38,.32),.32);t=p.node_tree;bs=t.nodes.get('Principled BSDF')
 for field,text,node_input in [('BaseColor','sRGB','Base Color'),('Roughness','Non-Color','Roughness'),('NormalGL','Non-Color','Normal')]:
  fname=chunk/('textures/RookMug_'+field+'.png');tx=t.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(fname));tx.image.colorspace_settings.name=text
  if field=='NormalGL':
   normalnode=t.nodes.new('ShaderNodeNormalMap');t.links.new(tx.outputs[0],normalnode.inputs['Color']);t.links.new(normalnode.outputs[0],bs.inputs[node_input])
  elif field=='Roughness':
   cc=t.nodes.new('ShaderNodeSeparateColor');t.links.new(tx.outputs[0],cc.inputs[0]);t.links.new(cc.outputs[0],bs.inputs[node_input])
  else:t.links.new(tx.outputs[0],bs.inputs[node_input])
 witness.data.materials.append(p)
 for pp in [chunk/'meshes/SM_RookMug_Near.obj',chunk/'RookStoneware.tres',*sorted((chunk/'textures').glob('*.png'))]:donorpins[str(pp.relative_to(chunk))]=hashlib.sha256(pp.read_bytes()).hexdigest()
 bpy.ops.mesh.primitive_cube_add(size=1,location=(.0,-.055,-.092));shelf=bpy.context.object;shelf.name='detached neutral support only';shelf.dimensions=(.302,.008,.139);shelf.data.materials.append(mat('warehouse shelf neutral',(.35,.296,.233),.62))
 # Real rear board behind the prop, not the original near louver backplane.
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.020,-.172));board=bpy.context.object;board.name='muted study wall';board.dimensions=(.752,.57,.006);board.data.materials.append(mat('clean weathered warm grey',(.49,.47,.445),.87))
 groups['A']=groups['A']+[];groups['C']=[witness,shelf,board]
# A backdrop outside the test receiver: not affecting the transmission proof area. Physical contact is not asserted.
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,-.09));studio=bpy.context.object;studio.name='studio backing outside host';studio.data.materials.append(mat('studio only',(.31,.315,.30),.84))
steps=[];sh=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for name in (['backA','backB','body','chart','UV'] if lab=='front' else ['backC','body','chart','UV'] if lab=='service' else ['backA','body','chart','UV']):
 panel.hide_render=name.startswith('back');studio.hide_render=(not panel.hide_render) or lab=='service'
 if not panel.hide_render:
  panel.data.materials.clear();panel.data.materials.append({'body':bodymat,'chart':chartmat,'UV':uvmat}[name])
 for l,g in groups.items():
  for o in g:o.hide_render=(name!='back'+l)
 sc.cycles.samples=12 if name in ['chart','UV'] else (24 if study else 104)
 f=out/(name+'.exr');sc.render.filepath=str(f);bpy.ops.render.render(write_still=True);steps.append(dict(layer=name,sha256=sh(f),samples_max=sc.cycles.samples))
(out/'pass-receipt.json').write_text(json.dumps({'source_geometry':{f.name:sh(f) for f in [q/'infill_coupon_256x128x6.obj',q/'folded_louver_witness.obj',m/'TX_URB_Etched_IvoryInfill_Mask.png',q/'optical_witness_dimensions.json']},'additional_native_Rook_r3_donor_inputs':donorpins,'renderer':'Cycles CPU; no denoising','size':[sc.render.resolution_x,sc.render.resolution_y],'camera_position':list(cam.location),'passes':steps},indent=2)+'\n')
print('ETCH_LAYERS_READY '+tag)
