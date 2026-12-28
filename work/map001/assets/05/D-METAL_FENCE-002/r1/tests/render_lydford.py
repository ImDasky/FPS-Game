"""Actually render source geometry, native transform survey and actual original threshold, with source stock. Cycles CPU, not substitute Godot renderer proof."""
import bpy,numpy as np,json,base64,sys,math,hashlib,argparse
from pathlib import Path
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
pa=argparse.ArgumentParser();pa.add_argument('--work',type=Path,required=True);pa.add_argument('--host',type=Path,required=True);pa.add_argument('--out',type=Path,required=True);pa.add_argument('--views',nargs='*',default=[]);pa.add_argument('--samples',type=int,default=44);k=pa.parse_args(sys.argv[sys.argv.index('--')+1:]);k.out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=k.samples;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3;sc.cycles.adaptive_threshold=.009
sc.render.resolution_x=830;sc.render.resolution_y=524;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
src={o['SourceInstance']:o for o in bpy.data.objects if o.type=='MESH' and o.get('Tier')=='Near'};assert len(src)==23
for c in bpy.data.collections:
 if c.name.startswith('Editable originals') or c.name.startswith('Authoring pivots'):c.hide_render=True
coll=bpy.data.collections.new('Actual installed native scene from Godot');sc.collection.children.link(coll);w=bpy.data.worlds.new('Studio open sky');w.use_nodes=True;b=w.node_tree.nodes.get('Background');b.inputs['Color'].default_value=(.72,.80,.93,1.);b.inputs['Strength'].default_value=.42;sc.world=w
mat4=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));inv=mat4.inverted()
f=k.work/'evidence/native-geometry-for-capture.json';g=json.loads(f.read_text());inst=[]
for a in g['instances']:
 data=src[a['mesh']].data;ob=bpy.data.objects.new(a['node']+' / '+a['mesh'],data);coll.objects.link(ob);u=np.array(a['transform']).T;mat=mat4@Matrix(np.vstack((u,[0,0,0,1])).tolist())@inv;ob.matrix_world=mat;inst.append((ob,a['node'],a['mesh'],mat.copy()))
def simple(n,col,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;return m
def pavmat(typ,stem,mul,rate):
 m=simple(typ,(.30,.31,.32),.75);nt=m.node_tree;bs=nt.nodes['Principled BSDF'];chs=['Base','NormalGL','Roughness','AO']if typ=='Stone trimmed threshold'else['BaseColor','NormalGL','Roughness','AO'];key=k.host/'textures'
 for i,role in enumerate(chs):
  tx=nt.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str((key/(stem+role+'.png')).resolve()),check_existing=True);im.colorspace_settings.name='sRGB'if i==0 else'Non-Color';tx.image=im;tx.extension='REPEAT'if rate else'EXTEND'
  if rate:
   geo=nt.nodes.get('Geometry')or nt.nodes.new('ShaderNodeNewGeometry');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(rate,-rate,rate);nt.links.new(geo.outputs['Position'],scale.inputs[0]);nt.links.new(scale.outputs[0],tx.inputs[0]);tx.projection='BOX';tx.projection_blend=.15
  if i==0:
   col=tx.outputs['Color']
   if mul!=(1,1,1):
    nd=nt.nodes.new('ShaderNodeMixRGB');nd.blend_type='MULTIPLY';nd.inputs[0].default_value=1.;nd.inputs[2].default_value=(*mul,1.);nt.links.new(col,nd.inputs[1]);col=nd.outputs[0]
   nt.links.new(col,bs.inputs['Base Color'])
  elif i==1:
   nd=nt.nodes.new('ShaderNodeNormalMap');nd.inputs['Strength'].default_value=.65;nt.links.new(tx.outputs[0],nd.inputs['Color']);nt.links.new(nd.outputs['Normal'],bs.inputs['Normal'])
  elif i==2:nt.links.new(tx.outputs[0],bs.inputs['Roughness'])
 return m
pm=[pavmat('True street concrete','TEX_URB_Concrete_Cast_001_',(1,1,1),1/1.4),pavmat('Stone trimmed threshold','TEX_URB_Curb_Limestone_001_',(1,1,1),0),pavmat('Cast recessed joint','TEX_URB_Concrete_Cast_001_',(.76,.70,.64),1/1.4)]
def un(t,d,n):return np.frombuffer(base64.b64decode(t),dtype=d).reshape(-1,n)
for i,r in enumerate(g['native_paving']['Near']):
 v=un(r['p'],'<f4',3)[:,[0,2,1]].copy();v[:,1]*=-1;n=un(r['n'],'<f4',3)[:,[0,2,1]].copy();n[:,1]*=-1;idx=un(r['i'],'<i4',3)[:,[0,2,1]];uv=un(r['uv'],'<f4',2).copy();uv[:,1]=1-uv[:,1]
 m=bpy.data.meshes.new('Original threshold native '+str(i));m.from_pydata(v.tolist(),[],idx.tolist());m.update();loops=np.empty(len(m.loops),dtype=np.int32);m.loops.foreach_get('vertex_index',loops);m.uv_layers.new(name='True native UV').data.foreach_set('uv',uv[loops].ravel());m.normals_split_custom_set(n[loops].tolist())
 for p in m.polygons:p.use_smooth=True
 m.materials.append(pm[i])
 for j in range(2):
  ob=bpy.data.objects.new('Original threshold bay '+str(j)+' : '+str(i),m);coll.objects.link(ob);ob.location=(0,j*4,0)
