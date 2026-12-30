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
host,geo,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
out.mkdir(exist_ok=True,parents=True)
D=json.loads((geo/'native-geometry-manifest.json').read_text())
expected=json.loads((r/'source/original-receiver-and-asset-custody.json').read_text())['files']
pins={}
def check(path):
 f=host/path.replace('res://','')
 a=expected[str(f.relative_to(host))];b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==a['sha256'] and len(b)==a['bytes'],f
 pins[str(f.relative_to(host))]=a
 return f
def G(v):return Vector((v[0],-v[2],v[1]))
def srgb(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48;sc.cycles.seed=199;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False;sc.cycles.max_bounces=5
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=640;sc.render.resolution_y=384;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=96;sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Actual crossing neutral daylight');sc.world.use_nodes=True
nt=sc.world.node_tree;nt.nodes.clear();sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(24);sky.sun_rotation=math.radians(132);sky.sun_disc=False;sky.air_density=.9;sky.dust_density=.65;bg=nt.nodes.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.30;nt.links.new(sky.outputs[0],bg.inputs[0]);nt.links.new(bg.outputs[0],nt.nodes.new('ShaderNodeOutputWorld').inputs[0])
sun=bpy.data.lights.new('Shallow directional daylight','SUN');sun.energy=2.5;sun.angle=math.radians(1.8);ob=bpy.data.objects.new('Sun',sun);sc.collection.objects.link(ob);ob.rotation_euler=Vector((.47,-.82,-.41)).to_track_quat('-Z','Y').to_euler()
sc.view_settings.exposure=0.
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
  if d['transparent']:P.inputs['Specular IOR Level'].default_value=.52
  # Godot top-origin UV transform expressed after flipping to Blender sampling coordinates.
  scale=d['uv_scale'];off=d['uv_offset'];uv=op('ADD',op('MULTIPLY',UV,tuple(scale)),(off[0],1-scale[1]-off[1],0))
  if d.get('world_triplanar'):uv=op('MULTIPLY',N.new('ShaderNodeNewGeometry').outputs['Position'],tuple(scale))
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
vertices=[];faces=[];ntri=0;accessories=[];all_objects=[]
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
  all_objects.append(ob)
  if item['path'].startswith('CivicAccessoriesReceivingValidation001/'):accessories.append(ob)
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
  if trans:ob.visible_shadow=False
  else:
   offset=len(vertices);vertices+=world.tolist();faces+=(idx.astype(int)+offset).tolist();ntri+=len(idx)

assert len(accessories)>0
from mathutils import Matrix
c=bpy.data.cameras.new('Actual native source accessory inspection cameras');c.sensor_fit='HORIZONTAL';c.sensor_width=36.;cam=bpy.data.objects.new('Matched original source camera',c);bpy.context.collection.objects.link(cam);sc.camera=cam
rec=[];camera_records={}
for name in ['ActualGroupApproachEye','ActualGroupSideEye']:
 v=D['cameras'][name];M=np.asarray(v['transform'],float);cam.location=G(M[3]);cam.rotation_euler=Matrix((G(M[0]),G(M[1]),G(M[2]))).transposed().to_euler();c.clip_start=v['near'];c.clip_end=v['far'];c.lens=36/(2*math.tan(math.radians(v['vertical_fov'])/2)*(640./384.));camera_records[name]={'native_camera':v,'actual_horizontal_CPU_focal_equivalent_mm':c.lens}
 for mode in ['original','assembled']:
  for ob in accessories:ob.hide_render=(mode=='original')
  assert all(not ob.hide_render for ob in all_objects if ob not in accessories)
  f=out/(name+'-'+mode+'.jpg');sc.render.filepath=str(f);bpy.ops.render.render(write_still=True)
  rec.append({'camera':name,'mode':mode,'actual_file':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'actual_CPU_exposure':sc.view_settings.exposure,'samples':sc.cycles.samples})
  print('ACTUAL_CIVIC_RECEIVING_CPU_SOURCE',name,mode,f.stat().st_size,flush=True)
(out/'actual-assembled-source-render-receipt.json').write_text(json.dumps({'scope':'Actual native loaded original source Henshaw stock geometry/material arrays, plus actual two existing registered prop roles and material paths. Same exact native source camera and fixed CPU-render lighting/exposure, only actual accessory render visibility changes. World-planar material approximation, not runtime renderer parity. Original stock selected LOD fixed for both modes. No full map, baseline asset, gameplay or measured GPU performance.','actual_combined_native_source_manifest_sha256':hashlib.sha256((geo/'native-geometry-manifest.json').read_bytes()).hexdigest(),'actual_source_opaque_triangles':ntri,'original_source_selected_placements':len(D['objects'])-9,'actual_combined_source_selected_placements':len(D['objects']),'actual_original_and_assembly_camera_records':camera_records,'actual_source_texture_dependencies_checked':pins,'actual_rendered_images':rec},indent=2)+chr(10))
