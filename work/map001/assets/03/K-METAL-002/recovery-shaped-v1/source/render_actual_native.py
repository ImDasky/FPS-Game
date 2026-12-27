"""Actual physical and deliberately flat controls, built from mesh data *read back* from Godot 4.8. CPU Cycles, not game-frame or original archive evidence."""
import bpy,numpy as np,sys,math,json,hashlib
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];host=Path(args[0]).resolve();out=Path(args[1]).resolve();out.mkdir(exist_ok=True,parents=True);cap=host/'native-panels';proof=json.loads((cap/'native-proof.json').read_text());assert not proof['errors']
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=56;s.cycles.seed=8951;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.020;s.cycles.max_bounces=5
s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=800;s.render.resolution_y=650;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('Actual neutral metal inspection studio');s.world=w;w.use_nodes=True;ns=w.node_tree.nodes;ln=w.node_tree.links;stem=ns.get('Background');stem.inputs[0].default_value=(.48,.54,.62,1);stem.inputs[1].default_value=.55
bg=ns.new('ShaderNodeBackground');bg.inputs[0].default_value=(.035,.044,.056,1);bg.inputs[1].default_value=.62;lp=ns.new('ShaderNodeLightPath');mix=ns.new('ShaderNodeMixShader');ln.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);ln.new(stem.outputs[0],mix.inputs[1]);ln.new(bg.outputs[0],mix.inputs[2]);ln.new(mix.outputs[0],ns.get('World Output').inputs[0])
def mat(name,base,rough,metal):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*base,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
clay=mat('Uniform gray — no color texture or normal map',(.36,.36,.36),.81,0);edge=mat('Cut witness only',(.3,.33,.38),.49,.93)
def scanned(role):
 m=mat('Physical scan '+role,(.45,.45,.45),.64,1);ns=m.node_tree.nodes;ln=m.node_tree.links;b=ns.get('Principled BSDF')
 def tex(r,space):
  f=host/'textures'/('TEX_URB_Corrugated_Iron_001_'+r+'.png');q=ns.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(f),check_existing=True);q.image.colorspace_settings.name=space;q.interpolation='Linear';return q.outputs['Color']
 for r,k,c in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('Metallic','Metallic','Non-Color')]:ln.new(tex(r,c),b.inputs[k])
 n=ns.new('ShaderNodeNormalMap');n.space='TANGENT';n.uv_map='SourceCrop';ln.new(tex(role,'Non-Color'),n.inputs['Color']);ln.new(n.outputs['Normal'],b.inputs['Normal']);return m
formed=scanned('NormalResidualGL');flat=scanned('NormalGL');parts={};tproof=[]
def tobl(a):return np.column_stack([a[:,0],-a[:,2],a[:,1]])
for tier in ['Near','Far','FlatControl']:
 obs=[];nt=0
 for side in range(2):
  stem=cap/(tier+'-'+str(side));read=lambda k,dt,n:np.fromfile(str(stem)+'-'+k,dt).reshape(-1,n)
  v=tobl(read('xyz.f32','<f4',3));n=tobl(read('norm.f32','<f4',3));uv=read('uv.f32','<f4',2).copy();uv[:,1]=1.-uv[:,1];f=read('tri.i32','<i4',3).copy();g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);wrong=np.einsum('ij,ij->i',g,n[f].mean(1))<0;f[wrong]=f[wrong][:,::-1]
  me=bpy.data.meshes.new(tier+str(side));me.from_pydata(v.tolist(),[],f.tolist());me.update();me.polygons.foreach_set('use_smooth',np.ones(len(f),'?'));me.update();layer=me.uv_layers.new(name='SourceCrop');loop=f.ravel();layer.data.foreach_set('uv',uv[loop].ravel());me.normals_split_custom_set(n[loop].tolist());me.update()
  x=np.empty(len(loop)*3,'f');me.corner_normals.foreach_get('vector',x);err=np.linalg.norm(x.reshape(-1,3)-n[loop],axis=1);assert err.max()<.008 and np.percentile(err,99)<.001,(tier,side,err.max())
  obj=bpy.data.objects.new(tier+' '+str(side),me);s.collection.objects.link(obj);obj.hide_render=True;me.materials.append(edge if side else formed);obs.append(obj);nt+=len(f)
  tproof.append({'tier':tier,'side':side,'native_triangles':len(f),'native_loop_normal_max_distance':float(err.max())})
 parts[tier]=obs
 assert nt==next(row['triangles'] for row in proof['source_to_native_probe_records'] if row['tier']==tier)
def point(ob,at):ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
def area(name,xyz,power,wide,high):
 d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=wide;d.size_y=high;d.energy=power;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=xyz;point(o,(.18,0,.16));return o
box=area('Broad overhead metal reflection',(-.26,-.63,.78),22.,.73,.51);card=area('Vertical side reflection strip',(.75,-.18,.37),16.,.16,.71)
dn=bpy.data.lights.new('Low directional clay key','SUN');dn.angle=math.radians(2.5);dn.energy=2.7;sun=bpy.data.objects.new('Low raking key',dn);s.collection.objects.link(sun);sun.location=(1.1,-.24,.51);point(sun,(.18,0,.16))
c=bpy.data.cameras.new('Fixed matched camera');o=bpy.data.objects.new('Camera',c);s.collection.objects.link(o);s.camera=o;c.lens=40;c.sensor_width=36;c.clip_start=.002;c.clip_end=10;o.location=(.48,-.495,.417);point(o,(.185,0,.167))
ledger=[]
for name,t,kind in [('01-repaired-actual-scan','Near','material'),('02-repaired-clay-rake','Near','clay'),('03-flat-clay-same-camera','FlatControl','clay'),('04-flat-raw-normal-same-camera','FlatControl','material'),('05-far-actual','Far','material')]:
 for tier,obs in parts.items():
  for side,ob in enumerate(obs):
   ob.hide_render=tier!=t;ob.data.materials[0]=clay if kind=='clay' else edge if side else formed if tier!='FlatControl' else flat
 box.hide_render=kind=='clay';card.hide_render=kind=='clay';stemw=w.node_tree.nodes.get('Background');stemw.inputs[1].default_value=.23 if kind=='clay' else .55
 f=out/(name+'.png');s.render.filepath=str(f);bpy.ops.render.render(write_still=True);ledger.append({'name':f.name,'tier':t,'kind':kind,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()});(out/'actual-renders.json').write_text(json.dumps({'method':'Blender 4.3.2 CPU Cycles, actual reopened Godot mesh material inputs. Matched lens, camera, sunlight for matched clay; no proof of Godot graphics or shipped map.','native_face_transfer':tproof,'frames':ledger},indent=2)+'\n');print(f.name,flush=True)
