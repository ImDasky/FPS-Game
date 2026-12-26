"""Merrin. Render actual imported position/normal/index/UV mesh in Blender Cycles CPU, not a Godot screenshot. Usage: blender -b -t 2 -P render.py -- checks exact-canonical-donor-host output listOfTwoDigitIDs samples imageWidth [original-A-INT005-R2-checks original-A-WALL006-R1-checks]. No CPU source optic is runtime GPU proof. Option 05 uses the exact separately pinned two real wall sets."""
from pathlib import Path
import sys,math,json,hashlib
import bpy
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];raw,host,out=map(Path,a[:3]);out.mkdir(parents=True,exist_ok=True);ix=a[3].split(',');spp=int(a[4]);px=int(a[5])
def vec(p):return Vector((p[0],-p[2],p[1]))
def move(p,d):return tuple(a+b for a,b in zip(p,d))
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.014 if spp<90 else .011;s.cycles.max_bounces=8;s.cycles.transmission_bounces=6;s.cycles.seed=16002;s.cycles.use_light_tree=True
s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=px;s.render.resolution_y=round(px*.72);s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.exposure=0.15
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
W=bpy.data.worlds.new('Concrete storefront daylight');W.use_nodes=True;b=W.node_tree.nodes['Background'];b.inputs[0].default_value=(.18,.214,.233,1);b.inputs[1].default_value=.39;s.world=W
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
concrete=maps('Original K-CONCRETE001',host/'textures','TEX_URB_Concrete_Cast_001_',1.)
rubber=plain('Original A-DOOR_FRAME-002 gasket',(.026,.028,.024),.72)
native_glass=host/'assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres'
glass=None
if native_glass.exists():
 import re
 ms=native_glass.read_text();cc=list(map(float,re.search(r'albedo_color = Color\(([^)]*)\)',ms)[1].split(',')));rr=float(re.search(r'roughness = ([.0-9]+)',ms)[1]);assert len(cc)==4 and 'transparency = 1' in ms
 glass=plain('Actual native frontface alpha proxy (not native Godot pixels)',tuple(cc[:3]),rr);nt=glass.node_tree;p=nt.nodes['Principled BSDF'];clear=nt.nodes.new('ShaderNodeBsdfTransparent');blend=nt.nodes.new('ShaderNodeMixShader');blend.inputs[0].default_value=cc[3];nt.links.new(clear.outputs[0],blend.inputs[1]);nt.links.new(p.outputs[0],blend.inputs[2]);geo=nt.nodes.new('ShaderNodeNewGeometry');cull=nt.nodes.new('ShaderNodeMixShader');nt.links.new(geo.outputs['Backfacing'],cull.inputs[0]);nt.links.new(blend.outputs[0],cull.inputs[1]);nt.links.new(clear.outputs[0],cull.inputs[2]);nt.links.new(cull.outputs[0],nt.nodes['Material Output'].inputs[0])
grey=plain('Untextured matte clay / no normals',(.43,.43,.43),.76)
wire=plain('Topology of actual source',(.44,.45,.46));w=wire.node_tree.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.88;mix=wire.node_tree.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.62,.65,.67,1);mix.inputs[2].default_value=(.034,.065,.09,1);wire.node_tree.links.new(w.outputs[0],mix.inputs[0]);wire.node_tree.links.new(mix.outputs[0],wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def surface(mat):
 if 'Glass' in mat and glass:return glass
 if 'Buffer' in mat:return rubber
 if 'Concrete' in mat:return concrete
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
 mat=surface(d['material']);mesh.materials.append(mat);ob.visible_shadow=not (glass and mat==glass);actual[key]=(ob,mat,oc);return ob

for f in sorted(raw.glob('Near-*.geometry.json')):add('ceiling-'+f.stem,json.loads(f.read_text()),(0,4,0),'subject',f.name)
if len(a)>7:
 cab,win=map(Path,a[6:8])
 for q,delta,which in [(cab,(0,0,-.18),'service'),(win,(0,0,3.93),'window')]:
  for f in sorted(q.glob('*.geometry.json')):
   if not f.name.startswith(('Near-','Both-')):continue
   add(which+'-'+f.stem,json.loads(f.read_text()),delta,'support',f.name)
bpy.ops.mesh.primitive_plane_add(size=55);ground=bpy.context.object;ground.name='Studio floor — no additional delivered art';ground.data.materials.append(plain('Neutral geometric assembly stand',(.239,.228,.205),.74));ground.location.z=-.0004
def area(n,pos,aim,en,size,sy,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=en;d.shape='RECTANGLE';d.size=size;d.size_y=sy;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=vec(pos);o.rotation_euler=(vec(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
A=area('Side daylight',(-2.,3.15,1.10),(1.95,4.02,2.),640,1.6,1.55,(1.,.91,.80));B=area('Bounce beyond room edge',(5.33,2.67,3.3),(2.,4.,2.),205,2.6,2.,(.74,.84,1.))
C=area('Through real open grid',(.65,5.32,.97),(2.12,4.,2.00),140,1.1,1.1,(.93,.96,1.))
cam=bpy.data.cameras.new('Lens');co=bpy.data.objects.new('Architecture source camera',cam);s.collection.objects.link(co);s.camera=co;cam.sensor_width=36;cam.clip_start=.009;cam.clip_end=100
views=[('01-rolled-seat-and-deep-return','source',(2.257,3.694,2.198),(2.006,4.009,2.001),48),
 ('02-workshop-eye-looking-up','room',(.63,1.62,1.02),(2.14,3.91,2.58),25),
 ('03-gray-oblique-through-socket','clay',(1.883,3.737,2.280),(2.003,4.014,2.006),49),
 ('04-underside-and-backed-channels','source',(-.45,2.72,2.97),(2.12,4.004,2.00),33),
 ('05-window-wall-and-overhead-support','room',(0.29,1.55,.77),(2.22,3.08,3.76),24),
 ('06-neutral-inspection','neutral',(3.07,2.9,2.85),(2.,4.01,2.),31),
 ('07-socket-topology','wire',(2.257,3.694,2.198),(2.006,4.009,2.001),48)]
(out/'native-normal-transfer.json').write_text(json.dumps({'asset':'A-CEILING-002','stage':'Original native visual mesh arrays, own CPU Cycles/AgX studio illumination. OIDN of the rendered buffer enabled; no painted shadows or post-generated structure. Optional supports are native A-INT005 R2 and A-WALL006 R1.','corner_normals':norms},indent=2)+'\n')
for n,mode,pos,target,lens in views:
 if n[:2] not in ix:continue
 co.location=vec(pos);co.rotation_euler=(vec(target)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens
 if mode=='room':assert any(x[2]=='support' for x in actual.values()),'Room view needs real support donors'
 for ob,mat,role in actual.values():
  ob.hide_render=role=='support' and mode!='room';ob.data.materials[0]=grey if mode=='clay' else wire if mode=='wire' else mat
 A.data.color=(1.,1.,1.) if mode in ('clay','neutral') else (1.,.91,.8);A.data.energy=680 if mode=='clay' else 640;B.data.energy=70 if mode=='clay' else 205
 ground.hide_render=mode!='room'
 s.render.filepath=str((out/(n+'.png')).resolve());bpy.ops.render.render(write_still=True);print('MERRIN_RECORDED_ORIGINAL',n,flush=True)
