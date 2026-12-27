"""Original preserved A and newly scanned B: actual Godot-imported vertices/registration, not invented texture swatches.
Two independent source panels, held until visual examination. Never describe these Blender CPU plates as Godot GPU screenshots."""
import bpy,numpy as np,math,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:];host=Path(argv[0]).resolve();dst=Path(argv[1]).resolve();dst.mkdir(exist_ok=True,parents=True);ticket=json.loads((host/'two-distinct-native.json').read_text());assert not ticket['errors'];todo=set(argv[2:] or ['01','02','03','04','05','06'])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48;sc.cycles.seed=7402;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.017;sc.cycles.max_bounces=4
sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=1152;sc.render.resolution_y=520;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.view_settings.view_transform='AgX'
sc.world=bpy.data.worlds.new('Fixed neutral bench');sc.world.use_nodes=True;wn=sc.world.node_tree.nodes;wl=sc.world.node_tree.links;en=wn.get('Background');en.inputs[0].default_value=(.56,.57,.61,1);en.inputs[1].default_value=.38
bb=wn.new('ShaderNodeBackground');bb.inputs[0].default_value=(.037,.046,.053,1);bb.inputs[1].default_value=.8;l=wn.new('ShaderNodeLightPath');sh=wn.new('ShaderNodeMixShader');wl.new(l.outputs['Is Camera Ray'],sh.inputs[0]);wl.new(en.outputs[0],sh.inputs[1]);wl.new(bb.outputs[0],sh.inputs[2]);wl.new(sh.outputs[0],wn.get('World Output').inputs[0])
def material(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.35;return m
clay=material('Source-independent neutral clay',(.38,.38,.38),.78);cut=material('Cut return',(.32,.31,.29),.86)
def photo(tag):
 loc=host/'Map001/Materials'/('K-CONCRETE-003' if tag=='A' else 'K-CONCRETE-003-B');m=material('Actual cast finish '+tag,(.4,.4,.4),.7);ns=m.node_tree.nodes;ln=m.node_tree.links;b=ns.get('Principled BSDF')
 def tex(n,c):
  v=ns.new('ShaderNodeTexImage');v.image=bpy.data.images.load(str(loc/('Serrin_'+n+'.png')),check_existing=True);v.image.colorspace_settings.name=c;v.interpolation='Linear';return v.outputs['Color']
 ln.new(tex('BaseColor','sRGB'),b.inputs['Base Color']);sep=ns.new('ShaderNodeSeparateColor');ln.new(tex('ORM','Non-Color'),sep.inputs[0]);ln.new(sep.outputs['Green'],b.inputs['Roughness']);n=ns.new('ShaderNodeNormalMap');n.space='TANGENT';n.uv_map='RegisteredUV';ln.new(tex('NormalNearMatchedGL','Non-Color'),n.inputs['Color']);ln.new(n.outputs['Normal'],b.inputs['Normal']);return m
meshes={};materials={};trans=[]
def move(x):return np.column_stack([x[:,0],-x[:,2],x[:,1]])
for code in ['A','B']:
 cap=host/('capture-'+code);proof=json.loads((cap/'transfer.json').read_text());assert not proof['failures'];materials[code]=photo(code)
 for side in range(2):
  stem=cap/('Near-'+str(side));read=lambda n,dt,c:np.fromfile(str(stem)+'-'+n,dtype=dt).reshape(-1,c)
  v=move(read('xyz.f32','<f4',3));u=read('uv.f32','<f4',2).copy();u[:,1]=1-u[:,1];n=move(read('norm.f32','<f4',3));n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
  tri=read('tri.i32','<i4',3).copy();fn=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]]);bad=np.einsum('ij,ij->i',fn,n[tri].mean(axis=1))<0;tri[bad]=tri[bad][:,::-1]
  me=bpy.data.meshes.new(code+str(side));me.from_pydata(v.tolist(),[],tri.tolist());me.update();me.polygons.foreach_set('use_smooth',np.ones(len(tri),'?'));me.update();ly=me.uv_layers.new(name='RegisteredUV');ix=tri.ravel();ly.data.foreach_set('uv',u[ix].ravel());me.normals_split_custom_set(n[ix].tolist());me.update();z=np.empty(len(ix)*3,'f');me.corner_normals.foreach_get('vector',z);zz=z.reshape(-1,3);DEL=np.linalg.norm(zz-n[ix],axis=1);assert np.percentile(DEL,99)<.0028 and DEL.max()<.014
  meshes[code,side]=me;trans.append({'tag':code,'surface':side,'native_triangles':len(tri),'max_verified_corner_normal_delta':float(DEL.max())});me.materials.append(cut if side else materials[code])
def obj(name,mesh,offset):ob=bpy.data.objects.new(name,mesh);sc.collection.objects.link(ob);ob.location=(offset,0,0);return ob
instances={(slot,code,side):obj(slot+code+str(side),meshes[code,side],0. if slot=='L' else .768) for slot in ['L','R'] for code in ['A','B'] for side in range(2)}
sunD=bpy.data.lights.new('Fixed raking sun','SUN');sunD.angle=math.radians(3.0);sunD.energy=2.4;sun=bpy.data.objects.new('Fixed raking sun',sunD);sc.collection.objects.link(sun)
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(close):
 direct=(-.8,-.28,.59) if close else (-.61,-.56,.65);sun.location=direct;point(sun,(0,0,0));en.inputs[1].default_value=.23 if close else .42
camd=bpy.data.cameras.new('Registered A/B camera');cam=bpy.data.objects.new('Registered A/B camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.sensor_width=36;camd.clip_start=.001;camd.clip_end=10
spec=[('01','01-joined-original-and-secondary','A','B',False,False),('02','02-duplicated-original-control','A','A',False,False),('03','03-secondary-actual-fin-close',None,'B',False,True),('04','04-original-same-coordinate-close',None,'A',False,True),('05','05-secondary-clay-close',None,'B',True,True),('06','06-original-clay-identical-close',None,'A',True,True)]
res=[]
for num,name,L,R,cl,close in spec:
 if num not in todo:continue
 for (slot,code,side),ob in instances.items():ob.hide_render=(code!=(L if slot=='L' else R))
 for (code,side),me in meshes.items():me.materials[0]=clay if cl else cut if side else materials[code]
 light(close)
 if close:
  sc.render.resolution_x=800;sc.render.resolution_y=570;camd.type='PERSP';camd.lens=38;aim=(.768+.603,0,.512-.120);pos=(aim[0]-.084,-.238,aim[2]+.055)
 else:
  sc.render.resolution_x=1152;sc.render.resolution_y=520;camd.type='ORTHO';camd.ortho_scale=1.63;aim=(.768,0,.256);pos=(.768,-1.34,.256)
 cam.location=pos;point(cam,aim);f=dst/(name+'.png');sc.render.filepath=str(f);bpy.ops.render.render(write_still=True);res.append({'name':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'left':L,'right':R,'textureless':cl,'camera_m':list(pos),'aim_m':list(aim),'actual_native_mesh':'Near from distinct authored A/B' if L!='A' or R!='A' else 'Original A repeated as identical raw-control inputs; no UV offsets or tint tricks'});(dst/'actual-two-panel-renders.json').write_text(json.dumps({'scope':'Actual Godot-imported triangles/UVs/normals and decoded original material images rendered in Blender Cycles CPU. Two authored panels, not whole-map proof; no GPU or art grade.','source_normals':trans,'frames':res},indent=2)+'\n');print(f.name,flush=True)
