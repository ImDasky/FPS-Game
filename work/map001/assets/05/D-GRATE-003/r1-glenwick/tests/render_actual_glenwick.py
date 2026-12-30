"""Actual emitted native source mesh + true existing adjacent stock PBR CPU inspection. No independent concept/hero substitute or Godot GPU claim."""
from pathlib import Path
import argparse,struct,json,math,sys,hashlib
import numpy as np
import bpy
from mathutils import Vector
p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);p.add_argument('--foundation',required=True,type=Path);p.add_argument('--zinc',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--views',nargs='*',default=[]);k=p.parse_args(sys.argv[sys.argv.index('--')+1:]);k.out.mkdir(parents=True,exist_ok=True)
F=k.foundation/'textures';Z=k.zinc/'source/textures';registry=json.loads((k.root/'production/Glenwick-physical-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.resolution_x=1000;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92;sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Neutral blue-gray sky');sc.world.use_nodes=True;n=sc.world.node_tree.nodes.get('Background');n.inputs['Color'].default_value=(.73,.82,.94,1.);n.inputs['Strength'].default_value=.60

def simple(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1.);b.inputs['Roughness'].default_value=rough;return m

def pbr(name,root,stem,chans,rate,norm,fac=(1,1,1),metal=False):
 m=simple(name,(.3,.3,.3),.83);nt=m.node_tree;b=nt.nodes.get('Principled BSDF');outs={}
 for i,ch in enumerate(chans):
  tx=nt.nodes.new('ShaderNodeTexImage');path=root/(stem+ch+'.png');im=bpy.data.images.load(str(path.resolve()),check_existing=True);im.colorspace_settings.name='sRGB' if i==0 else 'Non-Color';tx.image=im;tx.extension='REPEAT'
  if rate:
   pos=nt.nodes.get('Geometry')or nt.nodes.new('ShaderNodeNewGeometry');mu=nt.nodes.new('ShaderNodeVectorMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=(rate,)*3;nt.links.new(pos.outputs['Position'],mu.inputs[0]);nt.links.new(mu.outputs[0],tx.inputs['Vector']);tx.projection='BOX';tx.projection_blend=.15
  outs[ch]=tx.outputs['Color']
 c=outs[chans[0]]
 if fac!=(1,1,1):ab=nt.nodes.new('ShaderNodeMixRGB');ab.blend_type='MULTIPLY';ab.inputs[0].default_value=1.;ab.inputs[2].default_value=(*fac,1.);nt.links.new(c,ab.inputs[1]);c=ab.outputs[0]
 nt.links.new(c,b.inputs['Base Color']);nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=norm;nt.links.new(outs['NormalGL'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],b.inputs['Normal']);nt.links.new(outs['Roughness'],b.inputs['Roughness']);
 if metal:nt.links.new(outs['Metallic'],b.inputs['Metallic'])
 return m
road=pbr('Photographic asphalt exact original road',F,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.4,.75)
curb=pbr('Existing actual limestone',F,'TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],0,.65)
cast=pbr('Exact original Concrete040 shared',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65)
joint=pbr('Exact original concrete bedding',F,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65,(.76,.70,.64))
zinc=pbr('Exact authored registered weathered zinc, not a photo scan',Z,'TEX_URB_Zinc_Weathered_001_',['BaseColor','NormalGL','Roughness','Metallic'],0,1.,metal=True)
gray=simple('True solid gray no maps',(.34,.35,.36),.80);wire=simple('Actual emitted triangles',(.32,.34,.35),.85);nt=wire.node_tree;bs=nt.nodes.get('Principled BSDF');wn=nt.nodes.new('ShaderNodeWireframe');wn.use_pixel_size=True;wn.inputs[0].default_value=.6;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.32,.34,.35,1);mix.inputs[2].default_value=(.02,.03,.036,1);nt.links.new(wn.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])

def read(path):
 b=path.read_bytes();sz=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sz]);raw=b[sz+28:]
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
 return {node['name']:[({key:ac(i)for key,i in pr['attributes'].items()},ac(pr['indices']).reshape(-1,3).astype(int))for pr in j['meshes'][node['mesh']]['primitives']]for node in j['nodes']if'mesh'in node}
def bl(x):v=x[:,[0,2,1]].copy();v[:,1]*=-1;return v

def meshparts(name,parts,mats):
 out=[]
 for i,(a,f)in enumerate(parts):
  v=bl(a['POSITION']);no=bl(a['NORMAL']);uv=a['TEXCOORD_0'].copy();uv[:,1]=1.-uv[:,1];mesh=bpy.data.meshes.new(name+str(i));mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();ix=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('vertex_index',ix);mesh.uv_layers.new(name='Actual native material UV').data.foreach_set('uv',uv[ix].astype('float32').reshape(-1));mesh.normals_split_custom_set([tuple(a)for a in no[ix]]);mesh.materials.append(mats[i]);
  for z in mesh.polygons:z.use_smooth=True
  out.append(mesh)
 return out

