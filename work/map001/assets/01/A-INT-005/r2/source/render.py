"""Blender Cycles CPU actual original Godot native geometry both installed poses; not a game screenshot. Same source UV/normal, no invented hardware or decals."""
from pathlib import Path
import sys,math,json,hashlib
import bpy
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];raw,host,out=map(Path,a[:3]);out.mkdir(parents=True,exist_ok=True);ix=a[3].split(',');spp=int(a[4]);px=int(a[5])
def vec(p):return Vector((p[0],-p[2],p[1]))
def move(p,d):return tuple(a+b for a,b in zip(p,d))
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.014 if spp<90 else .011;s.cycles.max_bounces=8;s.cycles.transmission_bounces=6;s.cycles.seed=5005;s.cycles.use_light_tree=True
s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=px;s.render.resolution_y=round(px*.72);s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.exposure=0.15
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
W=bpy.data.worlds.new('Concrete storefront daylight');W.use_nodes=True;b=W.node_tree.nodes['Background'];b.inputs[0].default_value=(.43,.53,.68,1);b.inputs[1].default_value=.34;s.world=W
def plain(n,c,rr=.62):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rr;return m
def maps(name,directory,prefix,strength,ao=True):
 m=plain(name,(.45,.43,.4));b=m.node_tree.nodes['Principled BSDF'];nodes=m.node_tree.nodes;links=m.node_tree.links;img={}
 for c in (['BaseColor','Roughness','NormalGL','AO'] if ao else ['BaseColor','Roughness','NormalGL']):
  f=directory/(prefix+c+'.png');im=bpy.data.images.load(str(f.resolve()),check_existing=True);im.colorspace_settings.name='sRGB' if c=='BaseColor' else 'Non-Color';n=nodes.new('ShaderNodeTexImage');n.name=c;n.image=im;img[c]=n
 links.new(img['BaseColor'].outputs[0],b.inputs['Base Color']);links.new(img['Roughness'].outputs[0],b.inputs['Roughness']);N=nodes.new('ShaderNodeNormalMap');N.inputs['Strength'].default_value=strength;links.new(img['NormalGL'].outputs[0],N.inputs['Color']);links.new(N.outputs[0],b.inputs['Normal']);return m

