"""CPU source light study for the exposure profile: actual loggia + native Rook mug.
Usage: blender -b -t 4 -P source/render_receiver.py -- LOGGIA_SOURCE DONOR_HOST MUG_PROJECT TMP_DIR [test|full]
The same scene-linear sample buffer is used for every before/after/control; these
are not screenshots of a Godot renderer. There is no duplicate deliverable mesh.
"""
import bpy,sys,os,hashlib,json,math
import numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
A=list(map(Path,sys.argv[sys.argv.index('--')+1:])); log=A[0].resolve();host=A[1].resolve();mug=A[2].resolve();dst=A[3].resolve();dst.mkdir(parents=True,exist_ok=True);quick=len(A)>4 and str(A[4])=='test'
r=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=12 if quick else 256;sc.cycles.use_denoising=False;sc.cycles.adaptive_min_samples=6 if quick else 64;sc.cycles.adaptive_threshold=.08 if quick else .018;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=4;sc.cycles.glossy_bounces=3
sc.render.resolution_x=790;sc.render.resolution_y=474;sc.render.resolution_percentage=55 if quick else 100;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='32';sc.render.image_settings.exr_codec='ZIP';sc.render.threads_mode='FIXED';sc.render.threads=4
sc.view_settings.view_transform='Standard';sc.world=bpy.data.worlds.new('Open courtyard sky');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.69,.77,.92,1);bg.inputs['Strength'].default_value=.66
PINS={};MESH={}
def record(p,label):
 b=p.read_bytes();PINS[label]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def plain(n,c,rr):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rr;return m
def texture(n,p,stem,normal,ao=False):
 m=plain(n,(.4,.4,.4),.6);bs=m.node_tree.nodes['Principled BSDF'];N=m.node_tree.nodes;L=m.node_tree.links
 def tx(kind):
  f=p/(stem+'_'+kind+'.png');record(f,f.name);no=N.new('ShaderNodeTexImage');im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB' if kind=='BaseColor' else 'Non-Color';no.image=im;return no.outputs['Color']
 a=tx('BaseColor')
 if ao:
  mult=N.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=.12;L.new(a,mult.inputs[1]);L.new(tx('AO'),mult.inputs[2]);a=mult.outputs[0]
 L.new(a,bs.inputs['Base Color']);L.new(tx('Roughness'),bs.inputs['Roughness'])
 nrm=N.new('ShaderNodeNormalMap');nrm.inputs['Strength'].default_value=normal;L.new(tx('NormalGL'),nrm.inputs['Color']);L.new(nrm.outputs['Normal'],bs.inputs['Normal'])
 return m
def gv(v):return (v[0],-v[2],v[1])
def obj(f,name,mat):
 record(f,f.name);vv=[];nn=[];tt=[];faces=[]
 for line in f.read_text().splitlines():
  words=line.split()
  if not words:continue
  if words[0]=='v':vv.append(gv(tuple(map(float,words[1:4]))))
  elif words[0]=='vt':tt.append(tuple(map(float,words[1:3])))
  elif words[0]=='vn':nn.append(gv(tuple(map(float,words[1:4]))))
  elif words[0]=='f':faces.append([tuple(int(k)-1 for k in corner.split('/')) for corner in words[1:]])
 assert faces and all(len(a)==3 for a in faces)
 me=bpy.data.meshes.new('Source '+name);me.from_pydata(vv,[],[[q[0] for q in a]for a in faces]);me.update();uv=me.uv_layers.new();expect=[]
 for poly,trip in zip(me.polygons,faces):
  poly.use_smooth=True
  for li,corner in zip(poly.loop_indices,trip):
   assert me.loops[li].vertex_index==corner[0];uv.data[li].uv=tt[corner[1]];expect.append(nn[corner[2]])
 me.normals_split_custom_set(expect);me.update()
 # Do not silently use flat/misaligned normals. Compare every assigned corner.
 actual=np.array([tuple(n.vector)for n in me.corner_normals],np.float64);ee=np.array(expect);lens=np.linalg.norm(actual,axis=1)*np.linalg.norm(ee,axis=1)
 err=np.degrees(np.arccos(np.clip(np.sum(actual*ee,axis=1)/np.maximum(1e-20,lens),-1,1)))
 MESH[name]={'tris':len(faces),'corners':len(expect),'max_normal_difference_deg':round(float(err.max()),6),'p95_deg':round(float(np.percentile(err,95)),6)}
 assert np.isfinite(err).all() and err.max()<.45,(name,MESH[name])
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(mat);return ob
def locate(o,loc,rot=0.):
 o.location=loc;o.rotation_euler.z=rot
