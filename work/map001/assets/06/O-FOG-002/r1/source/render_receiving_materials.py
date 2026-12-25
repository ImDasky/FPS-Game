"""One real matched Blender CPU plate from four exact recovered project GLBs and opt-in fog comparison based on true per-pixel geometry hits. Not an actual Godot framebuffer. No donor geometry is copied into the runtime package; supply local original assets via explicit arguments/env."""
import bpy,math,json,hashlib,os,re
import numpy as np
from pathlib import Path
from mathutils import Vector
r=Path(__file__).resolve().parents[1];ws=r.parents[2]
base=Path(os.getenv('MAP001_STREET_SOURCE',str(ws/'map001-recovery/world/native-street-001-r4/project')));wall=Path(os.getenv('MAP001_WALL_SOURCE',str(ws/'map001/recovery-arch/audit-only/V7/native-cold/map001/architecture/A-WALL-002/A-WALL-002-Near.glb')))
inputs={'wall':(wall,'a0ef4b6164abb71fbfda1ff5ad2b001dda9bae8e232fff389a51b9a0f7766b0b'),'road':(base/'D-ROAD-001-Near.glb','a4320230e323d5580c97fc4167abca3a55bd941282fc0f79c97b864aa2b2e98c'),'walk':(base/'D-SIDEWALK-001-Near.glb','412bb670a4c22031628e0ada59b80142c8d0cfca89e2319d23be06cf88eb6e66'),'curb':(base/'D-CURB-001-Near.glb','90b63bee409d679dc0d2730d2d004ef04f9820d6a22785b297a5ec9495a3c23d')}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for part in iter(lambda:f.read(1048576),b''):h.update(part)
 return h.hexdigest()
profile=(r/'production/ENV_URB_CourtGroundVeil_002.tres').read_text()
def param(k):return float(re.search(r'^'+k+r' = ([.\d]+)$',profile,re.M).group(1))
col=np.array([float(a)for a in re.search(r'fog_light_color = Color\((.*?)\)',profile).group(1).split(',')[:3]])
c=np.where(col<=.04045,col/12.92,((col+.055)/1.055)**2.4)*param('fog_light_energy')
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.027;s.cycles.max_bounces=4
world=bpy.data.worlds.new('neutral gallery sky');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.64,.71,.80,1.);bg.inputs[1].default_value=.65
s.render.resolution_x=784;s.render.resolution_y=470;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def native(v):return Vector((v[0],-v[2],v[1]))
def aim(o,at):o.rotation_euler=(at-o.location).to_track_quat('-Z','Y').to_euler()
import runpy
attach=runpy.run_path(str(r/"source/stage_street_materials.py"))["attach"]
orig={};counts={};inst=[];street_bindings={}
for key,(p,pin) in inputs.items():
 assert sha(p)==pin,('donor bytes mismatch',key)
 bpy.ops.import_scene.gltf(filepath=str(p),import_pack_images=True)
 objects=list(bpy.context.selected_objects);meshes=[o for o in objects if o.type=='MESH'];assert meshes
 if key!='wall':street_bindings[key]=attach(key,p,meshes,base)
 # Keep the original object data and transforms captured from glTF. Link copies into scene, don't modify donor source.
 orig[key]=[(o.data,o.matrix_world.copy())for o in meshes]
 counts[key]={'triangles_per_source':sum(len(o.data.polygons) for o in meshes),'mesh_parts':len(meshes),'source_sha256':pin,'source_name':p.name}
 for o in objects:bpy.data.objects.remove(o,do_unlink=True)
def add(key,xyz,rot=0.):
 holder=bpy.data.objects.new('lab-'+key,None);s.collection.objects.link(holder);holder.location=native(xyz);holder.rotation_euler[2]=math.radians(rot)
 for data,M in orig[key]:
  a=bpy.data.objects.new(key+' actual source',data);s.collection.objects.link(a);a.parent=holder;a.matrix_parent_inverse.identity();a.matrix_basis=M
 inst.append([key,*xyz,rot])
floor=-1.65
# Six adjoining slices use the exact donor street prefab offsets: each original 8x4 road with two flanking curb/walk pairs.
for j in range(6):
 z=4.-4*j
 add('road',(0,floor,z));add('walk',(8,floor,z));add('curb',(8,floor,z));add('walk',(0,floor,z-4),180);add('curb',(0,floor,z-4),180)
