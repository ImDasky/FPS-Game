"""D-SIDEWALK-006 R2, D-CURB-006 R4 and three original road/sidewalk/curb bays with their native PBR sources in a CPU-only Blender optic. Godot native rendering is not claimed."""
from pathlib import Path
import hashlib,json,struct,sys,math,argparse
import bpy,numpy as np
from mathutils import Vector
ap=argparse.ArgumentParser();ap.add_argument('--street',type=Path,required=True);ap.add_argument('--zinc',type=Path,required=True);ap.add_argument('--r1',type=Path,required=True);ap.add_argument('--r3',type=Path,required=True);ap.add_argument('--r4',type=Path,required=True);ap.add_argument('--larkspur',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--views',nargs='*',default=[]);options=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);r=options.larkspur.resolve();H=options.street.resolve();Z=options.zinc.resolve();P=options.output.resolve();P.mkdir(exist_ok=True,parents=True);chosen=options.views;OP=options
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=80;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
sc.render.resolution_x=820;sc.render.resolution_y=530;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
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
def objread(p):
 v=[];n=[];t=[];f=[]
 for row in p.read_text().splitlines():
  a=row.split()
  if not a:continue
  if a[0]=='v':v.append(list(map(float,a[1:4])))
  elif a[0]=='vn':n.append(list(map(float,a[1:4])))
  elif a[0]=='vt':t.append([float(a[1]),1-float(a[2])]) # native Godot top-origin; actual registered source aligns
  elif a[0]=='f':
   ids=[[int(y)-1 for y in x.split('/')]for x in a[1:4]]
   assert all(q[0]==q[1]==q[2] for q in ids)
   f.extend([ids[0][0],ids[2][0],ids[1][0]]) # convert original CCW to native clockwise as GLB helper above
 return [{'p':np.array(v),'n':np.array(n),'uv':np.array(t),'i':f}]
# Shader parameters mirror this standalone scenic receiver; actual Godot headless tests check resources, not pixels.
def image_node(nt,p,space):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p),check_existing=True);n.image.colorspace_settings.name=space;return n
def aggregate():
 m=simple('Pebble Embedded Pavement · actual registered crop',(.4,.37,.3),.72);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 al=image_node(nt,r/'production/maps/aggregate-color.png','sRGB');no=image_node(nt,r/'production/maps/aggregate-normalgl.png','Non-Color');orm=image_node(nt,r/'production/maps/aggregate-orm.png','Non-Color')
 for n in [al,no,orm]:n.extension='EXTEND'
 sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(orm.outputs[0],sep.inputs[0]);nt.links.new(sep.outputs[1],bs.inputs['Roughness'])
 nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.72;nt.links.new(no.outputs[0],nn.inputs['Color']);nt.links.new(nn.outputs[0],bs.inputs['Normal'])
 nt.links.new(al.outputs[0],bs.inputs['Base Color']);return m
