"""D-CURB-006 actual native geometry / UV / source channels, exact R4 road / pavement and R2 curb. Offline Blender CPU inspection only."""
from pathlib import Path
import hashlib,json,struct,sys,math
import bpy,numpy as np
from mathutils import Vector
import argparse
ap=argparse.ArgumentParser();ap.add_argument('--street',type=Path,required=True);ap.add_argument('--r1',type=Path,required=True);ap.add_argument('--r3',type=Path,required=True);ap.add_argument('--views',nargs='*',default=['02','03']);OP=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);r=Path(__file__).resolve().parents[1];one=OP.r1.resolve();three=OP.r3.resolve();H=OP.street.resolve();P=r/'previews';P.mkdir(exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=56;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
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
def finite_granite():
 m=simple('Original 13 registered granite faces, original clear dielectric',(.42,.4,.38),.66);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 def tex(fn,cc):
  q=nt.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(one/'production/maps'/fn),check_existing=True);q.image.colorspace_settings.name=cc;q.extension='EXTEND';return q.outputs[0]
 tx=tex('Color.png','sRGB');norm=tex('NormalGL.png','Non-Color');packed=tex('ORM.png','Non-Color')
 ss=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(packed,ss.inputs[0]);nt.links.new(ss.outputs[1],bs.inputs['Roughness'])
 nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.66;nt.links.new(norm,nn.inputs['Color']);nt.links.new(nn.outputs['Normal'],bs.inputs['Normal']);nt.links.new(tx,bs.inputs['Base Color']);bs.inputs['Metallic'].default_value=0.
 return m
g=finite_granite();Pth=r/'production';part={}
for name,mat in [('OldWorkedGranite',g),('CroppedDutchman',g),('SeatedJoints',bed)]:
 part[name]=objects(name,objread((three if name=='OldWorkedGranite'else one)/'production'/(name+'-Near.obj')),[mat])[0]
point=objects('Fitted recessed pointing only',objread(r/'production/PointedRepairReturns-Near.obj'),[bed])[0]
oldroad=glb('D-ROAD-001');cs=glb('D-CURB-001');ss=glb('D-SIDEWALK-001')
for t in [-4.,0.,4.]:
 objects('Original R4 road '+str(t),oldroad,[asphalt,asphalt],(-8,t,0),True)
 if t:objects('Actual R2 original curb '+str(t),cs,[stone,bed],(0,t,0))
 for xx in [0,1.8,3.6]:objects('Original R4 adjacent walk '+str((xx,t)),ss,[conc,bed],(xx,t,0))
floor=simple('Test base outside authored geometry',(.18,.185,.193),.88);bpy.ops.mesh.primitive_plane_add(size=140.,location=(0.,2.,-.175));bpy.context.object.data.materials.append(floor)
sun=bpy.data.lights.new('Low exterior key, physical shadows','SUN');sun.energy=2.;sun.angle=.065;sun.color=(1.,.955,.893);key=bpy.data.objects.new('Sun',sun);sc.collection.objects.link(key)
cam=bpy.data.cameras.new('Actual corrective stone inspection');cam.clip_start=.007;cam.clip_end=150.;ob=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(ob);sc.camera=ob
T=1.834;c=(-.243,T-.133,.188);aim=(.054,T,.088);j=[('01-actual-along-street',(-1.35,.17,1.55),(.12,2.04,.085),38,'native',False),('02-cropped-granite-native',c,aim,51,'native',False),('03-matched-gray-real',c,aim,51,'native',True),('04-gray-open-seat',c,aim,51,'removed',True),('05-gray-planted-raised-reject',c,aim,51,'raised',True),('06-opposite-roadside-view',(-.35,T+.35,.32),(.050,T,.082),53,'native',False),('07-finish-repair-removed',c,aim,51,'removed',False),('08-four-metre-interface-granite-to-limestone',(-1.94,-.64,.83),(.11,1.98,.087),47,'native',False),('09-neutral-module-whole',(-1.50,1.1,2.74),(.06,2.,.083),32,'native',True)]
j += [('10-unpointed-R3-control',c,aim,51,'unpointed',False),('11-unpointed-clay-control',c,aim,51,'unpointed',True)]
opts=OP.views
for nm,loc,at,lens,mode,cl in j:
 if opts and nm[:2]not in opts:continue
 patch=part['CroppedDutchman'];point.hide_render=mode=='unpointed';patch.hide_render=mode=='removed';patch.location.z=.008 if mode=='raised' else 0.
 key.rotation_euler=Vector((.48,.70,-.37)).to_track_quat('-Z','Y').to_euler();sc.view_layers[0].material_override=gray if cl else None
 ob.location=loc;ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;sc.render.filepath=str(P/(nm+'.png'));bpy.ops.render.render(write_still=True);print('ACTUAL_CROPPED_GRANITE_RENDER',nm,flush=True)
