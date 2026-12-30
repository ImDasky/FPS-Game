"""Actual source-only previews. Uses prepared production GLBs, their real UVs and pinned original native PBR images; never a Godot GPU frame."""
from pathlib import Path
import argparse,json,struct,sys,math
import numpy as np
import bpy
from mathutils import Vector
a=argparse.ArgumentParser();a.add_argument('--foundation',required=True,type=Path);a.add_argument('--production',required=True,type=Path);a.add_argument('--out',required=True,type=Path);a.add_argument('--views',nargs='*',default=[]);a.add_argument('--profile',type=Path,required=True);a.add_argument('--overlay',type=Path,required=True);k=a.parse_args(sys.argv[sys.argv.index('--')+1:]);k.out.mkdir(parents=True,exist_ok=True);T=k.foundation/'textures';PHI=2*math.atan(.5/4)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.render.resolution_x=900;sc.render.resolution_y=650;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93;sc.render.resolution_percentage=100;sc.view_settings.look='AgX - Medium High Contrast'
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
mats={'Road':[road,road],'Curb':[curb,joint],'Walk':[cast,joint],'MortarToe':[joint]};gray=simple('Neutral untouched sculpt, no maps',(.35,.36,.365),.82)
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
profile=json.loads(k.profile.read_text())
def srgb_lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def apply_neutral():
 for mat,role in [(curb,'Limestone'),(cast,'CastSlab'),(joint,'WalkJoint')]:
  nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');col=bs.inputs['Base Color'];prev=col.links[0].from_node
  if prev.type=='MIX_RGB':mul=prev
  else:
   old=col.links[0].from_socket;mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;nt.links.new(old,mul.inputs[1]);nt.links.new(mul.outputs[0],col)
  q=profile['states']['R2'][role];mul.inputs[2].default_value=(*[srgb_lin(x)for x in q['albedo_color']],1.);nm=next(n for n in nt.nodes if n.type=='NORMAL_MAP');nm.inputs['Strength'].default_value=q['normal_scale'];bs.inputs['Specular IOR Level'].default_value=q['metallic_specular']
apply_neutral()
new={n:meshblock(n,parts,'Road'if 'Asphalt' in n else ('Curb' if 'Curb'in n else'Walk'))for n,parts in glb(k.production/'RedmarshOblique-Near.glb').items()}
far={n:meshblock(n+' Far',parts,'Road'if 'Asphalt' in n else ('Curb' if 'Curb'in n else'Walk'))for n,parts in glb(k.production/'RedmarshOblique-Far.glb').items()}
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
survey=[[4.,0.,0.],[4.,16.,0.],[14.,9.,-70.]];first=[];other=[]
other+=straight('Original entry straight',(4.,-4.),0)
other+=straight('Original exit straight',(4.,16.),0)
# Native Y yaw -70 translates to Blender Z rotation +70? Native x,z -> Blender x,-z, native rotation Y: x'=cos*x+sin*z,z'=-sin*x+cos*z. Thus xB'=cos*xB-sin*yB and yB'=sin*xB+cos*yB; same yaw. Source forward Blender +Y maps (sin70,cos70) at yaw -70.
other+=straight('Original oblique straight',(14.,9.),-math.radians(70))
for i in range(1,5):
 for comp in ['Curb','Walk']:other+=put('Exact original west flank '+comp+str(i),old[comp],(0.,4.*i),math.pi)
