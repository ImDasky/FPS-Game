"""True Blender Cycles CPU on the same original Godot receiver parts/register and analytic overcast light; no native GPU frame, no extra props.
Mandatory normal-setting order correction: mark all authored smooth faces *before* encoding their exact supplied loop normals. Independently checks every actual CPU loop normal against the original input. Earlier R1/R2 images with reverse order are invalid diagnostic controls.
Usage: Blender ... -- ORIGINAL_ARCH_NATIVE ARCH_STOCK ORIGINAL_STREET_HOST OUT [view[:mode] ...].
"""
from pathlib import Path
import sys,json,math,hashlib,struct
from collections import defaultdict
import bpy,numpy as np
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
r=Path(__import__('os').environ['COURT_ORIGINAL_SOURCE']).resolve();w,a,h,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+5]);requested=sys.argv[sys.argv.index('--')+5:];out.mkdir(exist_ok=True,parents=True)
reg=json.loads((r/'source/courtyard-assembly.json').read_text());model=json.loads((r/'source/overcast-model.json').read_text());pinned={};normal_checks={}
def pin(f):
 b=f.read_bytes();pinned[f.name]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def vec(p):return (p[0],-p[2],p[1])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(name,base=(.44,.44,.44),rough=.75):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*base,1.);b.inputs['Roughness'].default_value=rough;return m,b
def pbr(name,dir0,stem,channels,scale,col=(1,1,1)):
 m,b=mat(name);nt=m.node_tree;no=[]
 for i,k in enumerate(channels):
  f=dir0/(stem+k+'.png');pin(f);s=nt.nodes.new('ShaderNodeTexImage');s.image=bpy.data.images.load(str(f),check_existing=True);s.image.colorspace_settings.name='sRGB' if i==0 else 'Non-Color';no.append(s.outputs['Color'])
 if col!=(1,1,1):
  n=nt.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1.;n.inputs[2].default_value=(*col,1.);nt.links.new(no[0],n.inputs[1]);color=n.outputs[0]
 else:color=no[0]
 nt.links.new(color,b.inputs['Base Color']);nt.links.new(no[2],b.inputs['Roughness']);normal=nt.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=scale;nt.links.new(no[1],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],b.inputs['Normal'])
 return m
con=pbr('Actual original pavement concrete 040',h/'textures','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness','AO'],.65)
joint=pbr('Actual existing joint concrete',h/'textures','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness','AO'],.65,(.76,.70,.64))
stone=pbr('Original registered curb limestone',h/'textures','TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness','AO'],.65)
asph=pbr('Original R4 street with exact world-UV projection',h/'textures','Asphalt033_2K-PNG_',['Color','NormalGL','Roughness','AmbientOcclusion'],.75)
pl=pbr('Original licensed wall plaster',a/'textures','TEX_URB_Plaster_Painted_001_',['BaseColor','NormalGL','Roughness','AO'],1)
cob=pbr('Original physical cast window sill',a/'textures','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness','AO'],1)
powder=pbr('Original frame hardware',a/'assets/map001/architecture/A-DOOR_FRAME-002/material','TEX_Frame_Powder_',['BaseColor','NormalGL','Roughness'],.125)
rub=mat('Existing dark frame buffer',(.023,.025,.024),.72)[0]
glass,b=mat('Existing iron tint glazing',(.70,.84,.805),.095);b.inputs['Alpha'].default_value=.16;b.inputs['Specular IOR Level'].default_value=.52
clay=mat('Neutral true clay control',(.40,.40,.40),.82)[0]
def rawobj(f):
 pin(f);V=[];UV=[];F=[];U=[];N=[];NI=[]
 for ln in f.read_text().splitlines():
  x=ln.split()
  if x[:1]==['v']:V.append(list(map(float,x[1:4])))
  if x[:1]==['vt']:UV.append(list(map(float,x[1:3])))
  if x[:1]==['vn']:N.append(list(map(float,x[1:4])))
  if x[:1]==['f']:
   p=[q.split('/') for q in x[1:]];F.append([int(j[0])-1 for j in p]);U.append([int(j[1])-1 for j in p]);NI.append([int(j[2])-1 if len(j)>2 and j[2] else -1 for j in p])
 return V,UV,F,U,N,NI
