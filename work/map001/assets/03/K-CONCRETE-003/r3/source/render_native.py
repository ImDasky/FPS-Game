"""Actual Godot-imported triangle arrays rendered in Blender CPU.
No stylized/noise overlay or fabricated reference; output is NOT a Godot game screenshot.
blender -b --python source/render_native.py -- ROOT HOST/native-capture [admission ...]
Default first pass produces actual source photo and registered gray negative pair."""
from pathlib import Path
import sys,json,hashlib,math,os
import bpy,numpy as np
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]).resolve();cap=Path(argv[1]).resolve(); sel=set(argv[2:] or ['01','02','03','04','05'])
proof=root/'previews';proof.mkdir(exist_ok=True)
T=json.loads((cap/'transfer.json').read_text());assert not T['failures']
p=root/'production'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=64;sc.cycles.seed=9147;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('SERRIN_THREADS','3'));sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
sc.render.resolution_x=720;sc.render.resolution_y=540;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.render.film_transparent=False
sc.world=bpy.data.worlds.new('Neutral environment');sc.world.use_nodes=True;env=sc.world.node_tree.nodes.get('Background');env.inputs['Color'].default_value=(.50,.52,.56,1);env.inputs['Strength'].default_value=.35
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=0
def stat(name,color,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=0;b.inputs['IOR'].default_value=1.42;return m
clay=stat('Uniform clay, no textures, no normal map',(.32,.32,.32),.78);cut=stat('Unfinished coupon edge',(.28,.27,.25),.86)
def photo(role):
 m=stat('Original Serrin '+role,(.45,.45,.45),.78);ns=m.node_tree.nodes;ln=m.node_tree.links;b=ns.get('Principled BSDF')
 def tex(f,space):
  t=ns.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p/f),check_existing=True);t.image.colorspace_settings.name=space; t.interpolation='Linear';t.extension='REPEAT';return t.outputs['Color']
 ln.new(tex('Serrin_BaseColor.png','sRGB'),b.inputs['Base Color']);sp=ns.new('ShaderNodeSeparateColor');ln.new(tex('Serrin_ORM.png','Non-Color'),sp.inputs[0]);ln.new(sp.outputs['Green'],b.inputs['Roughness'])
 # AO supplies short-range indirect attenuation in Godot; do not paint AO into direct pigment here.
 nn=ns.new('ShaderNodeNormalMap');nn.space='TANGENT';nn.inputs['Strength'].default_value=1.;nn.uv_map='SourceUV';n=('Flat' if role=='Flat' else role+'Matched');ln.new(tex('Serrin_Normal'+n+'GL.png','Non-Color'),nn.inputs['Color']);ln.new(nn.outputs['Normal'],b.inputs['Normal'])
 return m
nearMat=photo('Near'); farMat=photo('Far'); flatMat=photo('Flat')
def move(v):return np.column_stack((v[:,0],-v[:,2],v[:,1]))
def read(k,s,n,typ,ncol):
 f=cap/(k+'-'+str(s)+'-'+n);return np.fromfile(f,dtype=typ).reshape(-1,ncol)
def rownorm(a):return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
parts={};corners=[]
for t in ['Near','FlatControl','Far']:
 ps=[]
 for s in [0,1]:
  vs=move(read(t,s,'xyz.f32','<f4',3));ns=rownorm(move(read(t,s,'norm.f32','<f4',3)));uv=read(t,s,'uv.f32','<f4',2).copy();uv[:,1]=1-uv[:,1]
  f=read(t,s,'tri.i32','<i4',3).copy();A=vs[f[:,1]]-vs[f[:,0]];B=vs[f[:,2]]-vs[f[:,0]];fn=np.cross(A,B);neg=np.einsum('ij,ij->i',fn,ns[f].mean(axis=1))<0;f[neg]=f[neg][:,::-1]
  me=bpy.data.meshes.new(t+str(s));me.from_pydata(vs.tolist(),[],f.tolist());me.update()
  polys=len(me.polygons);me.polygons.foreach_set('use_smooth',np.ones(polys,dtype=bool));me.update();layer=me.uv_layers.new(name='SourceUV');co=np.array(f,dtype='i').ravel()
  assert len(me.loops)==len(co);layer.data.foreach_set('uv',uv[co].ravel())
  # Set smoothing BEFORE authored loop normals. Verify the actual readback for all imported corners.
  me.normals_split_custom_set(ns[co].tolist());me.update()
  actual=np.empty(len(co)*3,'f');me.corner_normals.foreach_get('vector',actual);got=rownorm(actual.reshape(-1,3).astype('d'));want=rownorm(ns[co].astype('d'));err=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',got,want),-1,1)))
  assert np.percentile(err,99)<.16 and err.max()<.8,(t,s,float(np.percentile(err,99)),float(err.max()))
  corners.append({'tier':t,'surface':s,'native_triangles':len(f),'all_checked_corner_normals':len(co),'actual_normal_p99_max_degrees':[float(np.percentile(err,99)),float(err.max())]})
  ob=bpy.data.objects.new(t+'_face' if s==0 else t+'_section',me);sc.collection.objects.link(ob);me.materials.append(cut if s else (nearMat if t=='Near' else farMat if t=='Far' else flatMat));ob.hide_render=True;ps.append(ob)
 parts[t]=ps