# V7 concrete bays end the lower court and form partial sides at two distances.
for x in [-2.,2.,6.]:add('wall',(x,floor,-12.0));add('wall',(x,floor+4.,-12.0))
for z in [0.,-4.,-8.]:add('wall',(-1.9,floor,z),90)
l=bpy.data.lights.new('daylight','SUN');l.energy=2.1;l.angle=math.radians(6);l.color=(1.,.90,.77);o=bpy.data.objects.new('daylight',l);s.collection.objects.link(o);o.location=native((6,9,4));aim(o,native((0,1,-8)))
camd=bpy.data.cameras.new('native-eye static study');camd.sensor_width=36;camd.lens=34;camd.clip_start=.03;camd.clip_end=180;cam=bpy.data.objects.new('eye',camd);s.collection.objects.link(cam);s.camera=cam;cam.location=native((5.6,floor+1.55,2.4));aim(cam,native((3.0,-.17,-11.)))
bpy.context.view_layer.update();W=s.render.resolution_x;H=s.render.resolution_y
s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32';basefile=r/'fixture/source-linear.exr';s.render.filepath=str(basefile);bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(str(basefile));buf=np.empty(W*H*4,np.float32);im.pixels.foreach_get(buf);rgba=buf.reshape(H,W,4);assert np.isfinite(rgba).all()
# Real first-visible primary surface hits in the original geometry. This is intentionally not a color-, screen-y- or sky-temperature heuristic.
dg=bpy.context.evaluated_depsgraph_get();frame=camd.view_frame(scene=s);xmin=min(v.x for v in frame);xmax=max(v.x for v in frame);ymin=min(v.y for v in frame);ymax=max(v.y for v in frame);cz=sum(v.z for v in frame)/4
R=cam.matrix_world.to_3x3();org=cam.matrix_world.translation.copy();hits=np.zeros((H,W),bool);ys=np.zeros((H,W),np.float32);ds=np.zeros((H,W),np.float32)
for iy in range(H):
 dry=ymin+(iy+.5)/H*(ymax-ymin)
 for ix in range(W):
  drx=xmin+(ix+.5)/W*(xmax-xmin);di=(R@Vector((drx,dry,cz))).normalized();hit,loc,norm,index,obj,M=s.ray_cast(dg,org,di,distance=180.)
  if hit:hits[iy,ix]=True;ys[iy,ix]=loc.z;ds[iy,ix]=(loc-org).length
 if iy%100==0:print('first-hit rows',iy,flush=True)
begin=param('fog_depth_begin');end=param('fog_depth_end');curve=param('fog_depth_curve');density=param('fog_density');hd=param('fog_height_density');datum=param('fog_height')
u=np.clip((ds-begin)/(end-begin),0,1);depth=(u*u*(3.-2.*u))**curve*density
def factors(datum,height):
 ht=1.-np.exp(np.minimum(0.,(ys-datum)*height));return np.where(hits,np.maximum(depth,ht),0)
true=factors(datum,hd);only=factors(datum,0);wrong=factors(datum+8,hd)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8';s.render.image_settings.color_mode='RGB'
def save(name,ar):
 out=bpy.data.images.new(name,width=W,height=H,alpha=True,float_buffer=True);pixels=np.ones((H,W,4),np.float32);pixels[:,:,:3]=ar;out.pixels.foreach_set(pixels.reshape(-1));out.update();p=r/'previews'/(name+'.png');out.save_render(str(p),scene=s);bpy.data.images.remove(out)
 return {'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
def comp(k):return rgba[:,:,:3]*(1.-k[:,:,None])+c[None,None,:]*k[:,:,None]
plates=[save('01-actual-original-court-off',rgba[:,:,:3]),save('02-grade-bound-low-veil',comp(true)),save('03-height-off-same-depth-keys',comp(only)),save('04-wrong-grade-plus-8m',comp(wrong))]
def stats(sel):
 a=true[sel];return {'actual_pixels':int(a.size),'minimum':float(a.min()),'mean':float(a.mean()),'maximum':float(a.max())} if len(a) else None
meas={'asset':'O-FOG-002','scope':'One actual Blender Cycles original geometry/material plate and first-hit mesh rays per pixel. Height/depth response is a CPU source-derived postcomparison on opaque receiving geometry. NOT actual native Godot shader output, gameplay, sky fog, dynamic light or perf. Native street primitive membership resolved by exact source geometry, six original .tres and all base/normal/rough/AO texture pins rebound for a Blender material equivalent; not Godot pixel parity.','inputs':counts,'native_street_material_bindings':street_bindings,'placements_diagnostic_only':inst,'camera_native_xyz_m':[5.6,floor+1.55,2.4],'pixels':[W,H],'opaque_real_original_hit_pixels':int(hits.sum()),'near_upper_y_ge_datum':stats(hits&(ys>=datum)),'below_ground_y_lt_minus1':stats(hits&(ys<-1)),'between_y_minus1_datum':stats(hits&(ys>=-1)&(ys<datum)),'changed_vs_wrong_grade_pixels':int(np.sum((abs(wrong-true)>.06)&hits)),'maximum_target_blend':float(true.max()),'companion_data_sources':['https://raw.githubusercontent.com/godotengine/godot/4.8-stable/drivers/gles3/shaders/scene.glsl','https://raw.githubusercontent.com/godotengine/godot/4.8-stable/drivers/gles3/rasterizer_scene_gles3.cpp'],'actual_frames':plates}
(r/'evidence/actual-source-frames.json').write_text(json.dumps(meas,indent=2)+'\n');print('DONE',meas['opaque_real_original_hit_pixels'],meas['maximum_target_blend'])