def objmesh(f,m):
 v,uv,F,u,n,ni=rawobj(f)
 # CPU-only per-face vertex copies preserve identical face positions/UV interpolations and isolate split-normal encoding.
 V=[];U=[];NN=[];faces=[];has_normals=len(n)>0 and all(t>=0 for row in ni for t in row)
 for qi,fi in enumerate(F):
  ids=[]
  for jj,k in enumerate(fi):
   ids.append(len(V));V.append(vec(v[k]));U.append(uv[u[qi][jj]])
   if has_normals:NN.append(vec(n[ni[qi][jj]]))
  faces.append(ids)
 me=bpy.data.meshes.new(f.stem);me.from_pydata(V,[],faces);me.update()
 layer=me.uv_layers.new(name='actual original UV0')
 for li,row in enumerate(me.loops):layer.data[li].uv=U[row.vertex_index]
 if NN:
  ids=np.array([k.vertex_index for k in me.loops]);src=np.array(NN)[ids]
  for po in me.polygons:po.use_smooth=True
  me.normals_split_custom_set(src.tolist())
  ar=np.array([po.area for po in me.polygons]);A=np.array([ar[pi.index] for pi in me.polygons for li in pi.loop_indices])
  limits=np.where(A<=1e-5,.0349,.01745)
  act=np.array([list(v.vector)for v in me.corner_normals]);delta=np.linalg.norm(act-src,axis=1)
  repairs=[]
  for po in me.polygons:
   iii=np.array(list(po.loop_indices))
   if np.any(delta[iii]>limits[iii]):
    q=np.linalg.norm(src[iii]-np.array(po.normal),axis=1);assert po.area<=1e-5 and q.max()<.004,(f.name,po.index,po.area,float(q.max()),float(delta[iii].max()))
    po.use_smooth=False;repairs.append(po.index)
  if repairs:
   me.normals_split_custom_set(src.tolist());act=np.array([list(v.vector)for v in me.corner_normals]);delta=np.linalg.norm(act-src,axis=1)
  assert not np.any(delta>limits),(str(f),float(delta.max()),int((delta>limits).sum()))
  regular=delta[A>1e-5];tiny=delta[A<=1e-5]
  normal_checks[f.name]={'corners':len(delta),'max_normal_error':float(delta.max()),'max_regular_vector_error':float(regular.max()) if len(regular) else None,'max_tiny_vector_error':float(tiny.max()) if len(tiny) else None,'tiny_equivalent_flat_faces':repairs,'above_1deg_in_tiny':int((tiny>.01745).sum()),'outside_physical_area_normal_gate':int((delta>limits).sum())}
 else:
  for po in me.polygons:po.use_smooth=False
 me.materials.append(m);return me