(proof/'actual-corner-transfer.json').write_text(json.dumps(corners,indent=2)+'\n')
def visible(t,gray):
 for kind,obs in parts.items():
  for i,o in enumerate(obs):
   o.hide_render=kind!=t;o.data.materials[0]=clay if gray else cut if i else (nearMat if kind=='Near' else farMat if kind=='Far' else flatMat)
camdat=bpy.data.cameras.new("Registered actual camera");cam=bpy.data.objects.new("Camera",camdat);sc.collection.objects.link(cam);sc.camera=cam;camdat.sensor_width=36;camdat.clip_start=.002;camdat.clip_end=8
def orient(ob,aim):ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
def camera(loc,target,lens):cam.location=loc;orient(cam,target);camdat.lens=lens
sunD=bpy.data.lights.new('Daily low sun reference',type='SUN');sunD.energy=3.1;sunD.angle=math.radians(2.1)
sun=bpy.data.objects.new('Directional source',sunD);sc.collection.objects.link(sun)
def lighting(mode):
 # vector from surface toward source. Low / reverse are controlled raking and do not add baked shadows.
 direction={'neutral':(-.45,-.67,.75),'rake':(-.36,-.165,.92),'reverse':(.28,-.165,-.96),'low':(.74,-.23,.46)}[mode]
 sun.location=Vector(direction);orient(sun,(0,0,0));sunD.energy={'neutral':2.0,'rake':3.1,'reverse':3.1,'low':2.65}[mode]
 env.inputs['Strength'].default_value=.42 if mode=='neutral' else .20
def h(path):return hashlib.sha256(path.read_bytes()).hexdigest()
origin=(.392,-.83,.325);whole=(.38,0,.261);close=(.232,-.175,.470);look=(.265,0.,.397)
reg=[
 ('01','01-actual-player-distance','Near',False,origin,whole,34,'neutral','Whole usable panel, 0.84 m lens-to-target. Active actual native near mesh, concrete pigment and corrected near roughness/normal.'),
 ('02','02-actual-grazing-seam','Near',False,close,look,38,'rake','Actual first joint and adjacent grain, viewing-distance 0.192 m, natural mineral response.'),
 ('03','03-clay-actual-rake','Near',True,close,look,38,'rake','Exact camera/light for 04: uniform clay only, no textures or normal maps.'),
 ('04','04-clay-flat-control','FlatControl',True,close,look,38,'rake','Identical camera/light/clay; deliberate native planar-front negative, same footprint and thickness.'),
 ('05','05-clay-reverse','Near',True,close,look,38,'reverse','Same geometry/eye, deliberately reversed directional source.'),
 ('06','06-lower-seam-alternate','Near',False,(.591,-.248,.176),(.58,0,.15),35,'low','Separate lower two-board junction, 0.25 m source-only local view.'),
 ('07','07-distance-far','Far',False,origin,whole,34,'neutral','Same neutral overview: actual reduced tier; measure triangle count from native readback, independently compensated normal field.')]
ledger={}
for id0,n,t,g,loc,tar,l,lt,desc in reg:
 if id0 not in sel:continue
 visible(t,g);camera(loc,tar,l);lighting(lt);f=proof/(n+'.png');sc.render.filepath=str(f);bpy.ops.render.render(write_still=True)
 ledger[n]={'sha256':h(f),'bytes':f.stat().st_size,'source':'Blender 4.3.2 Cycles CPU from actual imported Godot point/normal/UV/index arrays; no native GPU or game screenshots','actual_corner_transfer':'actual-corner-transfer.json','source_mesh':t,'no_textures_or_maps':g,'camera_m':list(loc),'look_at_m':list(tar),'distance_m':float((Vector(loc)-Vector(tar)).length),'focal_mm':l,'lighting':lt,'samples_max':sc.cycles.samples,'pixels':[sc.render.resolution_x,sc.render.resolution_y],'note':desc}
 master=proof/'frames.json';prior=json.loads(master.read_text()) if master.exists() else {};prior.update(ledger);master.write_text(json.dumps(prior,indent=2)+'\n')
 print('FROZEN',n,ledger[n]['sha256'],flush=True)