def zinc():
 m=simple('Exact retained small-zinc PBR',(.42,.44,.46),.6);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');dir=Z/'maps'
 for ch,target,space in [('BaseColor','Base Color','sRGB'),('Metallic','Metallic','Non-Color'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
  tex=image_node(nt,dir/('TEX_URB_Zinc_Weathered_001_'+ch+'.png'),space)
  if ch=='NormalGL':
   nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=1.;nt.links.new(tex.outputs[0],nn.inputs['Color']);nt.links.new(nn.outputs[0],bs.inputs['Normal'])
  else:nt.links.new(tex.outputs[0],bs.inputs[target])
 return m
patch=pbr('Older bonded Concrete040 patch','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],.62,.89);ag=aggregate();zin=zinc();part={}
for name,mat in [('CastField',conc),('OldPatch',patch),('SeatedJoints',bed),('GalvanizedRim',zin),('RemovableAggregate',ag),('LidSockets',zin)]:
 part[name]=objects(name,objread(r/'production'/(name+'-Near.obj')),[mat])[0]
oldroad=glb('D-ROAD-001');cs=glb('D-CURB-001');ss=glb('D-SIDEWALK-001')
def finite_granite():
 m=simple('Exact 13 finite physical granite faces',(.42,.4,.38),.66);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 def gt(fn,space):
  node=image_node(nt,OP.r1/'production/maps'/fn,space);node.extension='EXTEND';return node.outputs[0]
 col=gt('Color.png','sRGB');n=gt('NormalGL.png','Non-Color');packed=gt('ORM.png','Non-Color');ss0=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(packed,ss0.inputs[0]);nt.links.new(ss0.outputs[1],bs.inputs['Roughness']);nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.66;nt.links.new(n,nn.inputs['Color']);nt.links.new(nn.outputs[0],bs.inputs['Normal']);nt.links.new(col,bs.inputs['Base Color']);return m
G=finite_granite()
for nm,base,mt in [('OldWorkedGranite',OP.r3,G),('CroppedDutchman',OP.r1,G),('SeatedJoints',OP.r1,bed),('PointedRepairReturns',OP.r4,bed)]:
 objects('Actual Burnet '+nm,objread(base/'production'/(nm+'-Near.obj')),[mt])
for t in [-4.,0.,4.]:
 objects('Original R4 asphalt '+str(t),oldroad,[asphalt,asphalt],(-8,t,0),True)
 if t:
  objects('Original R2 curb '+str(t),cs,[stone,bed],(0,t,0));objects('Original R4 walk '+str(t),ss,[conc,bed],(0,t,0))
 for nm,mesh,mat in [('curb',cs,[stone,bed]),('walk',ss,[conc,bed])]:
  for ob in objects('Exact original left '+nm+str(t),mesh,mat,(-8.,t+4.,0.)):ob.rotation_euler[2]=math.pi
floor=simple('Test support beyond authored geometry',(.18,.18,.18),.9);bpy.ops.mesh.primitive_plane_add(size=32,location=(0.,2.,-.18));bpy.context.object.data.materials.append(floor)
sun=bpy.data.lights.new('Raking exterior directional','SUN');sun.energy=3.;sun.angle=.060;sun.color=(1.,.954,.90);light=bpy.data.objects.new('Exterior key',sun);sc.collection.objects.link(light);light.rotation_euler=Vector((.79,.40,-.35)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Physical camera');cam.clip_start=.006;cam.clip_end=100.;co=bpy.data.objects.new('Scene Camera',cam);sc.collection.objects.link(co);sc.camera=co
co.data.sensor_width=36.
clay=simple('Inspection: solid neutral, no maps',(.4,.4,.4),.78)
graz=(.67,2.325,.255);gaim=(1.09,2.93,.097)
views=[
 ('01-combined-at-ordinary-eye',(-.93,.39,1.62),(.69,2.58,.091),42,'normal'),
 ('02-opposite-side-inspection',(1.81,3.88,1.46),(.162,2.10,.09),41,'normal'),
 ('03-junction-closer',(-.43,1.17,.64),(.26,2.34,.09),36,'normal')]
lid=part['RemovableAggregate'];original=lid.data;flat=original.copy()
for v in flat.vertices:
 # Registered relief only; keep rim, blind troughs, all edge bevels & thickness.
 if v.co.z>.095:v.co.z=.0983
flat.normals_split_custom_set([(0.,0.,0.)]*len(flat.loops));flat.update()
for nm,p,aim,ls,mode in views:
 if chosen and nm[:2] not in chosen:continue
 lid.data=flat if mode=='flat'else original;lid.hide_render=mode=='removed';part['LidSockets'].hide_render=mode=='removed';sc.view_layers[0].material_override=clay if mode in ['flat','clay']else None
 co.location=p;co.rotation_euler=(Vector(aim)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=ls;sc.render.filepath=str(P/(nm+'.png'));bpy.ops.render.render(write_still=True);print('ACTUAL_TWO_SOURCE_RECEIVER',nm,flush=True)