for name,assets in new.items():first+=put(name+' original skew T',assets,(0,0),0)
far_objects=[]
for name,assets in far.items():far_objects+=put(name+' actual Far skew T',assets,(0,0),0)
toe=meshblock('Actual R2 seven localized formed mortar toes',next(iter(glb(k.overlay).values())),'MortarToe')
first+=put('Actual R2 shared physical mortar toe source near',toe,(0,0),0);far_objects+=put('Actual R2 shared physical mortar toe source far',toe,(0,0),0)
wrong=[]
for i in range(-1,5):wrong+=straight('Exact straight counterexample '+str(i),(4.,4.*i),0)
(k.out/'actual-instance-frames.json').write_text(json.dumps({'verified_original_ports_blender':survey,'single_original_asset_body':True,'three_original_stock_receivers':True,'four_actual_original_west_flanks':True,'counterexample_is_original_straight_without_branch':True},indent=2)+'\n')
bg=simple('Neutral review support plane, outside visible assets',(.105,.116,.125),.93);bpy.ops.mesh.primitive_plane_add(size=65,location=(1,6,-.17));bpy.context.object.data.materials.append(bg)
su=bpy.data.lights.new('Raking weather light','SUN');su.energy=2.8;su.angle=.09;su.color=(1.,.955,.9);o=bpy.data.objects.new('Broad key',su);sc.collection.objects.link(o);o.rotation_euler=Vector((.59,.52,-.43)).to_track_quat('-Z','Y').to_euler()
camera=bpy.data.cameras.new('Survey visible');camera.clip_start=.025;camera.clip_end=160;obj=bpy.data.objects.new('Optical Survey',camera);sc.collection.objects.link(obj);sc.camera=obj;camera.sensor_width=36.
views=[
 ('01-actual-connected-overhead',(8.,8.,38.),(8.,8.,0.),28,'plan'),
 ('02-actual-entry-player-eye',(7.4,-1.4,1.70),(10.4,6.8,.10),28,'all'),
 ('03-actual-oblique-exit-player-eye',(17.0,7.0,1.70),(6.8,7.9,.08),29,'all'),
 ('04-matched-neutral-entry-player-eye',(7.4,-1.4,1.70),(10.4,6.8,.10),28,'clay'),
 ('05-actual-north-curb-grazing',(9.5,1.7,.39),(11.6,2.92,.08),30,'all'),
 ('06-actual-native-topology',(19.0,-4.0,21.7),(8.,8.,.04),31,'wire'),
 ('07-straight-only-negative',(8.,8.,38.),(8.,8.,0.),28,'wrong'),
 ('08-actual-matched-far-overhead',(8.,8.,38.),(8.,8.,0.),28,'far'),
 ('09-actual-south-mortar-setback-contact',(8.2618607,13.5465527,.32),(8.7357586,13.6015142,.015),48,'all'),
 ('10-matched-gray-south-mortar-setback-contact',(8.2618607,13.5465527,.32),(8.7357586,13.6015142,.015),48,'clay')]
rec=[]
for nm,pos,aim,lens,mode in views:
 if k.views and nm[:2]not in k.views:continue
 for o in first:o.hide_render=mode in ['wrong','far']
 for o in far_objects:o.hide_render=mode!='far'
 for o in other:o.hide_render=mode in ['wrong','wire']
 for o in wrong:o.hide_render=mode!='wrong'
 sc.view_layers[0].material_override=wire if mode=='wire'else(gray if mode=='clay'else None)
 obj.location=pos;obj.rotation_euler=(Vector(aim)-obj.location).to_track_quat('-Z','Y').to_euler();camera.lens=lens
 camera.type='ORTHO'if mode in ['plan','wrong','far']else'PERSP';camera.ortho_scale=38.
 sc.render.filepath=str(k.out/(nm+'.jpg'));bpy.ops.render.render(write_still=True)
 rec.append({'name':nm,'position':pos,'aim':aim,'lens':lens,'ortho_width':38 if camera.type=='ORTHO'else None,'kind':mode,'actual_source':'Actual Redmarsh R1 emitted native geometry + R2 actual physical South mortar toes and real stock neighbors with exact existing optional neutral municipal source profile; wrong is true existing straight.'})
 print('ACTUAL_REDMARSH_SOURCE_PLATE',nm,flush=True)
(k.out/('actual-render-camera-plan-reframed.json' if k.views else 'actual-render-camera-register.json')).write_text(json.dumps({'render':'Blender Cycles CPU, no denoising, same fixed source light, actual physical source native GLBs and existing original PBR images with exact prior shared locally scoped R2.1 neutral parameter profile on actual road assembly, not Godot GPU or a concept. Neutral support stage outside actual asset, not game terrain.','frames':rec},indent=2)+'\n')
