"""Detached source geometry witness for M-HAZE-001, no native GPU pixels.
blender --background -t 3 --python actual_receiving.py -- STREET_NATIVE ORIGINAL_RIBBON_NATIVE PLASTER_TEX POWDER ACTUAL_A_INT_005 OUT
All opaque depth hits are measured from the actual evaluated scene. The finite analytical extinction uses the same units/parameters as the native source; it does not alter the host Environment.
Outputs linear-light source comparison + true first-surface masks, not a new game map.
"""
from pathlib import Path
import bpy,sys,os,math,numpy as np,json,hashlib,runpy,contextlib
from mathutils import Vector
street,wall,plaster,powder,inside,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True);repo=Path(__file__).resolve().parents[1];pins=json.loads((repo/'evidence/receiving-input-pins.json').read_text())['original_bodies_verified_from_restored_local_sources'];prod=repo/'production';sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();src={}
def source(f):
 assert sh(f)==pins[f.name],f
 src[f.name]=pins[f.name];return f
source(wall/'PF_URB_WorkshopRibbonFrontage_006.tscn');source(wall/'MAT_URB_SeatedCommercialGlass_006.tres');source(powder/'MAT_Frame_Buffer.tres');source(inside/'PF_URB_ServiceInspectionPartition_005.tscn')
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=64;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.027;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=5;s.cycles.seed=1901;s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=656;s.render.resolution_y=394;s.render.resolution_percentage=100;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='32';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
W,H=s.render.resolution_x,s.render.resolution_y
cv=lambda p:Vector((p[0],-p[2],p[1]));native=lambda p:np.asarray([p[0],p[2],-p[1]],'f8')
world=bpy.data.worlds.new('Neutral open sky for original building/road receiver');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.65,.755,.86,1.);world.node_tree.nodes['Background'].inputs[1].default_value=.62;s.world=world
def lamp(energy):
 q=bpy.data.lights.new('Late morning court daylight','SUN');q.energy=energy;q.color=(1.,.957,.885);q.angle=math.radians(8);o=bpy.data.objects.new('Daylight',q);s.collection.objects.link(o);o.location=cv((10,15,1));o.rotation_euler=(cv((1,0,-18))-o.location).to_track_quat('-Z','Y').to_euler()
lamp(2.25)
def mat(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;nodes=m.node_tree.nodes;return m,nodes,m.node_tree.links,nodes['Principled BSDF']
def realmat(name,dir,stem,ns):
 m,n,l,b=mat(name)
 def tex(s,cs):
  p=source(dir/(stem+s+'.png'));z=n.new('ShaderNodeTexImage');z.image=bpy.data.images.load(str(p),check_existing=True);z.image.colorspace_settings.name=cs;return z.outputs['Color']
 l.new(tex('_BaseColor','sRGB'),b.inputs['Base Color']);l.new(tex('_Roughness','Non-Color'),b.inputs['Roughness']);nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=ns;l.new(tex('_NormalGL','Non-Color'),nm.inputs['Color']);l.new(nm.outputs['Normal'],b.inputs['Normal']);return m
pl=realmat('Original painted plaster',plaster,'TEX_URB_Plaster_Painted_001',1.);con=realmat('Original Concrete040 cast weathering sill',street/'textures','TEX_URB_Concrete_Cast_001',.65);po=realmat('Original powder coated aluminum',powder,'TEX_Frame_Powder',.15)
def clr(rgb):
 a=np.array(rgb);return tuple(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4))+(1,)
rub,n,l,b=mat('Original buffer rubber');b.inputs['Base Color'].default_value=clr((.023,.025,.024));b.inputs['Roughness'].default_value=.72
gl,n,l,b=mat('Actual ribbon glazing thin clear film counterpart');b.inputs['Base Color'].default_value=clr((.70,.84,.805));b.inputs['Roughness'].default_value=.095;b.inputs['Specular IOR Level'].default_value=.52
te=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.16;l.new(te.outputs[0],mx.inputs[1]);l.new(b.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n['Material Output'].inputs['Surface'])
attach=runpy.run_path(str(repo/'source/street_material_binding.py'))['attach'];orig={};roles={};parts={};placements=[]
for k,name in [('road','D-ROAD'),('curb','D-CURB'),('walk','D-SIDEWALK')]:
 p=source(street/(name+'-001-Near.glb'));bpy.ops.import_scene.gltf(filepath=str(p),import_pack_images=True);objects=list(bpy.context.selected_objects);meshes=[o for o in objects if o.type=='MESH'];assert len(meshes)==1
 roles[k]=attach(k,p,meshes,street);orig[k]=[(o.data,o.matrix_world.copy())for o in meshes];parts[k]=sum(len(o.data.polygons)for o in meshes)
 for o in objects:bpy.data.objects.remove(o,do_unlink=True)
