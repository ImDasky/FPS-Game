"""Actual cold Godot receiver array replay in Cycles CPU, with original texture/material paths.
Not a Godot screenshot; authored matched light rig approximates original fixture lighting.
blender -b -t 3 -P thisfile -- HOST GEOMETRY_EXPORT OUTPUT"""
import sys,json,math,hashlib
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1]
host,geo,out,oldray=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
out.mkdir(exist_ok=True,parents=True)
D=json.loads((geo/'native-geometry-manifest.json').read_text())
expected=json.loads((r/'source/original-host-custody.json').read_text())['files']
pins={}
def check(path):
 f=host/path.replace('res://','')
 a=expected[str(f.relative_to(host))];b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==a['sha256'] and len(b)==a['bytes'],f
 pins[str(f.relative_to(host))]=a
 return f
def G(v):return Vector((v[0],-v[2],v[1]))
def srgb(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.seed=199;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.014;sc.cycles.adaptive_min_samples=12;sc.cycles.use_denoising=False;sc.cycles.max_bounces=5
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.render.resolution_x=790;sc.render.resolution_y=474;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32';sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
model_bytes=(r/'source/overcast-model.json').read_bytes();assert hashlib.sha1(b'blob '+str(len(model_bytes)).encode()+b'\0'+model_bytes).hexdigest()=='9b44aba30cebbe266310417b5d8a0cb0c78e3603';model=json.loads(model_bytes)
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
links.new(main,bg.inputs['Color']);bg.inputs['Strength'].default_value=1.;sc.view_settings.exposure=math.log2(3.)
mats={}
def material(k,variant='main'):
 key=(k,variant)
 if key in mats:return mats[key]
 d=D['materials'][k];m=bpy.data.materials.new(d['resource'].split('/')[-1]+'_'+variant);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;P=N.get('Principled BSDF');UV=N.new('ShaderNodeTexCoord').outputs['UV']
 def op(kind,a,b):
  n=N.new('ShaderNodeVectorMath');n.operation=kind
  for i,v in enumerate([a,b]):
   if hasattr(v,'bl_idname'):L.new(v,n.inputs[i])
   else:n.inputs[i].default_value=v
  return n.outputs['Vector']
 def sample(path,non=False,uv=None,channel=None):
  n=N.new('ShaderNodeTexImage');f=check(path);n.image=bpy.data.images.load(str(f),check_existing=True);n.image.colorspace_settings.name='Non-Color'if non else'sRGB';L.new(UV if uv is None else uv,n.inputs['Vector'])
  if channel is not None:
   sep=N.new('ShaderNodeSeparateColor');L.new(n.outputs['Color'],sep.inputs[0]);return sep.outputs[channel]
  return n.outputs['Color']
 def base(path,uv=None):
  L.new(sample(path,uv=uv),P.inputs['Base Color'])
 def normal(path,strength,uv=None):
  n=N.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=strength;L.new(sample(path,True,uv),n.inputs['Color']);L.new(n.outputs[0],P.inputs['Normal'])
 def rough(path,channel=0,uv=None):
  L.new(sample(path,True,uv,channel),P.inputs['Roughness'])
 if d['kind']=='standard':
  c=d['albedo'];P.inputs['Base Color'].default_value=tuple(srgb(x) for x in c[:3])+(1.,);P.inputs['Roughness'].default_value=d['roughness'];P.inputs['Metallic'].default_value=d['metallic'];P.inputs['Alpha'].default_value=c[3]
  if d['transparent']:
   # Source-only actual dual pane Fresnel/clear approximation, native transparent order unverified.
   tr=N.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.989,.998,.995,1.)
   gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=d['roughness'];fr=N.new('ShaderNodeFresnel');fr.inputs['IOR'].default_value=1.52
   mix=N.new('ShaderNodeMixShader');L.new(fr.outputs[0],mix.inputs[0]);L.new(tr.outputs[0],mix.inputs[1]);L.new(gl.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],N.get('Material Output').inputs[0]);mats[key]=m;return m
  # Godot top-origin UV transform expressed after flipping to Blender sampling coordinates.
  scale=d['uv_scale'];off=d['uv_offset'];uv=op('ADD',op('MULTIPLY',UV,tuple(scale)),(off[0],1-scale[1]-off[1],0))
  if d['albedo_map']:base(d['albedo_map'],uv)
  if d['normal_map']:normal(d['normal_map'],d['normal_scale'],uv)
  if d['rough_map']:rough(d['rough_map'],d['rough_channel'],uv)
  if d['metal_map']:L.new(sample(d['metal_map'],True,uv,0),P.inputs['Metallic'])
  if d['ao_map']:check(d['ao_map'])  # Original geometry provides raytraced occlusion; avoid baked double AO.
 else:
  u=d['uniforms'];resource=d['resource']
  if 'Tressa' in resource:
   # Same role-local atlas coordinates in native shader. CPU mip guard not exactly GPU derivative implementation.
   n=N.new('ShaderNodeVectorMath');n.operation='FRACTION';L.new(UV,n.inputs[0]);uv=op('ADD',op('MULTIPLY',n.outputs['Vector'],(1.,.25,1.)),(0.,.75-.25*u['role_row'],0.))
   base(u['base'],uv);rough(u['rgh'],0,uv);normal(u['nrm'],u['micro_strength'],uv);P.inputs['Metallic'].default_value=u['metal_fraction']
  elif 'SellaWood' in resource:
   if variant=='end':
    base(u['end_color']);P.inputs['Roughness'].default_value=.548
   else:base(u['face_color']);rough(u['face_rough']);normal(u['face_normal'],.72)
  elif 'Idra' in resource:
   if variant=='sole':P.inputs['Base Color'].default_value=(.035,.039,.036,1);P.inputs['Roughness'].default_value=.88
   else:
    c=sample(u['weave_color'])
    if variant=='binding':
     n=N.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1;n.inputs[2].default_value=(.74,.74,.74,1);L.new(c,n.inputs[1]);c=n.outputs[0]
    L.new(c,P.inputs['Base Color']);rough(u['weave_rough']);normal(u['weave_normal'],.43 if variant=='binding' else .70)
  else:raise ValueError(resource)
 mats[key]=m;return m