gray=simple('True textureless / neutral gray',(.46,.46,.46),.8)
wire=simple('Native triangle edges',(.20,.22,.23),.8);nt=wire.node_tree;bs=nt.nodes['Principled BSDF'];mix=nt.nodes.new('ShaderNodeMixRGB');wireline=nt.nodes.new('ShaderNodeWireframe');wireline.use_pixel_size=True;wireline.inputs['Size'].default_value=.67;nt.links.new(wireline.outputs['Fac'],mix.inputs[0]);mix.inputs[1].default_value=(.59,.62,.62,1);mix.inputs[2].default_value=(.026,.04,.045,1);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,4,-.034));pl=bpy.context.object;pl.name='Neutral optical test surround, not part of asset';pl.data.materials.append(simple('Neutral test surround',(.14,.16,.17),.84))
sun=bpy.data.lights.new('Soft raking source','SUN');sun.energy=2.65;sun.angle=.087;sun.color=(1.,.895,.763);key=bpy.data.objects.new('Raking sun',sun);coll.objects.link(key);key.rotation_euler=Vector((-.85,1.25,-1.34)).to_track_quat('-Z','Y').to_euler()
la=bpy.data.lights.new('Large soft sky strip','AREA');la.shape='RECTANGLE';la.energy=740;la.size=6;la.size_y=3;la.color=(.78,.86,1.);light=bpy.data.objects.new('Large soft sky strip',la);coll.objects.link(light);light.location=(-1.2,2.0,3.85);light.rotation_euler=(Vector((1.6,2.5,.65))-light.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Real asset inspection');cam.clip_start=.008;cam.clip_end=200;obcam=bpy.data.objects.new('Inspection camera',cam);coll.objects.link(obcam);sc.camera=obcam
jobs=[('01-native-three-bay-front',(5.25,-2.37,2.65),(1.65,3.42,.79),27,'full'),('02-back-of-folded-stock',(-1.65,5.09,1.52),(1.65,3.14,.77),31,'full'),('03-folds-at-ordinary-eye',(2.53,1.10,1.72),(1.66,1.97,1.27),46,'full'),('04-rear-real-handed-draw',(.99,1.45,1.76),(1.63,1.93,1.284),55,'full'),('05-rear-flattened-negative',(.99,1.45,1.76),(1.63,1.93,1.284),55,'flat'),('06-seated-sole-and-zinc',(1.98,2.15,.364),(1.63,2.45,.119),64,'full'),('07-one-module-clay',(4.80,-.19,1.81),(1.65,1.45,.77),44,'clay'),('08-true-topology',(4.80,-.19,1.81),(1.65,1.45,.77),44,'wire'),('09-square-elevation-and-datum',(5.35,1.45,1.0),(1.65,1.45,.76),50,'single')]
manifest={}
for name,at,aim,lens,mode in jobs:
 if k.views and name[:2]not in k.views:continue
 for o,rr,role,mat in inst:
  solo=(rr=='Lydford0' or rr=='Lydford1'and role in ['PostShell','FittedCap','Sole','Studs']);o.hide_render=not solo if mode in ['clay','wire','single'] else False
  o.matrix_world=mat@Matrix.Diagonal((1,.04,1,1))if mode=='flat' and role.startswith('Blade')else mat
  sl=o.material_slots[0];sl.link='OBJECT'if mode in ['clay','wire']else'DATA'
  if mode in ['clay','wire']:sl.material=gray if mode=='clay'else wire
 obcam.location=at;obcam.rotation_euler=(Vector(aim)-obcam.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;sc.view_layers[0].update();sc.render.filepath=str((k.out/(name+'.png')).resolve());bpy.ops.render.render(write_still=True)
 def scr(pt):
  t=world_to_camera_view(sc,obcam,Vector(pt));return [t.x*830,(1-t.y)*524]
 manifest[name]={'cycles_cpu_samples':k.samples,'eye_blender_m':at,'target_blender_m':aim,'lens_mm':lens,'view':mode,'source_geometry_hash':hashlib.sha256(f.read_bytes()).hexdigest(),'datum_two_posts_meter_span': [scr((1.655,.45,.1)),scr((1.655,2.45,.1))],'true_height_1_3882m':[scr((1.655,.45,.1)),scr((1.655,.45,1.4882))],'output_sha256':hashlib.sha256((k.out/(name+'.png')).read_bytes()).hexdigest()};(k.out/'camera-actual-register.json').write_text(json.dumps(manifest,indent=2)+'\n');print('LYDFORD_ACTUAL_RENDER',name,flush=True)