def cp(o,loc,rot=0.):
 t=o.copy();bpy.context.collection.objects.link(t);locate(t,loc,rot);return t
def block(n,loc,sz,mat,tile=1.4):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=sz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);uv=o.data.uv_layers.active
 for f in o.data.polygons:
  for i in f.loop_indices:
   q=o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co
   t=(q.x,q.y) if abs(f.normal.z)>.5 else (q.x,q.z) if abs(f.normal.y)>.5 else (q.y,q.z)
   uv.data[i].uv=(t[0]/tile+.143,t[1]/tile+.439)
 return o
def light(n,typ,loc,tar,e,c,size):
 l=bpy.data.lights.new(n,typ);o=bpy.data.objects.new(n,l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tar)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=e;l.color=c
 if typ=='AREA':l.shape='DISK';l.size=size
 elif typ=='SUN':l.angle=size
 return o
p=host/'textures';pdr=host/'assets/map001/architecture/A-DOOR_FRAME-002/material'
cast=texture('Original concrete / Concrete040',p,'TEX_URB_Concrete_Cast_001',1,True);pl=texture('Original painted plaster',p,'TEX_URB_Plaster_Painted_001',1,True);coat=texture('Actual powder',pdr,'TEX_Frame_Powder',.125);seal=plain('Actual narrow elastomer',(.023,.025,.024),.72)
mm={'CastDeck':cast,'Caps':cast,'Apron':cast,'Plaster':pl,'Fins':coat,'Seals':seal}
near={k:obj(log/'native'/('SM_URB_Loggia_'+k+'_002.obj'),k,mat) for k,mat in mm.items()}
# Actual repeated geometry is a temporary lighting witness, NOT another gameplay asset.
for k,o in near.items():
 for x,z in [(0.,3.),(-4.,0.),(4.,0.),(-4.,3.),(4.,3.)]:cp(o,(x,0,z))
 for x in [-4.,0.,4.,8.]:
  for z in [0.,3.,6.]:cp(o,(x,-7.,z),math.pi)
 for x in [-4.,0.,4.]:
  cp(near['CastDeck'],(x,0,6.)) if k=='CastDeck' else None
 # Opposite roof; do not overlap two face layers at one depth.
 if k=='CastDeck':
  for x in [-4.,0.,4.,8.]:cp(o,(x,-7.,9.),math.pi)
# Interconnecting receiving bench only; not shipped as architecture.
block('Receiving court floor',(1.5,-3.5,-.26),(19,9,.14),cast)
for x in [-4,0,4]:
 for z in [0.,3.]:
  block('Enclosed return: floor',(x+2,3.15,z-.11),(4,3.0,.22),cast)
  block('Enclosed return: ceiling',(x+2,3.15,z+2.92),(4,3.0,.16),pl,2.)
  block('Enclosed return: rear',(x+2,4.65,z+1.45),(4,.1,2.9),pl,2.)
  block('Enclosed return: side',(x+.05,3.14,z+1.45),(.1,3.,2.9),pl,2.)
for x in [-4.,0.,4.,8.]:
 for z in [0.,3.,6.]:
  block('Opposite rear depth',(x-2,-10.2,z+1.4),(4,.1,2.8),pl,2.)
  block('Opposite room floor',(x-2,-9.25,z-.11),(4,1.95,.22),cast)
# The ceramic mug sits on an actual front parapet crown; not pinned in a live map.
mugmat=texture('Rook stoneware actual authored glaze',mug/'textures','RookMug',1);M=obj(mug/'meshes/SM_RookMug_Near.obj','Rook mug R3',mugmat)
# Evaluate vertical terrain/support at the four foot quadrants, explicitly reject an unsupported anchor.
from mathutils.bvhtree import BVHTree
deps=bpy.context.evaluated_depsgraph_get();origin_x,origin_y=1.45,.11;support=[]
for dx,dy in [(0,0),(.021,0),(-.021,0),(0,.021),(0,-.021)]:
 raycast=[]
 for k in ['Apron','Caps']:
  dg=BVHTree.FromObject(near[k],deps);hit,n,i,dist=dg.ray_cast(Vector((origin_x+dx,origin_y+dy,1.25)),Vector((0,0,-1)),.9)
  if hit is not None:raycast.append(float(hit.z))
 assert raycast;support.append(max(raycast))