plaster=maps('Actual K-PLASTER-001',host/'textures','TEX_URB_Plaster_Painted_001_',1.0)
coating=maps('Actual A-DOOR_FRAME-002 low-relief baked enamel',host/'assets/map001/architecture/A-DOOR_FRAME-002/material','TEX_Frame_Powder_',.125,False)
charcoal=maps('Actual A-INT005 charcoal coat tint',host/'assets/map001/architecture/A-DOOR_FRAME-002/material','TEX_Frame_Powder_',.085,False)
nn=charcoal.node_tree.nodes;ll=charcoal.node_tree.links;b=nn['Principled BSDF'];mx=nn.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;mx.inputs[2].default_value=(.51,.54,.52,1);ll.new(nn['BaseColor'].outputs[0],mx.inputs[1]);ll.new(mx.outputs[0],b.inputs['Base Color']);rr=nn.new('ShaderNodeMath');rr.operation='MULTIPLY';rr.inputs[1].default_value=.96;ll.new(nn['Roughness'].outputs[0],rr.inputs[0]);ll.new(rr.outputs[0],b.inputs['Roughness']);b.inputs['Metallic'].default_value=0.
grey=plain('Untextured matte clay / no normals',(.43,.43,.43),.76)
wire=plain('Topology of actual source',(.44,.45,.46));w=wire.node_tree.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.88;mix=wire.node_tree.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.62,.65,.67,1);mix.inputs[2].default_value=(.034,.065,.09,1);wire.node_tree.links.new(w.outputs[0],mix.inputs[0]);wire.node_tree.links.new(mix.outputs[0],wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def surface(mat):
 if 'CharcoalGrip' in mat:return charcoal
 if 'Powder' in mat:return coating
 if 'Plaster' in mat:return plaster
 raise ValueError('Unresolved original material: '+mat)
actual={};norms={}
def add(key,d,offset,oc,source):
 ps=[vec(move(v,offset)) for v in d['vertices']];ns=[vec(v) for v in d['normals']];uv=[(u,1-v) for u,v in d['uv']];idx=d['indices'];mesh=bpy.data.meshes.new(key);mesh.from_pydata(ps,[],[(idx[i],idx[i+2],idx[i+1]) for i in range(0,len(idx),3)]);mesh.update();ob=bpy.data.objects.new(key,mesh);s.collection.objects.link(ob);uvs=mesh.uv_layers.new(name='Actual source UVs')
 for q in mesh.polygons:q.use_smooth=True
 for l in mesh.loops:uvs.data[l.index].uv=uv[l.vertex_index]
 mesh.normals_split_custom_set([ns[l.vertex_index] for l in mesh.loops]);mesh.update();ang=[]
 for l in mesh.loops:
  have=mesh.corner_normals[l.index].vector;want=ns[l.vertex_index];ang.append(math.degrees(math.atan2(have.cross(want).length,have.dot(want))))
 ang.sort();norms[key]={'source':source,'loops':len(ang),'p95_deg':ang[int((len(ang)-1)*.95)],'max_deg':ang[-1],'over_2_deg':sum(v>2 for v in ang)};assert norms[key]['p95_deg']<.2,(key,norms[key])
 mat=surface(d['material']);mesh.materials.append(mat);actual[key]=(ob,mat,oc);return ob

for f in sorted(raw.glob('*.geometry.json')):
 key=f.name.split('.')[0]
 if key.startswith('Far-'):continue
 d=json.loads(f.read_text())
 if key.startswith('Near-Fixed'):
  add('closed-'+key,d,(0.,0.,0.),'closed',f.name);add('open-'+key,d,(4.,0.,0.),'open',f.name)
 elif key.startswith('Open-'):add(key,d,(0.,0.,0.),'open',f.name)
 else:add(key,d,(0.,0.,0.),'closed',f.name)
# Neutral uncounted studio ground; no imported unrelated environment.
bpy.ops.mesh.primitive_plane_add(size=60);o=bpy.context.object;o.name='Neutral detached inspection floor';o.data.materials.append(plain('Muted service floor, diagnostic only',(.29,.275,.25),.67))
def lamp(n,pos,aim,en,size,sy,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=en;d.shape='RECTANGLE';d.size=size;d.size_y=sy;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=vec(pos);o.rotation_euler=(vec(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=lamp('Room-side window',(.06,3.10,2.34),(5.65,1.62,.12),720,1.18,2.2,(1.0,.88,.75))
fill=lamp('Room ricochet',(7.71,2.63,2.6),(5.70,1.58,.11),192,2.6,2.4,(.75,.84,1.))
def key_for(subject,mode):
 lightx=subject-2.14;key.location=vec((lightx,3.10,1.70));key.rotation_euler=(vec((subject,1.64,.13))-key.location).to_track_quat('-Z','Y').to_euler();fill.location=vec((subject+2,2.63,2.6));fill.rotation_euler=(vec((subject,1.58,.13))-fill.location).to_track_quat('-Z','Y').to_euler()
 if mode=='neutral':key.data.color=(1,1,1);key.data.energy=540;key.data.size=1.90;fill.data.energy=250
 else:key.data.color=(1.,.88,.75);key.data.energy=720;key.data.size=1.18;fill.data.energy=192
cam=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Actual cabinet inspection',cam);s.collection.objects.link(co);s.camera=co;cam.sensor_width=36;cam.clip_start=.012;cam.clip_end=100.
views=[('01-service-bay-ajar-eye','open','tex',(6.8,1.62,2.71),(5.74,1.65,.28),37),
 ('02-closed-room-eye','closed','tex',(2.76,1.55,2.34),(1.77,1.65,.23),38),
 ('03-pocket-and-folded-lip','closed','tex',(2.42,1.65,.79),(2.167,1.673,.245),51),
 ('04-backside-stiffeners','open','tex',(5.01,1.52,1.81),(5.431,1.67,.65),33),
 ('05-actual-hinge-contact','open','tex',(5.482,2.20,.66),(5.2445,2.166,.262),50),
 ('06-neutral-front-face','closed','neutral',(1.76,1.66,2.58),(1.778,1.67,.25),38),
 ('07-solid-clay-same-open','open','clay',(6.8,1.62,2.71),(5.74,1.65,.28),37),
 ('08-actual-topology','open','wire',(6.8,1.62,2.71),(5.74,1.65,.28),37),
 ('09-pair-modular-join-and-height','all','tex',(4.52,1.55,5.46),(4.15,1.83,.17),32)]
(out/'native-normal-transfer.json').write_text(json.dumps({'asset':'A-INT-005','scope':'actual paired original geometry and three pinned native materials, shaded in Cycles CPU. No live game pixels or performance.','normals':norms},indent=2)+'\n')
for n,subject,mode,pos,aim,ln in views:
 if n[:2] not in ix:continue
 co.location=vec(pos);co.rotation_euler=(vec(aim)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=ln;key_for(aim[0],mode)
 for _,(ob,mat,which) in actual.items():ob.hide_render=(subject!='all' and which!=subject);ob.data.materials[0]=grey if mode=='clay' else wire if mode=='wire' else mat
 s.render.filepath=str((out/(n+'.png')).resolve());bpy.ops.render.render(write_still=True);print('ACTUAL_CABINET_SOURCE',n,flush=True)