def glb(name):
 p=h/(name+'-Near.glb');pin(p);b=p.read_bytes();ln=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+ln]);off=28+ln
 def acc(i):
  a=j['accessors'][i];q=j['bufferViews'][a['bufferView']];dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']];k={'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']];return np.frombuffer(b,dtype,count=a['count']*k,offset=off+q['byteOffset']+a.get('byteOffset',0)).reshape(-1,k)
 parts=[]
 for i,g in enumerate(j['meshes'][0]['primitives']):
  at=g['attributes'];V=acc(at['POSITION']);N=acc(at['NORMAL']);uv=acc(at['TEXCOORD_0']).copy();uv[:,1]=1-uv[:,1];I=acc(g['indices']).reshape(-1,3)
  T=np.c_[V[:,0],-V[:,2],V[:,1]];S=np.c_[N[:,0],-N[:,2],N[:,1]]
  # Preserve exact source positions, per-corner UV and authored normals, but de-index CPU-only so short hard-edge loops cannot share a smoothing tangent basis. Native GLB unchanged.
  T=T[I].reshape(-1,3);S=S[I].reshape(-1,3);uv=uv[I].reshape(-1,2);I=np.arange(len(T)).reshape(-1,3)
  me=bpy.data.meshes.new(name+'_'+str(i));me.from_pydata(T.tolist(),[],I.tolist());me.update();ids=np.array([loop.vertex_index for loop in me.loops]);me.uv_layers.new(name='Original installed native UV').data.foreach_set('uv',uv[ids].astype('f').ravel());
  for p in me.polygons:p.use_smooth=True
  me.normals_split_custom_set(S[ids].tolist())
  tri=T[I];Ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
  # Blender's compact split-normal encoding loses precision only in exceptionally tiny isolated triangles. Require <~0.23deg normally, <1deg when area <=10 mm².
  # If tiny physically planar down-facing triangles have exact authored geometric normals, use their true flat geometric normal rather than a singular custom tangent encoding.
  def delta0():
   act=np.array([list(v.vector)for v in me.corner_normals]);return act,np.linalg.norm(act-S[ids],axis=1)
  act,delta=delta0();limits=np.repeat(np.where(Ar<=1e-5,.01745,.004),3)
  bad=np.flatnonzero(delta>limits);repairs=[]
  for j0 in np.unique(bad//3):
   a0=Ar[j0];face=me.polygons[int(j0)];true= np.array(face.normal);target=S[I[j0]];err=np.linalg.norm(target-true,axis=1)
   assert a0<=1e-5 and err.max()<.004,(name,i,int(j0),a0,true.tolist(),target.tolist(),float(err.max()))
   face.use_smooth=False;repairs.append({'face':int(j0),'area_m2':float(a0),'original_corner_to_true_face_max_delta':float(err.max())})
  if repairs:
   me.normals_split_custom_set(S[ids].tolist());act,delta=delta0()
  bad=np.flatnonzero(delta>limits);assert not len(bad),(name,i,len(bad),float(delta.max()))
  regular=delta[np.repeat(Ar>1e-5,3)];tiny=delta[np.repeat(Ar<=1e-5,3)]
  normal_checks[name+'/'+str(i)]={'all_actual_normal_corners':len(delta),'max_regular_vector_error':float(regular.max()) if len(regular) else None,'max_tiny_vector_error':float(tiny.max()) if len(tiny) else None,'regular_area_above_m2':1e-5,'actual_planar_equivalent_flat_fallbacks':repairs,'all_original_positions_and_triangle_indices_preserved_cpu_deindexed':True,'outside_gate':len(bad)}
  print('NORMAL_DIAGNOSTIC',name,i,normal_checks[name+'/'+str(i)],flush=True)
  parts.append(me)
 return parts
road=glb('D-ROAD-001');cb=glb('D-CURB-001');wk=glb('D-SIDEWALK-001')
for me in road:me.materials.append(asph)
for me,mt in zip(cb,[stone,joint]):me.materials.append(mt)
for me,mt in zip(wk,[con,joint]):me.materials.append(mt)
arch=[]
for f in sorted(w.glob('*.obj')):
 if 'LOD1' in f.name:continue
 n=f.stem;mt=pl if 'ThroughRibbon'in n else cob if 'WeatherSills'in n else powder if 'HollowRibbon'in n else glass if 'RibbonGlass'in n else rub
 arch.append((objmesh(f,mt),mt))
# Original road shader uses world triplanar 0.4; CPU assigns corresponding local top projection for each transformed instance.
objroles={}
for i,row in enumerate(reg['rows']):
 typ=row['key'];key=row['yaw'];loc=Vector(vec((row['x'],row['y'],row['z'])));a0=math.radians(key);mats={'road':[(m,asph)for m in road],'curb':list(zip(cb,[stone,joint])),'walk':list(zip(wk,[con,joint])),'frontage':arch}[typ]
 for b0,(me,mt) in enumerate(mats):
  obj=bpy.data.objects.new(f'{typ}_{i:02d}/{me.name}',me.copy() if typ=='road' else me);sc.collection.objects.link(obj);obj.location=loc;obj.rotation_euler.z=a0
  if mt==glass:obj.visible_shadow=False
  objroles[obj.name]=typ
  if typ=='road':
   q=obj.data;UV=q.uv_layers.active;coords=np.array([tuple(x.co+loc)for x in q.vertices]);ui=np.array([p.vertex_index for p in q.loops]);uv=np.c_[coords[:,0]*.4,coords[:,1]*.4];UV.data.foreach_set('uv',uv[ui].astype('f').ravel())
# Exact angular sky equation in world nodes. Directional alternative switches one emitter only, same receiving camera/scene.
sc.world=bpy.data.worlds.new('Original overcast linear radiance profile');sc.world.use_nodes=True;nt=sc.world.node_tree;bg=nt.nodes.get('Background');nodes=nt.nodes;links=nt.links
def scalar(op,A,B):
 n=nodes.new('ShaderNodeMath');n.operation=op
 for i,v in enumerate([A,B]):
  if isinstance(v,(int,float)):n.inputs[i].default_value=v
  else:links.new(v,n.inputs[i])
 return n.outputs[0]
def smooth(a,b,source):
 t=scalar('MINIMUM',1.,scalar('MAXIMUM',0.,scalar('DIVIDE',scalar('SUBTRACT',source,a),b-a)));return scalar('MULTIPLY',scalar('MULTIPLY',t,t),scalar('SUBTRACT',3.,scalar('MULTIPLY',2.,t)))
def color(a,b,f):
 n=nodes.new('ShaderNodeMixRGB');n.blend_type='MIX'
 for i,v in enumerate([f,a,b]):
  if isinstance(v,(tuple,list)):n.inputs[i].default_value=(*v,1) if len(v)==3 else v
  else:links.new(v,n.inputs[i])
 return n.outputs[0]
def scale_rgb(col,mul):
 n=nodes.new('ShaderNodeVectorMath');n.operation='SCALE';links.new(col,n.inputs[0]);links.new(mul,n.inputs['Scale']);return n.outputs[0]
z=nodes.new('ShaderNodeSeparateXYZ');links.new(nodes.new('ShaderNodeTexCoord').outputs['Generated'] if False else nodes.new('ShaderNodeTexCoord').outputs['Normal'],z.inputs[0])
# In world material the Normal output points *toward* the ray's origin; invert for actual camera-to-sky direction. Probe separate world-frame analytics.
e=scalar('MULTIPLY',z.outputs['Z'],-1.0);up=scalar('MAXIMUM',0.,e)
zrgb=model['upper']['zenith_radiance_rgb'];hrgb=model['upper']['horizon_radiance_rgb'];g=model['lower']['physical_mean_ground_exitant_radiance_rgb'];hz=list(np.array(hrgb)/3.);lower=color(g,hz,smooth(-.08,0.,e));upper=scale_rgb(color(hrgb,zrgb,up),scalar('DIVIDE',scalar('ADD',1.,scalar('MULTIPLY',2.,up)),3.))
main=color(lower,upper,scalar('GREATER_THAN',e,-1e-7))
# Equal horizontal irradiance, same lower ground, physically naive angularly uniform cloud alternative.
Y=np.array(model['upper']['zenith_radiance_rgb']);H=np.array(model['upper']['horizon_radiance_rgb']);uniform=list(2*(H/6+(2*H+(Y-H))/9+(Y-H)/6));# corrected analytic integral below
x=(np.arange(20000)+.5)/20000.;cbx=(H[None,:]+(Y-H)[None,:]*x[:,None])*(1+2*x[:,None])/3;Eh=2*np.pi*(cbx*x[:,None]).mean(axis=0);uniform=(Eh/np.pi).tolist()
uniform_field=color(lower,uniform,scalar('GREATER_THAN',e,-1e-7))
links.new(main,bg.inputs['Color']);bg.inputs['Strength'].default_value=1.
sun=bpy.data.lights.new('Directional weather control only','SUN');sun.energy=0.;sun.color=(1.,.93,.82);sun.angle=.045;light=bpy.data.objects.new('Directional negative weather control',sun);sc.collection.objects.link(light);light.rotation_euler=Vector((.45,-.26,-.30)).to_track_quat('-Z','Y').to_euler();light.hide_render=True
camdata=bpy.data.cameras.new('Same fixed player camera');cam=bpy.data.objects.new('Same camera',camdata);sc.collection.objects.link(cam);sc.camera=cam;camdata.sensor_fit='HORIZONTAL';camdata.sensor_width=36.;camdata.clip_start=.015;camdata.clip_end=45.
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48;sc.cycles.seed=219;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=656;sc.render.resolution_y=410;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='32';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.
views={j['key']:j for j in reg['cameras']};s0=[]
# Surface sampling is tied to exact actual ray-hit points for each locked camera.
targets={'court':{'visible_surface_near':(320,256),'street_ground':(330,348),'left_side':(70,170),'right_wall':(522,220),'visible_rear':(388,196)},
 'cross':{'wall_apron':(340,340),'street_edge':(116,351),'glass_band':(370,141),'frame_horizontal':(380,244),'sill_cast':(389,264)},
 'sill':{'near_cast':(338,255),'paint_below':(300,360),'sill_top':(380,188),'frame_enamel':(277,112)}}
for v in (requested or ['court:overcast','court:isotropic','cross:overcast','sill:overcast']):
 name,mode=v.split(':');t=views[name];cam.location=vec(t['eye']);cam.rotation_euler=(Vector(vec(t['target']))-cam.location).to_track_quat('-Z','Y').to_euler();camdata.lens=t['lens_mm'];sc.view_layers[0].material_override=clay if mode=='clay' else None
 links.new(uniform_field if mode=='isotropic' else main,bg.inputs['Color']);bg.inputs['Strength'].default_value=1.;light.hide_render=True;sun.energy=0.
 if mode=='sun':
  links.new(uniform_field,bg.inputs['Color']);bg.inputs['Strength'].default_value=.20;light.hide_render=False;sun.energy=.8/max(.30/np.linalg.norm([.45,-.26,-.30]),.1)
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 W,H0=sc.render.resolution_x,sc.render.resolution_y;hits={}
 for kk,(x,y) in targets[name].items():
  fx=(x/W-.5)*36./camdata.lens;fy=((.5-y/H0)*36.*H0/W)/camdata.lens
  dr=cam.rotation_euler.to_matrix()@Vector((fx,fy,-1.));res,where,no,idx,obj,MX=sc.ray_cast(deps,cam.location,dr.normalized(),distance=45)
  if res:hits[kk]={'pixel_xy':[x,y],'original_object':obj.name,'surface_normal_B':list(no),'world_point_B':list(where)}
 sc.view_settings.exposure=0.;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32'
 sc.render.filepath=str(out/(name+'-'+mode+'.exr'));bpy.ops.render.render(write_still=True)
 exr=Path(sc.render.filepath);im=bpy.data.images.load(str(exr),check_existing=False)
 # Existing linear rays, no re-rendering, painting, denoising or material replacement between exposures.
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8'
 exposures=[]
 for gain in [1.,2.,3.,4.]:
  sc.view_settings.exposure=math.log2(gain);fn=out/(name+'-'+mode+'-gain'+str(int(gain))+'.png');im.save_render(str(fn),scene=sc);exposures.append({'relative_photographic_exposure':gain,'ev':math.log2(gain),'file':fn.name,'sha256':hashlib.sha256(fn.read_bytes()).hexdigest()})
 bpy.data.images.remove(im)
 proof={'view':name,'mode':mode,'radiance_sum_horizontal':Eh.tolist(),'equal_horizontal_reference_rgb':uniform,'cpu_renderer':'Cycles CPU, AgX Medium High Contrast; identical actual linear ray buffer converted at four EVs, no denoiser; not Godot framebuffer','camera':t,'original_geometry_fingerprints':pinned,'receiver_normal_transfer_verified':normal_checks,'receiving_mesh_instances':len(objroles),'raster':[W,H0],'samples':sc.cycles.samples,'ray_probes':hits,'raw_linear_data':exr.name,'raw_linear_sha256':hashlib.sha256(exr.read_bytes()).hexdigest(),'same_original_pathtraced_samples_at_four_exposures':exposures,'output':exr.name}
 (out/(name+'-'+mode+'-receipt.json')).write_text(json.dumps(proof,indent=2)+'\n')