def wallmesh(f):
 vv=[];uv=[];ff=[];uf=[]
 for line in source(f).read_text().splitlines():
  tok=line.split()
  if tok[:1]==['v']:
   pp=np.asarray(list(map(float,tok[1:4])));shift=np.array((1.2445,1.008,.262))if any(k in f.name for k in ('FoldedServiceLeaf','PressedPickupCup','HungThreeKnuckleLeaves','TwoRearHatStiffeners'))else np.zeros(3);vv.append(cv(pp+shift))
  if tok[:1]==['vt']:uv.append(tuple(map(float,tok[1:3])))
  if tok[:1]==['f']:
   z=[v.split('/')for v in tok[1:]];ff.append([int(v[0])-1 for v in z]);uf.append([uv[int(v[1])-1]for v in z])
 m=bpy.data.meshes.new(f.stem);m.from_pydata(vv,[],ff);m.update();UV=m.uv_layers.new(name='Actual source UV')
 for poly,region in zip(m.polygons,uf):
  for i,u in zip(poly.loop_indices,region):UV.data[i].uv=u
  poly.use_smooth=False
 n=f.name;material=pl if ('ThroughRibbon' in n or 'BlindServicePartition' in n) else (con if 'WeatherSills'in n else (po if 'HollowRibbon'in n else (gl if 'RibbonGlass'in n else rub)))
 if f.parent==inside and 'BlindServicePartition' not in n:material=po
 m.materials.append(material)
 return m
orig['wall']=[(wallmesh(f),None)for f in sorted(wall.glob('*.obj'))if '_LOD1_'not in f.name];parts['wall']=sum(len(m.polygons)for m,M in orig['wall']);orig['partition']=[(wallmesh(inside/f),None)for f in pins if f.endswith('.obj') and (inside/f).is_file()];assert len(orig['partition'])==8;parts['partition']=sum(len(m.polygons)for m,M in orig['partition'])
glass=[]
def add(k,x,y,z,yaw=0):
 o=bpy.data.objects.new(k+' genuine receiving anchor',None);s.collection.objects.link(o);o.location=cv((x,y,z));o.rotation_euler[2]=math.radians(yaw)
 for md,tf in orig[k]:
  v=bpy.data.objects.new(md.name+' receiver',md);s.collection.objects.link(v);v.parent=o;v.matrix_parent_inverse.identity()
  if tf is not None:v.matrix_basis=tf
  if 'RibbonGlass' in md.name:glass.append(v);v.visible_shadow=False
 placements.append([k,x,y,z,yaw])
# 32 m receiving test. These repeated original bays are a controlled assay, not production map placement.
for i in range(8):
 z=8.-4*i
 add('road',0,0,z);add('walk',8,0,z);add('curb',8,0,z);add('walk',0,0,z-4,180);add('curb',0,0,z-4,180)
# Distinct measured depths with true shadowing at the court endpoint, left face and foreground right partial frontage.
for x in [-2.,2.,6.]:
 add('wall',x,0,-27.);add('wall',x,4,-27.)
for j in [4.,0.,-4.,-8.,-12.,-16.,-20.,-24.,-28.]:
 add('wall',-1.96,0,j,-90.);add('wall',-1.96,4,j,-90.)
for j in [8.,4.,0.,-4.,-8.,-12.,-16.,-20.,-24.]:
 add('wall',10.0,0,j,90.);add('wall',10.0,4,j,90.)
for x in [-2.,2.,6.]:
 add('partition',x,0,-30.5);add('partition',x,4.,-30.5)
# A genuine near service partition deliberately intercepts selected rays at the right, before the actual volume.
add('partition',4.45,0,1.1)
camd=bpy.data.cameras.new('1.55m actual eye');camd.sensor_fit='HORIZONTAL';camd.sensor_width=36.;camd.clip_start=.03;camd.clip_end=150.;cam=bpy.data.objects.new('Fixed source witness eye',camd);s.collection.objects.link(cam);s.camera=cam
center=np.array([4.,3.25,-15.]);radii=np.array([8.,3.1,10.]);tint=np.asarray(clr((.64,.675,.70))[:3]);sigma=.0105;cap=.19
def integral(o,d,limit,center,radii):
 # Numpy vectorised counterpart to actual native optics. Components are computed in world metres.
 oo=(o-center)/radii;v=d/radii;A=np.sum(v*v,axis=-1);mid=-np.sum(oo*v,axis=-1)/A;closest=oo+v*mid[...,None];R2=np.maximum(0.,1.-np.sum(closest*closest,axis=-1));wid=np.sqrt(R2/A);a=np.maximum(0.,mid-wid);b=np.minimum(limit,mid+wid);safe=np.maximum(wid,1e-12);u0=np.clip((a-mid)/safe,-1,1);u1=np.clip((b-mid)/safe,-1,1);prim=lambda u:u*(1.+u*u*(-2./3.+.2*u*u));integral=np.where(b>a,np.maximum(0.,R2*R2*wid*(prim(u1)-prim(u0))),0.)
 dist=np.linalg.norm(o-center);tt=np.clip((dist-44.)/16.,0.,1.);fade=1.-tt*tt*(3.-2.*tt);return np.minimum(1.-np.exp(-sigma*integral),cap)*fade
