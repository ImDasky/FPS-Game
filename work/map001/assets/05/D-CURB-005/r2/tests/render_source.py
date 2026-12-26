"""True R2, native retained-resource arrays, incl full exact recovered roadway and adjoining objects. Offline Blender CPU renders only."""
from pathlib import Path
import hashlib,json,struct,sys,math
import bpy,numpy as np
from mathutils import Vector
r=Path(__file__).resolve().parents[1];E=r/'evidence';H=r/'host';P=r/'previews';P.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=64;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
sc.render.resolution_x=790;sc.render.resolution_y=510;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Exterior sky fill');sc.world.use_nodes=True;b=sc.world.node_tree.nodes.get('Background');b.inputs['Color'].default_value=(.72,.8,.89,1.);b.inputs['Strength'].default_value=.52
def simple(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;return m
def pbr(name,stem,channels,scale,fac):
 m=simple(name,(.45,.45,.45),.8);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');n=[]
 for ch,space in zip(channels,['sRGB','Non-Color','Non-Color']):
  node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(H/'textures'/(stem+ch+'.png')),check_existing=True);node.image.colorspace_settings.name=space;n.append(node)
 if fac!=1:
  mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=(fac,fac*.98,fac*.95,1.);nt.links.new(n[0].outputs[0],mult.inputs[1]);nt.links.new(mult.outputs[0],bs.inputs['Base Color'])
 else:nt.links.new(n[0].outputs[0],bs.inputs['Base Color'])
 nt.links.new(n[2].outputs[0],bs.inputs['Roughness']);a=nt.nodes.new('ShaderNodeNormalMap');a.inputs['Strength'].default_value=scale;nt.links.new(n[1].outputs[0],a.inputs['Color']);nt.links.new(a.outputs['Normal'],bs.inputs['Normal']);return m
stone=pbr('Original dressed limestone four-band', 'TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],.65,1.)
conc=pbr('Original hardened cast slab','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],.55,1.)
bed=pbr('Original recessed joint bedding','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],.68,.75)
asphalt=pbr('Original road closed foreground','Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.75,1.)
gray=simple('Flat gray all materials, no normal maps',(.42,.41,.395),.84)
def glb(k):
 p=H/(k+'-Near.glb');binary=p.read_bytes();l=struct.unpack_from('<I',binary,12)[0];j=json.loads(binary[20:20+l]);off=28+l
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];type0={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];arity={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']];return np.frombuffer(binary,dtype=type0,count=a['count']*arity,offset=off+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,arity)
 s=[]
 for m in j['meshes'][0]['primitives']:
  a=m['attributes'];s.append({'p':acc(a['POSITION']),'n':acc(a['NORMAL']),'uv':acc(a['TEXCOORD_0']),'i':acc(m['indices']).reshape(-1,3)[:,[0,2,1]].reshape(-1)}) # normalize to Godot's clockwise fronts
 return s
def objects(name,data,materials,pos=(0.,0.,0.),road=False):
 out=[]
 for idx,s in enumerate(data):
  vg=np.asarray(s['p']);ng=np.asarray(s['n']);vr=vg[:,[0,2,1]].copy();vr[:,1]*=-1;nr=ng[:,[0,2,1]].copy();nr[:,1]*=-1;ix=np.asarray(s['i'],int).reshape(-1,3)[:,[0,2,1]]
  mesh=bpy.data.meshes.new(name+str(idx));mesh.from_pydata(vr.tolist(),[],ix.tolist());mesh.update()
  ids=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',ids)
  uv=np.asarray(s['uv']).copy()
  if road:uv=np.column_stack(((vr[:,0]+pos[0])*.4,(-vr[:,1]-pos[1])*.4))
  uv[:,1]=1-uv[:,1];mesh.uv_layers.new(name='Original native UV').data.foreach_set('uv',uv[ids].astype('float32').reshape(-1))
  for p in mesh.polygons:p.use_smooth=True
  mesh.normals_split_custom_set([tuple(v) for v in nr[ids]])
  o=bpy.data.objects.new(name+str(idx),mesh);sc.collection.objects.link(o);o.location=pos;mesh.materials.append(materials[idx]);out.append(o)
 return out
fam={}
for kind in ['native','undropped-control']:
 fam[kind]=objects('Actual '+kind,json.loads((E/('Near-'+kind+'.json')).read_text()),[stone,bed,conc,bed])
oldroad=glb('D-ROAD-001');cs=glb('D-CURB-001');ss=glb('D-SIDEWALK-001')
for z in [-4,0,4]:objects('Recovered original road '+str(z),oldroad,[asphalt,asphalt],(-8,z,0),True)
for z in [-4,4]:
 objects('Recovered original terminal curb '+str(z),cs,[stone,bed],(0,z,0));objects('Recovered terminal sidewalk '+str(z),ss,[conc,bed],(0,z,0))
objects('Recovered raised rear terrace',ss,[conc,bed],(1.8,0,0))
base=simple('Inspection plinth, no gameplay function',(.19,.2,.209),.87);bpy.ops.mesh.primitive_plane_add(size=150.,location=(0,1,-.175));bpy.context.object.data.materials.append(base)
sun=bpy.data.lights.new('Low afternoon daylight','SUN');sun.energy=2.0;sun.angle=.075;sun.color=(1.,.944,.86);key=bpy.data.objects.new('Inspection sun',sun);sc.collection.objects.link(key)
cam=bpy.data.cameras.new('Player-height and matched engineering views');cam.clip_start=.017;cam.clip_end=180;obj=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(obj);sc.camera=obj
close=(-.61,.27,.245);look=(.23,1.04,.041);standing=(-1.47,-.49,1.55);stand_at=(.405,2.06,.054)
jobs=[('01-actual-street-crossing',standing,stand_at,32,'native',False),('02-actual-falling-stone-edge',close,look,43,'native',False),('03-actual-shoulder-clay',close,look,43,'native',True),('04-same-camera-undropped-reject',close,look,43,'undropped-control',True),('05-street-to-apron-crossfall',(-.28,1.79,.18),(1.10,2.24,.042),36,'native',False),('06-high-to-low-opposite',(1.27,3.47,.39),(.24,2.69,.038),43,'native',False),('07-whole-extent-neutral',(-2.635,-1.8,2.88),(.69,1.93,.046),39,'native',True)]
opts=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
for nm,loc,at,lens,k,cl in jobs:
 if opts and nm[:2] not in opts:continue
 for kn,ol in fam.items():
  for ob in ol:ob.hide_render=kn!=k
 key.rotation_euler=Vector((.54,.72,-.26)).to_track_quat('-Z','Y').to_euler();sc.view_layers[0].material_override=gray if cl else None
 obj.location=loc;obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;sc.render.filepath=str(P/(nm+'.png'));bpy.ops.render.render(write_still=True);print('REAL_SOURCE_RENDER',nm,flush=True)