def put(tag,ms,x=0.,y=0.):
 arr=[]
 for m in ms:
  o=bpy.data.objects.new(tag,m);sc.collection.objects.link(o);o.location=(x,y,0.);arr.append(o)
 return arr

def new(tier):
 p=k.root/'production'/('Glenwick-'+tier+'.glb');assert sha(p)==registry['native_tiers'][tier]['native_glb']['sha256'];out=[]
 for name,parts in read(p).items():
  mat=zinc if 'GrilleZinc' in name else(joint if 'WalkJoint' in name else cast);out+=put(name+' actual '+tier,meshparts(name+tier,parts,[mat]))
 return out
near=new('Near');far=new('Far');stock={}
for name,asset,mats in [('Walk','D-SIDEWALK-001',[cast,joint]),('Curb','D-CURB-001',[curb,joint]),('Road','D-ROAD-001',[road,road])]:stock[name]=meshparts('Exact original '+name,list(read(k.foundation/(asset+'-Near.glb')).values())[0],mats)
other=[]
for i in [-1,0,1]:
 for typ,x in [('Road',-8.),('Curb',0.)]:other+=put('Exact original '+typ+str(i),stock[typ],x,i*4.)
 if i:other+=put('Exact original adjacent sidewalk '+str(i),stock['Walk'],0.,i*4.)
wrong=put('Actual original uncut stock wrong negative',stock['Walk'])
# Neutral fixture support stage is external to geometry, well below actual exposed cavity floor; no fake blocker or background asset.
bg=simple('Neutral support stage only',(.12,.137,.151),.94);bpy.ops.mesh.primitive_plane_add(size=30,location=(1,2,-.16));bpy.context.object.data.materials.append(bg)
su=bpy.data.lights.new('Raking broad real key','SUN');su.energy=2.65;su.angle=.10;su.color=(1.,.96,.9);o=bpy.data.objects.new('Raking light',su);sc.collection.objects.link(o);o.rotation_euler=Vector((.57,.31,-.56)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Controlled source inspection');obj=bpy.data.objects.new('Actual camera',cam);sc.collection.objects.link(obj);sc.camera=obj;cam.clip_start=.012;cam.clip_end=80.;cam.sensor_width=36.
views=[('01-actual-three-quarter',(2.35,-.15,1.52),(1.10,1.,.07),38,'near'),('02-actual-player-eye',(1.1,-1.35,1.70),(1.1,1.,.075),31,'near'),('03-actual-close-grazing',(1.85,.28,.48),(1.1,1.,.045),43,'near'),('04-matched-true-gray-no-maps',(1.85,.28,.48),(1.1,1.,.045),43,'clay'),('05-actual-native-topology',(1.10,1.,3.1),(1.1,1.,.04),35,'wire'),('06-actual-opposite-angle',(.15,1.68,.77),(1.1,1.,.04),38,'near'),('07-actual-matched-far',(1.85,.28,.48),(1.1,1.,.045),43,'far'),('08-actual-original-uncut-stock-negative',(1.85,.28,.48),(1.1,1.,.045),43,'wrong'),('09-actual-modular-stock-connected-overhead',(0.,2.,16.),(0.,2.,0.),35,'plan')]
rec=[]
for nm,pos,aim,lens,mode in views:
 if k.views and nm[:2]not in k.views:continue
 for o in near:o.hide_render=mode in ['far','wrong']
 for o in far:o.hide_render=mode!='far'
 for o in wrong:o.hide_render=mode!='wrong'
 for o in other:o.hide_render=mode=='wire'
 sc.view_layers[0].material_override=gray if mode=='clay' else(wire if mode=='wire' else None);obj.location=pos;obj.rotation_euler=(Vector(aim)-obj.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;cam.type='ORTHO' if mode in ['wire','plan']else'PERSP';cam.ortho_scale=2.2 if mode=='wire'else 13.5
 sc.render.filepath=str(k.out/(nm+'.jpg'));bpy.ops.render.render(write_still=True);rec.append({'filename':nm+'.jpg','mode':mode,'camera_location':pos,'aim':aim,'lens':lens,'orthographic_width_m':cam.ortho_scale if cam.type=='ORTHO'else None});print('ACTUAL GLENWICK',nm,flush=True)
(k.out/'actual-render-camera-register.json').write_text(json.dumps({'scope':'Actual exact native GLBs with real original adjacent shared stock, native authored zinc + photographic concrete/Asphalt source; Blender Cycles CPU 48 samples, no denoiser (build has no OpenImageDenoise support), not GPU Godot or real infrastructure. True solid gray uses no maps. Wrong control is the real uncut original stock module.', 'views':rec},indent=2)+'\n')