vertices=[];faces=[];ntri=0;glass_vertices=[];glass_faces=[]
for item in D['objects']:
 matrix=np.asarray(item['world'],float);baseM=matrix[:3].T;T=matrix[3]
 for mid,key in item['parts']:
  xyz=np.fromfile(geo/(mid+'.xyz'),dtype='<f4').reshape(-1,3);nrm=np.fromfile(geo/(mid+'.norm'),dtype='<f4').reshape(-1,3);uv=np.fromfile(geo/(mid+'.uv'),dtype='<f4').reshape(-1,2);idx=np.fromfile(geo/(mid+'.idx'),dtype='<i4').reshape(-1,3)
  world=xyz@baseM.T+T;normals=nrm@np.linalg.inv(baseM)
  # Use observed triangle winding aligned to actual original emitted normal.
  if len(nrm)==len(xyz):
   f=idx[:,[0,1,2]];cross=np.cross(world[f[:,1]]-world[f[:,0]],world[f[:,2]]-world[f[:,0]]);v=np.sum(cross*normals[f[:,0]],axis=1)
   if np.median(v)<0:idx=idx[:,[0,2,1]]
  verts=[tuple(G(v)) for v in world]
  m=bpy.data.meshes.new(item['path']+'/'+mid);m.from_pydata(verts,[],idx.tolist());m.update();ob=bpy.data.objects.new(item['path']+'/'+mid,m);bpy.context.collection.objects.link(ob)
  md=D['materials'][key];trans=md.get('transparent',0)>0;variants=['main']
  if 'SellaWood' in md['resource']:variants+=['end']
  if 'IdraUpholstery' in md['resource']:variants+=['sole','binding']
  for va in variants:m.materials.append(material(key,va))
  if len(uv):
   u=m.uv_layers.new(name='Original UV0 converted')
   for poly in m.polygons:
    if len(variants)>1:
     vals=uv[np.asarray(poly.vertices)];av=np.abs(vals[:,1]).mean()
     poly.material_index= (1 if av>90 else 0) if 'SellaWood'in md['resource'] else (1 if av>74 else 2 if av>25 else 0)
    for li in poly.loop_indices:
     v=uv[m.loops[li].vertex_index].copy()
     if 'SellaWood'in md['resource'] and poly.material_index==1:v+=(-64,99)
     u.data[li].uv=(float(v[0]),float(1-v[1]))
  if len(nrm)==len(xyz):
   for poly in m.polygons:poly.use_smooth=True
   m.normals_split_custom_set_from_vertices([G(v).normalized() for v in normals])
  if trans:
   ob.visible_shadow=False
   offset=len(glass_vertices);glass_vertices+=world.tolist();glass_faces+=(idx.astype(int)+offset).tolist()
  else:
   offset=len(vertices);vertices+=world.tolist();faces+=(idx.astype(int)+offset).tolist();ntri+=len(idx)
