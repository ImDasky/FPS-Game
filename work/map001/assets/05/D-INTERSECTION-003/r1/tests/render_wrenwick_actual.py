"""Actual source-only previews. Uses prepared production GLBs, their real UVs and pinned original native PBR images; never a Godot GPU frame."""
from pathlib import Path
import argparse,json,struct,sys,math
import numpy as np
import bpy
from mathutils import Vector
a=argparse.ArgumentParser();a.add_argument('--foundation',required=True,type=Path);a.add_argument('--production',required=True,type=Path);a.add_argument('--out',required=True,type=Path);a.add_argument('--views',nargs='*',default=[]);k=a.parse_args(sys.argv[sys.argv.index('--')+1:]);k.out.mkdir(parents=True,exist_ok=True);T=k.foundation/'textures';PHI=2*math.atan(.5/4)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=64;sc.render.threads_mode='FIXED';sc.render.threads=4;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.render.resolution_x=900;sc.render.resolution_y=590;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93;sc.render.resolution_percentage=100;sc.view_settings.look='AgX - Medium High Contrast'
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
registered=pbr('Original scanned asphalt true UV0','Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],0,.75)
for n in registered.node_tree.nodes:
 if n.type=='TEX_IMAGE':n.extension='REPEAT'
mats={'RegisteredRoad':[registered,registered],'Road':[road,road],'Curb':[curb,joint],'Walk':[cast,joint]};gray=simple('Neutral untouched sculpt, no maps',(.35,.36,.365),.82)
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
new={n:meshblock(n,parts,'RegisteredRoad'if 'Asphalt'in n else ('Curb' if 'Curb'in n else'Walk'))for n,parts in glb(k.production/'WrenwickAlley-Near.glb').items()}
alley={n:meshblock(n,parts,'RegisteredRoad'if 'Asphalt'in n else ('Curb' if 'Curb'in n else'Walk'))for n,parts in glb(k.production/'WrenwickMatchedAlleyFixture-Near.glb').items()}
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
first=[];other=[]
for n,data in new.items():first+=put(n+' primary actual',data,(0,0),0)
for n,data in alley.items():other+=put(n+' genuine matched narrow continuation',data,(0,0),0)
other+=straight('Original entry stock',(4.,-4.),0);other+=straight('Original exit stock',(4.,12.),0)
wrong=[]
for i in range(-1,4):wrong+=straight('No narrow branch negative '+str(i),(4.,4.*i),0)
(k.out/'actual-assembly-scene-scope.json').write_text(json.dumps({'primary_is_one_original_geometry_asset':True,'true_actual_matching_narrow_continuation_fixture_not_second_inventory_slot':True,'original_stock_main_receivers':True,'negative_control_is_only_original_main_straight_stock':True},indent=2)+'\n')
bg=simple('Neutral review support plane, outside visible assets',(.105,.116,.125),.93);bpy.ops.mesh.primitive_plane_add(size=65,location=(3,7,-.17));bpy.context.object.data.materials.append(bg)
su=bpy.data.lights.new('Raking weather light','SUN');su.energy=2.8;su.angle=.09;su.color=(1.,.955,.9);o=bpy.data.objects.new('Broad key',su);sc.collection.objects.link(o);o.rotation_euler=Vector((.59,.52,-.43)).to_track_quat('-Z','Y').to_euler()
camera=bpy.data.cameras.new('Survey visible');camera.clip_start=.025;camera.clip_end=160;obj=bpy.data.objects.new('Optical Survey',camera);sc.collection.objects.link(obj);sc.camera=obj;camera.sensor_width=36.
views=[
 ('01-actual-three-terminal-overhead',(9.,6.,34.),(9.,6.,0.),32,'plan'),
 ('02-main-street-player-height',(4.,1.1,1.72),(10.5,6.1,.24),32,'all'),
 ('03-narrow-alley-player-height',(18.5,6.,1.72),(5.1,6.0,.30),32,'all'),
 ('04-splayed-walk-player-height',(9.1,-1.3,1.72),(12.0,3.3,.26),34,'all'),
 ('05-matched-splayed-walk-clay',(9.1,-1.3,1.72),(12.0,3.3,.26),34,'clay'),
 ('06-genuine-narrow-curb-rake',(8.10,3.4,.40),(9.95,3.4,.07),36,'all'),
 ('07-actual-primary-topology',(-2.5,1.2,13.8),(9.,6.,0),31,'wire'),
 ('08-no-narrow-branch-stock-negative',(9.,6.,34.),(9.,6.,0.),32,'wrong')]
rec=[]
for nm,pos,aim,lens,mode in views:
 if k.views and nm[:2]not in k.views:continue
 for o in first:o.hide_render=mode=='wrong'
 for o in other:o.hide_render=mode in ['wrong','wire']
 for o in wrong:o.hide_render=mode!='wrong'
 sc.view_layers[0].material_override=wire if mode=='wire'else(gray if mode=='clay'else None);obj.location=pos;obj.rotation_euler=(Vector(aim)-obj.location).to_track_quat('-Z','Y').to_euler();camera.lens=lens
 camera.type='ORTHO'if mode in ['plan','wrong']else'PERSP';camera.ortho_scale=34.
 sc.render.filepath=str(k.out/(nm+'.jpg'));bpy.ops.render.render(write_still=True);rec.append({'file':nm+'.jpg','actual_camera_location':pos,'actual_target':aim,'lens':lens,'native_source_control':mode,'ortho_width_m':34 if camera.type=='ORTHO'else None});print('ACTUAL_WRENWICK_SOURCE_PLATE',nm,flush=True)
(k.out/'actual-render-camera-register.json').write_text(json.dumps({'actual_render_scope':'Real CPU source native meshes, two authentic stock receivers and matching actual authored narrow branch fixture (only one new asset baseline). Neutral isolated stage plane outside assets not gameplay. No Godot GPU claim.','frames':rec},indent=2)+'\n')
