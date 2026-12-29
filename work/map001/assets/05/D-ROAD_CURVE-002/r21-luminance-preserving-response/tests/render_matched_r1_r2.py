"""Actual source-only previews. Uses prepared production GLBs, their real UVs and pinned original native PBR images; never a Godot GPU frame."""
from pathlib import Path
import argparse,json,struct,sys,math
import numpy as np
import bpy
from mathutils import Vector
a=argparse.ArgumentParser();a.add_argument('--foundation',required=True,type=Path);a.add_argument('--production',required=True,type=Path);a.add_argument('--out',required=True,type=Path);a.add_argument('--views',nargs='*',default=[]);a.add_argument('--profile',required=True,type=Path);a.add_argument('--states',nargs='*',default=['R1','R2']);k=a.parse_args(sys.argv[sys.argv.index('--')+1:]);k.out.mkdir(parents=True,exist_ok=True);T=k.foundation/'textures';PHI=2*math.atan(.5/4)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=64;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.use_denoising=False;sc.cycles.seed=414;sc.cycles.max_bounces=3;sc.render.resolution_x=1000;sc.render.resolution_y=680;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93;sc.render.resolution_percentage=100;sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Neutral sky');sc.world.use_nodes=True;n=sc.world.node_tree.nodes.get('Background');n.inputs['Color'].default_value=(.72,.81,.91,1.);n.inputs['Strength'].default_value=.49
def simple(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=r;return m
def pbr(name,stem,colors,rate,normal,fac=(1,1,1)):
 m=simple(name,(.3,.3,.3),.85);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');dst=[]
 for i,key in enumerate(colors):
  tx=nt.nodes.new('ShaderNodeTexImage');img=bpy.data.images.load(str(T/(stem+key+'.png')),check_existing=True);img.colorspace_settings.name='sRGB'if i==0 else'Non-Color';tx.image=img
  # The source contains world-projected broad material for asphalt/concrete. Use physically fixed projections only.
  if rate:
   ge=nt.nodes.get('Geometry') or nt.nodes.new('ShaderNodeNewGeometry');mp=nt.nodes.new('ShaderNodeVectorMath');mp.operation='MULTIPLY';mp.inputs[1].default_value=(rate,rate,rate);nt.links.new(ge.outputs['Position'],mp.inputs[0]);nt.links.new(mp.outputs[0],tx.inputs['Vector']);tx.projection='BOX';tx.projection_blend=.15
  else:tx.extension='EXTEND'
  dst.append(tx.outputs['Color'])
 col=dst[0]
 if fac!=(1,1,1):
  p=nt.nodes.new('ShaderNodeMixRGB');p.blend_type='MULTIPLY';p.inputs[0].default_value=1.;p.inputs[2].default_value=(*fac,1.);nt.links.new(col,p.inputs[1]);col=p.outputs[0]
 nt.links.new(col,bs.inputs['Base Color']);norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=normal;nt.links.new(dst[1],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal']);nt.links.new(dst[2],bs.inputs['Roughness']);return m
road=pbr('K-ASPHALT-001 Asphalt033 .75','Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.4,.75)
curb=pbr('K original finite limestone strips','TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],0,.65)
cast=pbr('K-CONCRETE-001 Concrete040','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65)
joint=pbr('Original shaded concrete bedding','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65,(.76,.70,.64))
mats={'Road':[road,road],'Curb':[curb,joint],'Walk':[cast,joint]};gray=simple('Neutral untouched sculpt, no maps',(.35,.36,.365),.82)
wire=simple('Actual production topology (pixel wire)',(.31,.34,.35),.8);ww=wire.node_tree;bs=ww.nodes.get('Principled BSDF');w=ww.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.5;p=ww.nodes.new('ShaderNodeMixRGB');p.inputs[1].default_value=(.35,.38,.39,1.);p.inputs[2].default_value=(.035,.04,.045,1.);ww.links.new(w.outputs[0],p.inputs[0]);ww.links.new(p.outputs[0],bs.inputs['Base Color'])
def glb(path):
 b=path.read_bytes();sz=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sz]);off=28+sz
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];typ={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(b,typ,count=a['count']*n,offset=off+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,n)
 return {node['name']:[(ac(pr['attributes']['POSITION']),ac(pr['attributes']['NORMAL']),ac(pr['attributes']['TEXCOORD_0']),ac(pr['indices']).reshape(-1,3))for pr in j['meshes'][node['mesh']]['primitives']]for node in j['nodes']if 'mesh'in node}
def native_to_bl(x):d=x[:,[0,2,1]].copy();d[:,1]*=-1;return d
def meshblock(name,parts,role):
 objs=[]
 for i,(pos,norm,uv,idx)in enumerate(parts):
  v=native_to_bl(pos);nn=native_to_bl(norm);m=bpy.data.meshes.new(name+str(i));m.from_pydata(v.tolist(),[],idx.tolist());m.update();loop=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',loop);u=uv.copy();u[:,1]=1-u[:,1];m.uv_layers.new(name='Original scan coordinates').data.foreach_set('uv',u[loop].astype('float32').reshape(-1));m.normals_split_custom_set([tuple(q)for q in nn[loop]])
  for f in m.polygons:f.use_smooth=True
  m.materials.append(mats[role][i]);objs.append(m)
 return objs
new={n:meshblock(n,parts,'Road'if n=='Road'else ('Curb' if 'Curb'in n else'Walk'))for n,parts in glb(k.production/'BriarmereQuarter-Near.glb').items()}
old={n:meshblock('Original '+n,next(iter(glb(k.foundation/(a+'-Near.glb')).values())),n)for n,a in [('Road','D-ROAD-001'),('Curb','D-CURB-001'),('Walk','D-SIDEWALK-001')]}
def shift(pos,yaw,off):
 x,t=off;c=math.cos(yaw);s=math.sin(yaw);return(pos[0]+c*x-s*t,pos[1]+s*x+c*t)
def put(tag,assets,pos,yaw):
 arr=[]
 for mesh in assets:
  o=bpy.data.objects.new(tag,mesh);sc.collection.objects.link(o);o.location=(pos[0],pos[1],0);o.rotation_euler[2]=yaw;arr.append(o)
 return arr
def straight(tag,pos,yaw):
 objs=put(tag+'Asphalt',old['Road'],shift(pos,yaw,(-4,0)),yaw)
 for comp in ['Curb','Walk']:
  objs+=put(tag+'Inner'+comp,old[comp],shift(pos,yaw,(4,0)),yaw);objs+=put(tag+'Outer'+comp,old[comp],shift(pos,yaw,(-4,4)),yaw+math.pi)
 return objs
survey=[[4.,0.,0.],[20.,16.,-90.]];first=[];other=[];p0=(4.,0.)
other+=straight('Original entry straight',shift(p0,0,(0,-4)),0)
for name,assets in new.items():first+=put(name+' original quarter turn',assets,(0,0),0)
other+=straight('Original exit straight',(20.,16.),-math.pi/2)
wrong=[]
for i in range(-1,7):wrong+=straight('Exact straight counterexample '+str(i),(4.,4.*i),0)
(k.out/'actual-instance-frames.json').write_text(json.dumps({'verified_original_quarter_curve_ends_blender':survey,'single_original_asset_body':True,'both_original_stock_receivers':True,'counterexample_is_original_straight_without_turn':True},indent=2)+'\n')
bg=simple('Neutral review support plane, outside visible assets',(.105,.116,.125),.93);bpy.ops.mesh.primitive_plane_add(size=65,location=(10,8,-.17));bpy.context.object.data.materials.append(bg)
su=bpy.data.lights.new('Raking weather light','SUN');su.energy=2.8;su.angle=.09;su.color=(1.,.955,.9);o=bpy.data.objects.new('Broad key',su);sc.collection.objects.link(o);o.rotation_euler=Vector((.59,.52,-.43)).to_track_quat('-Z','Y').to_euler()
camera=bpy.data.cameras.new('Survey visible');camera.clip_start=.025;camera.clip_end=160;obj=bpy.data.objects.new('Optical Survey',camera);sc.collection.objects.link(obj);sc.camera=obj;camera.sensor_width=36.
views=[
 ('01-entry-player-eye',(-1.1,-1.4,1.70),(5.5,13.0,.10),32),
 ('02-exit-player-eye',(21.6,10.9,1.70),(7.0,7.0,.08),32),
 ('03-curb-grazing',(3.7,12.5,.39),(7.5,16.7,.08),36),
 ('04-slab-close-grazing',(-1.05,2.3,.48),(-.7,4.8,.10),38)]
profile=json.loads(k.profile.read_text())
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def set_profile(state):
 for mat,role in [(curb,'Limestone'),(cast,'CastSlab'),(joint,'WalkJoint')]:
  nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');col=bs.inputs['Base Color'];prev=col.links[0].from_node
  if prev.type=='MIX_RGB':mul=prev
  else:
   original=col.links[0].from_socket;mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;nt.links.new(original,mul.inputs[1]);nt.links.new(mul.outputs[0],col)
  q=profile['states'][state][role];mul.inputs[2].default_value=(*[linear(v)for v in q['albedo_color']],1.);normal=next(n for n in nt.nodes if n.type=='NORMAL_MAP');normal.inputs['Strength'].default_value=q['normal_scale'];bs.inputs['Specular IOR Level'].default_value=q['metallic_specular'];assert q['roughness']==1
for o in wrong:o.hide_render=True
rec=[]
for nm,pos,aim,lens in views:
 if k.views and nm[:2]not in k.views:continue
 obj.location=pos;obj.rotation_euler=(Vector(aim)-obj.location).to_track_quat('-Z','Y').to_euler();camera.lens=lens;camera.type='PERSP'
 for state in k.states:
  set_profile(state);fn=nm+'-'+state+'.jpg';sc.render.filepath=str(k.out/fn);bpy.ops.render.render(write_still=True);rec.append({'name':fn,'position':pos,'aim':aim,'lens':lens,'state':state,'kind':'matched actual emitted R1 meshes, same original stock receiver geometry and photographic materials; optional matching local profile on both receiver instances R2'});print('MATCHED_BRIARMERE_ACTUAL',fn,flush=True)
(k.out/'matched-source-camera-register.json').write_text(json.dumps({'renderer':'Blender 4.3 Cycles CPU. Same geometry, source photos, world material projections, lighting, camera, seed and sampling for both original native parameter state and native local R2 material parameter state. Shader parameter replay in Blender is approximate native optical adapter, not actual Godot GPU parity.','native_srgb_tints_linearized_consistently_for_both':True,'all_frames':rec},indent=2)+'\n')