def save(label,ar):
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';p=out/(label+'.png');bi=bpy.data.images.new(label,width=W,height=H,alpha=True,float_buffer=True);rgba=np.ones((H,W,4),'f4');rgba[:,:,:3]=ar;bi.pixels.foreach_set(rgba.ravel());bi.save_render(str(p),scene=s);bpy.data.images.remove(bi);return {'name':label,'sha256':sh(p),'bytes':p.stat().st_size}
def study(label,eye,look,lens):
 cam.location=cv(eye);cam.rotation_euler=(cv(look)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens;bpy.context.view_layer.update()
 # Actual source plate. Transparent receivers are included in Blender reference rendering, not in the opaque-depth scan.
 s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='32';p=out/(label+'-actual-linear.exr');s.render.filepath=str(p);bpy.ops.render.render(write_still=True);bi=bpy.data.images.load(str(p));buf=np.empty(W*H*4,'f4');bi.pixels.foreach_get(buf);rgba=buf.reshape(H,W,4);bpy.data.images.remove(bi);assert np.isfinite(rgba).all()
 for g in glass:g.hide_set(True)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();matrix=cam.matrix_world;R=matrix.to_3x3();org=matrix.translation;frame=camd.view_frame(scene=s);x0=min(v.x for v in frame);x1=max(v.x for v in frame);y0=min(v.y for v in frame);y1=max(v.y for v in frame);z=sum(v.z for v in frame)/4
 directions=np.empty((H,W,3),'f4');limits=np.full((H,W),150.,'f4');opaque=np.zeros((H,W),bool);types={}
 for iy in range(H):
  ys=y0+(iy+.5)/H*(y1-y0)
  for ix in range(W):
   xs=x0+(ix+.5)/W*(x1-x0);di=(R@Vector((xs,ys,z))).normalized();directions[iy,ix]=native(di);hit,loc,no,id,obj,_=s.ray_cast(dg,org,di,distance=150.)
   if hit:
    opaque[iy,ix]=True;limits[iy,ix]=(loc-org).length;types[obj.data.name]=types.get(obj.data.name,0)+1
  if iy%100==0:print(label,'actual ray rows',iy,flush=True)
 for g in glass:g.hide_set(False)
 o=native(org);a=integral(o,directions,limits,center,radii);a0=integral(o,directions,np.full_like(limits,150.),center,radii);leak=np.maximum(a0-a,0.)
 comp=lambda k:rgba[:,:,:3]*(1.-k[...,None])+tint*k[...,None]
 # Control: identical bounded shader volume without the actual nearer opaque depth, intentionally wrong.
 records=[save(label+'-off',rgba[:,:,:3]),save(label+'-actual-local-air',comp(a)),save(label+'-wrong-ignoring-opaque-depth',comp(a0))]
 np.savez_compressed(out/(label+'-private-hits.npz'),alpha=a.astype('f4'),without_occlusion=a0.astype('f4'),depth=limits,source_linear=rgba[:,:,:3],ray=directions)
 far=(opaque&(limits>=16.));fore=(opaque&(limits<8.));zero=(a==0);near_safe=fore&(limits<np.linalg.norm(o-center)-np.linalg.norm(radii));meas={'eye':eye,'look':look,'lens':lens,'actual_opaque_hit_objects':types,'opaque_hits':int(opaque.sum()),'foreground_lt8m':int(fore.sum()),'foreground_max_alpha':float(a[fore].max())if np.any(fore)else None,'definitely_in_front_of_bounds_hits_untouched':int((near_safe &zero).sum()),'far_opaque_ge16m':int(far.sum()),'far_max_alpha':float(a[far].max())if far.any()else None,'far_mean_alpha':float(a[far].mean())if far.any()else None,'zero_transport_pixels':int(zero.sum()),'opaque_depth_rejected_bias_gt_0.015_pixels':int((leak>.015).sum()),'correct_nonzero_pixels':int((a>.00002).sum()),'correct_max_alpha':float(a.max()),'images':records};print(label,'scope',json.dumps(meas)[:450],flush=True);return meas
captures=[('approach',(4.7,1.55,7.3),(2.7,2.5,-18.),27.),('opposite',(6.8,1.55,-1.6),(3.2,3.1,-27.),33.)];photos={}
for label,eye,look,lens in captures:
 if os.environ.get('HAZE_CAPTURES') and label not in os.environ['HAZE_CAPTURES'].split(','):continue
 photos[label]=study(label,eye,look,lens);(out/'actual-source-proof.json').write_text(json.dumps({'asset':'M-HAZE-001 / Bracken Court Air R1','scope':'Actual original detached receiving geometry/materials captured by Blender Cycles CPU + mathematically registered opaque depth analytical source comparison. Glass excluded from opaque hits; native transparent ordering not verified. Not native Godot pixels, sky scattering, live map placement, dynamic volumetric shadow, or hardware performance.','native_production_shader_sha256':sh(prod/'bounded_court_haze.gdshader'),'donor_source_pins':src,'original_street_role_and_texture_pins':roles,'module_triangle_faces':parts,'diagnostic_placements':placements,'dimensions':[16.,6.2,20.],'center_xyz_m':center.tolist(),'display':'AgX - Medium High Contrast. Source tint is linearised from actual scene parameter; no random grain added.','captures':photos},indent=2)+'\n')
