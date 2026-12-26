"""Actual exact static OBJ and atlas in Cycles CPU. Loop-index / position matched normal transfer; no generated image."""
import bpy,sys,math,json,hashlib,time,os
from pathlib import Path
import numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1];a=root/'production/Map001/Props/C-SHELVING-002';R=root/'render';R.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
def G(x):return (x[0],-x[2],x[1])
def create(name,file):
 v=[];t=[];n=[];faces=[];grp=[];active=None
 for line in file.read_text().splitlines():
  p=line.split()
  if not p:continue
  if p[:2]==['#','component']:active=p[2]
  elif p[0]=='v':v.append(G(tuple(map(float,p[1:4]))))
  elif p[0]=='vt':t.append(tuple(map(float,p[1:3])))
  elif p[0]=='vn':n.append(G(tuple(map(float,p[1:4]))))
  elif p[0]=='f':faces.append([[int(w)-1 for w in q.split('/')]for q in p[1:]]);grp.append(active)
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],[[e[0]for e in f]for f in faces]);mesh.update();uv=mesh.uv_layers.new(name='Exact metric source UVs')
 ln=[None]*len(mesh.loops)
 for poly,face in zip(mesh.polygons,faces):
  fl={s[0]:s for s in face};poly.use_smooth=True
  for li in poly.loop_indices:
   s=fl[mesh.loops[li].vertex_index];uv.data[li].uv=t[s[1]];ln[li]=n[s[2]]
 mesh.normals_split_custom_set(ln);mesh.update()
 rep=np.array([tuple(n.vector)for n in mesh.corner_normals]);ori=np.array(ln);scores=np.clip((rep*ori).sum(axis=1)/(np.linalg.norm(rep,axis=1)*np.linalg.norm(ori,axis=1)),-1,1)
 err=np.degrees(np.arccos(scores));print('CUSTOM_CORNER_N',name,len(ln),np.percentile(err,95),err.max(),flush=True)
 (root/'proof'/(name+'-source-normal-transfer.json')).write_text(json.dumps({'original_obj_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'mapped_by_source_face_and_loop_vertex':True,'n':int(len(err)),'p95_deg':float(np.percentile(err,95)),'max_deg':float(err.max()),'above_2deg':int((err>2).sum())},indent=2)+'\n')
 if (err>2).any():raise RuntimeError('render normals do not match source; no false visual proof')
 ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
 return ob,mesh,faces,grp
def material(name,c,rough,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
# Exact source assets only; the installation coordinates come from native receiving QA.
R0=root.parent
A10=Path(os.environ.get('MARIN_A10_GLB',R0/'receiver/A10/art/kit/industrial_storage_bay_a10/IndustrialStorageBayA10.glb'))
rook=Path(os.environ.get('MARIN_ROOK_SOURCE',R0/'durable/C-PLATE_CUP_BOTTLE-001/r3-native/project/Map001/Props/C-PLATE_CUP_BOTTLE-001'))
dona=Path(os.environ.get('MARIN_SELLa_SOURCE',R0/'table003-r2/production/Map001/Props/C-TABLE-003'))
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert hashfile(A10)=='7424a3b5078f6abfef4011405ecf16879aa1d858114335564b5481e98c350146'
def tex(m,f,color,repeat=True):
 tree=m.node_tree;tx=tree.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB'if color else 'Non-Color';tx.image=im;tx.extension='REPEAT'if repeat else'EXTEND';return tx.outputs['Color']
def normal(m,route,strength):
 tree=m.node_tree;ns=tree.nodes.new('ShaderNodeNormalMap');ns.inputs['Strength'].default_value=strength
 tree.links.new(route,ns.inputs['Color']);tree.links.new(ns.outputs['Normal'],tree.nodes['Principled BSDF'].inputs['Normal'])
def pbr(n,where,stem,chans):
 m=material(n,(.4,.4,.4),.5);t=m.node_tree;p=t.nodes['Principled BSDF']
 for ch,slot in chans:
  c=tex(m,where/(stem+ch+'.png'),ch=='BaseColor',False)
  if slot=='Normal':normal(m,c,1)
  else:t.links.new(c,p.inputs[slot])
 return m
W=material('Sella | original Wood092 coated face',(.35,.27,.16),.5);T=W.node_tree;pb=T.nodes['Principled BSDF']
T.links.new(tex(W,dona/'textures/Wood092_Color.png',True),pb.inputs['Base Color'])
mul=T.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY_ADD';mul.inputs[1].default_value=.82;mul.inputs[2].default_value=.09;T.links.new(tex(W,dona/'textures/Wood092_Roughness.png',False),mul.inputs[0])
limit=T.nodes.new('ShaderNodeClamp');limit.inputs['Min'].default_value=.18;limit.inputs['Max'].default_value=.82;T.links.new(mul.outputs[0],limit.inputs['Value']);T.links.new(limit.outputs[0],pb.inputs['Roughness']);normal(W,tex(W,dona/'textures/Wood092_NormalGL.png',False),.72)
E=material('Sella | original cut end grain only',(.25,.17,.10),.548);E.node_tree.links.new(tex(E,dona/'textures/Sella_original_endcut.png',True),E.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
F=pbr('Marin | painted steel, rolled zinc, phenolic',a/'textures','Marin_Frame_',[('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal'),('Metallic','Metallic')])
M=pbr('Rook | actual original R3 glazed stoneware',rook/'textures','RookMug_',[('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')])
clay=material('Common textureless neutral clay',(.46,.46,.46),.68)
tablepos=np.array((2.035,0,-.332));cupworld=tablepos+np.array((.245,.5329,-.052))
wo,wm,faces,groups=create('Marin-Wood-Near',a/'meshes/SM_Marin_wood_Near.obj');wo.location=G(tablepos);wm.materials.append(W);wm.materials.append(E)
for p in wm.polygons:
 mask=[abs(wm.uv_layers.active.data[i].uv.y)>90 for i in p.loop_indices];assert len(set(mask))==1
 p.material_index=int(mask[0])
fo,fm,ff,fg=create('Marin-Frame-Near',a/'meshes/SM_Marin_steel_Near.obj');fo.location=G(tablepos);fm.materials.append(F)
mu,mm,_,_=create('Rook-R3-original-for-scale',rook/'meshes/SM_RookMug_Near.obj');mu.location=G(cupworld);mm.materials.append(M)
# Fourth fixture in the actual native receiver at the other side, not an empty set.
F2=pbr('Sella | end-room leather/brass/feet',dona/'textures','Sella_fittings_',[('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal'),('Metallic','Metallic')])
old,oldmesh,_,_=create('Other-real-Sella-wood',dona/'meshes/SM_Sella_wood_Near.obj');old.location=G((-1.920,0,-.4737));oldmesh.materials.append(W);oldmesh.materials.append(E)
for po in oldmesh.polygons:po.material_index=int(abs(oldmesh.uv_layers.active.data[po.loop_start].uv.y)>90)
oldfo,oldfm,_,_=create('Other-real-Sella-frame',dona/'meshes/SM_Sella_fitting_Near.obj');oldfo.location=old.location;oldfm.materials.append(F2)
mu2=mu.copy();mu2.data=mu.data;bpy.context.collection.objects.link(mu2);mu2.location=G((-1.716,.7995,-.3887))
existing=set(bpy.context.scene.objects);bpy.ops.import_scene.gltf(filepath=str(A10),merge_vertices=False)
donors=[o for o in bpy.context.scene.objects if o not in existing and o.type=='MESH'];assert len(donors)==2
for ob in donors:
 ma=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=ma;ob.location.x-=.648
 oo=ob.copy();oo.data=ob.data;bpy.context.collection.objects.link(oo);oo.location.x+=1.296
def box(n,s,loc,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=G(loc));q=bpy.context.object;q.name=n;q.dimensions=(s[0],s[2],s[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);q.data.materials.append(mat)
fm0=material('Fitting room ground',(.25,.265,.25),.79);wall=material('Fitting room rear paint',(.48,.50,.44),.78);pl=material('Rigid undercut',(.25,.255,.233),.73)
box('Real A10 receiver floor',(5.8,.12,3.3),(0,-.06,.05),fm0);box('Real A10 back wall',(5.8,2.35,.12),(0,1.175,-.72),wall)
box('Real A10 low upstand',(5.8,.145,.053),(0,.0725,-.635),pl);box('Real A10 aisle return',(2.95,1.95,.12),(0,.975,1.069),wall)
s=bpy.context.scene;w=bpy.data.worlds.new('Neutral overcast diffuse source');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.80,.85,.90,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.38
def area(n,pt,at,power,w,h,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=c;q=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(q);q.location=G(pt);q.rotation_euler=(Vector(G(at))-q.location).to_track_quat('-Z','Y').to_euler()
area('Original receiving room front key',(3.15,2.25,1.06),(2.02,.47,-.32),108,1.45,1.78,(1,.91,.80))
area('High long window',(1.27,2.10,-.12),(2.0,.49,-.32),74,.9,1.6,(.85,.94,1))
area('Rear soft ambient',(-1.2,2.4,.09),(0,.75,-.32),120,1.1,.9,(.9,.92,.96))
C=bpy.data.cameras.new('Standing/close technical camera');cam=bpy.data.objects.new('Inspection camera',C);bpy.context.collection.objects.link(cam);s.camera=cam;C.clip_start=.01
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('MARIN_SAMPLES','64'));s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.028;s.cycles.seed=991
s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=int(os.environ.get('MARIN_WIDTH','670'));s.render.resolution_y=round(s.render.resolution_x*.74);s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
# Eye/aim offsets from table foot. Standing view is 1.55m; adjacent shelf and mug serve as actual scale.
views=[
 ('01-native-fixture-source-eye',(.67,1.55,1.76),(.0,.538,-.008),47,'near'),
 ('02-side-keeper-and-deck',(.85,.83,.46),(.49,.50,.054),48,'near'),
 ('03-side-keeper-clay',(.85,.83,.46),(.49,.50,.054),48,'clay'),
 ('04-lower-lifted-view',(-.72,.44,.85),(-.31,.44,.005),42,'near'),
]
for name,eye,at,lens,mode in views:
 if os.environ.get('MARIN_ONLY')and name not in os.environ['MARIN_ONLY'].split(','):continue
 path=R/(name+'.png')
 if path.exists() and (R/(name+'.json')).exists():continue
 eye=tablepos+np.array(eye);at=tablepos+np.array(at);cam.location=G(eye);C.lens=lens;cam.rotation_euler=(Vector(G(at))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(path)
 wo.material_slots[0].material=clay if mode=='clay'else W;wo.material_slots[1].material=clay if mode=='clay'else E;fo.material_slots[0].material=clay if mode=='clay'else F
 start=time.time();bpy.ops.render.render(write_still=True)
 (R/(name+'.json')).write_text(json.dumps({'actual_source_Cycles_CPU':True,'actual_asset':name,'file':path.name,'exact_sha256':hashfile(path),'eye_m':eye.tolist(),'aim_m':at.tolist(),'lens_mm':lens,'resolution':[s.render.resolution_x,s.render.resolution_y],'samples':s.cycles.samples,'elapsed_seconds':round(time.time()-start,2),'wood_faces':hashfile(a/'meshes/SM_Marin_wood_Near.obj'),'fittings':hashfile(a/'meshes/SM_Marin_steel_Near.obj'),'Rook_R3_exact_mesh':hashfile(rook/'meshes/SM_RookMug_Near.obj'),'A10_G218_GLTF':hashfile(A10),'transform_from_native_receiving_test':True,'native_game_screenshot':False,'GPU_perf':False},indent=2)+'\n')