# Crown sheds water; an upright mug would float on one side. Align surface
# normals, then cast a ray under every genuine bottom-ring source vertex.
slope_x=(support[1]-support[2])/.042;slope_y=(support[3]-support[4])/.042
N=Vector((-slope_x,-slope_y,1)).normalized()
M.location=(origin_x,origin_y,support[0]);M.rotation_mode='QUATERNION';M.rotation_quaternion=Vector((0,0,1)).rotation_difference(N)@Quaternion((0,0,1),math.radians(-30))
bpy.context.view_layer.update();minimum=min(v.co.z for v in M.data.vertices);pts=[M.matrix_world@v.co for v in M.data.vertices if abs(v.co.z-minimum)<.000001]
assert len(pts)>=24
trees={k:BVHTree.FromObject(near[k],deps) for k in ['Apron','Caps']};foot_misses=0;gaps=[];wrong=[]
for p in pts:
 tops=[t.ray_cast(Vector((p.x,p.y,1.25)),Vector((0,0,-1)),.9)[0] for t in trees.values()]
 tops=[z.z for z in tops if z is not None]
 if not tops:foot_misses+=1;continue
 top=max(tops);gaps.append(p.z-top);wrong.append(support[0]-top)
assert not foot_misses and max(abs(v) for v in gaps)<.00008,(foot_misses,min(gaps),max(gaps))
seat={'ring_vertices':len(pts),'misses':foot_misses,'adjusted_max_abs_m':max(abs(v) for v in gaps),'wrong_upright_span_m':max(wrong)-min(wrong),'slope_degrees':math.degrees(math.acos(N.z))}
light('Scene daylight, long cast across the opposite architecture','SUN',(-3,-2,5),(1,-5,2),7.0,(1,.88,.74),math.radians(1.8))
light('Open sky bounce at courtyard edge','AREA',(1.,-2.,4.6),(1.5,.7,1.2),205,(.80,.89,1.),3.9)
c=bpy.data.cameras.new('Fixed eye');o=bpy.data.objects.new('Source witness camera',c);bpy.context.collection.objects.link(o);sc.camera=o;c.clip_start=.01;c.sensor_width=36
cams=[('threshold',(1.83,2.34,1.55),(.41,-4.8,1.39),32),('parapet',(1.29,.81,1.17),(1.47,.11,.968),50)]
if quick:cams=cams[:2]
for label,loc,tgt,lens in cams:
 o.location=loc;o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler();c.lens=lens
 c.dof.use_dof=label=='parapet';c.dof.aperture_fstop=8.;c.dof.focus_distance=(Vector(tgt)-o.location).length
 # OpenEXR holds scene-linear radiance. Reopening validates actual dimensions.
 dest=dst/(label+'-linear.exr');sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(str(dest));w,h=im.size;data=np.empty(w*h*4,np.float32);im.pixels.foreach_get(data);linear=data.reshape(h,w,4)[::-1,:,:3].copy();assert np.isfinite(linear).all()
 np.save(dst/(label+'-linear.npy'),linear);print('RAW_STUDY',label,w,h,float(linear.max()),flush=True)
with (dst/'source-plate-pins.json').open('w') as f:json.dump({'scope':'Original registered source geometry, shader-matched donor PBR inputs and new CPU-lit setup. Repeated members / contextual supports do not count as new production assets. Not a native game scene or Godot rendering claim.','source_renderer':bpy.app.version_string+' Cycles CPU scene-linear EXR; not camera AgX screenshot','quick':quick,'common_denoised':bool(sc.cycles.use_denoising),'spp_max':sc.cycles.samples,'width_full':sc.render.resolution_x,'height_full':sc.render.resolution_y,'samples_adaptive_threshold':sc.cycles.adaptive_threshold,'actual_input_files':PINS,'actual_normals_and_triangles':MESH,'mug_support_z_blender_m':support,'actual_mug_foot_seating':seat,'cameras_blender_m_lens_mm':cams,'mesh_licenses':'Original Map001 geometry. Known shared donor materials: ambientCG Concrete040 CC0; Poly Haven painted plaster, Amal Kumar CC0; original project powder and mug original authored ceramic.'},f,indent=2)