tree=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
# Two additional inspection cameras within same existing room (not mutations of archived native camera poses).
c=bpy.data.cameras.new('First-person inspection');c.sensor_fit='HORIZONTAL';c.sensor_width=36.;c.clip_start=.02;c.clip_end=140
cam=bpy.data.objects.new('First-person inspection',c);bpy.context.collection.objects.link(cam);sc.camera=cam
cameras={'street':{'eye':[0.,1.62,1.5],'target':[-2.6,4.69,-42.0],'lens':57.},'detail':{'eye':[-7.2,1.62,5.3],'target':[-2.6,4.69,-42.0],'lens':95.}}
for n,v in cameras.items():
 cam.location=G(v['eye']);cam.rotation_euler=(G(v['target'])-cam.location).to_track_quat('-Z','Y').to_euler();c.lens=v['lens'];sc.render.filepath=str(out/(n+'.exr'));bpy.ops.render.render(write_still=True)
 v['exr_sha256']=hashlib.sha256((out/(n+'.exr')).read_bytes()).hexdigest()
old=np.load(oldray);assert np.array_equal(np.asarray(vertices,np.float32),old['verts']) and np.array_equal(np.asarray(faces,np.int32),old['faces']),'Original opaque receiver arrays differ'
np.savez_compressed(out/'actual-glass-ray-mesh.npz',verts=np.asarray(glass_vertices,np.float32),faces=np.asarray(glass_faces,np.int32))
(out/'reference.json').write_text(json.dumps({'source':'Actual original 314 native Far Ridgemere/Merrin diagnostic skyline placements; exact original Woldmere opaque mesh arrays independently equality checked against retained source, actual original PBR channels and existing CIE overcast light. 96spp adaptive Cycles CPU, no OIDN, original dual pane Fresnel/clear source approximation, no native GPU screenshot/sort. Actual 1.62m eye distance and second optical zoom inspection. Not recovered J skyline or a finished map.','original_opaque_ray_sha256':hashlib.sha256(oldray.read_bytes()).hexdigest(),'actual_glass_ray_sha256':hashlib.sha256((out/'actual-glass-ray-mesh.npz').read_bytes()).hexdigest(),'native_source_manifest_sha256':hashlib.sha256((geo/'native-geometry-manifest.json').read_bytes()).hexdigest(),'opaque_triangles':ntri,'original_placed_mesh_nodes':len(D['objects']),'textures':pins,'cameras':cameras,'raster':[790,474]},indent=2)+'\n')
