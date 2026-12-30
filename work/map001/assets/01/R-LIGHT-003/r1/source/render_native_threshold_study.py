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
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.seed=199;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False;sc.cycles.max_bounces=5
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=640;sc.render.resolution_y=384;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=96;sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.
sc.world=bpy.data.worlds.new('Original Wicklow light direction / Cycles approximation');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.47,.56,.69,1);bg.inputs['Strength'].default_value=.39
def light(name,typ,pos,d,col,power,size):
 l=bpy.data.lights.new(name,typ);l.color=col;l.energy=power
 if typ=='SUN':l.angle=size
 else:l.shadow_soft_size=size
 o=bpy.data.objects.new(name,l);bpy.context.collection.objects.link(o);o.location=G(pos);o.rotation_euler=G(d).to_track_quat('-Z','Y').to_euler()
receipt=json.loads((r/'tests/native-primary.json').read_text());V=receipt['variants'];B=V['baseline'];assert len(V)==3
S=B['actual_sun'];direction=-np.array(S['world'][2]);light('Detached study exact native original key','SUN',S['world'][3],direction,S['color'][:3],S['energy'],.05)
# For CPU comparative study only, exact original native light energy values are translated using the already-established prior source 32 W/.78 heuristic.
P=B['actual_practical'];lamp=bpy.data.lights.new('Actual original practical setting CPU approximation','POINT');lamp.shadow_soft_size=.22
lamp_obj=bpy.data.objects.new('Original detached practical source',lamp);sc.collection.objects.link(lamp_obj);lamp_obj.location=G(P['world'][3])
fill=bpy.data.lights.new('Optional detached art fill CPU approximation','POINT');fill.shadow_soft_size=.20
fill_obj=bpy.data.objects.new('Optional detached study fill',fill);sc.collection.objects.link(fill_obj)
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
vertices=[];faces=[];ntri=0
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
  if trans:ob.visible_shadow=False
  else:
   offset=len(vertices);vertices+=world.tolist();faces+=(idx.astype(int)+offset).tolist();ntri+=len(idx)

# Frozen Native original geometry, source material assignments and camera axes. No geometry edits between variants.
c=bpy.data.cameras.new('Matched native source camera');c.sensor_fit='HORIZONTAL';c.sensor_width=36.;cam=bpy.data.objects.new('Actual matched source camera',c);sc.collection.objects.link(cam);sc.camera=cam
camera_records={};renders=[];mult=32./.78
for name in ['doorway_inward','original_inside_eye']:
 v=B['actual_camera'][name];M=np.asarray(v['transform'],dtype=float);cam.location=G(M[3]);basis=Matrix((G(M[0]),G(M[1]),G(M[2]))).transposed();cam.rotation_euler=basis.to_euler();c.clip_start=v['near'];c.clip_end=v['far'];c.lens=36./(2*math.tan(math.radians(v['fov_vertical'])/2.)*(640./384.))
 camera_records[name]={'native_source_camera':v,'actual_CPU_camera_horizontal_focal_equivalent_mm':c.lens,'actual_render_resolution':[640,384],'camera_transform_locked':True}
 for mode in ['baseline','underfilled_negative','balanced_candidate']:
  profile=V[mode];assert profile['actual_env']==B['actual_env'] and profile['actual_sun']==B['actual_sun'] and profile['actual_camera']==B['actual_camera']
  q=profile['actual_practical'];lamp.color=q['color'][:3];lamp.energy=q['energy']*mult;assert q['world']==P['world']
  F=profile['actual_optional_local_fill']
  if F:
   fill_obj.location=G(F['world'][3]);fill.color=F['color'][:3];fill.energy=F['energy']*mult
  else:fill.energy=0.
  outp=out/(name+'-'+mode+'.jpg');sc.render.filepath=str(outp);bpy.ops.render.render(write_still=True)
  renders.append({'camera':name,'profile':mode,'actual_file':outp.name,'bytes':outp.stat().st_size,'sha256':hashlib.sha256(outp.read_bytes()).hexdigest(),'native_practical_property':q,'native_local_fill_property':F,'actual_CPU_point_power_W_relative_heuristic':lamp.energy,'actual_CPU_fill_power_W_relative_heuristic':fill.energy,'actual_fixed_CPU_exposure':sc.view_settings.exposure,'actual_fixed_Cycles_samples':sc.cycles.samples})
  print('REAL_CPU_SOURCE_STUDY',name,mode,outp.stat().st_size,flush=True)
(out/'actual-source-light-study-render-receipt.json').write_text(json.dumps({'scope':'Actual original fresh exported native room geometry and registered original PBR maps, exact native source camera transforms, actual detached native light parameters as relative CPU light inputs. Fixed source CPU tone/exposure/geometry; approximate original world/sun color mapping and point-power mapping, not GL Compatibility runtime optics, true game GI or actual real-world installation.','actual_original_source_manifest_sha256':hashlib.sha256((geo/'native-geometry-manifest.json').read_bytes()).hexdigest(),'actual_original_opaque_triangles':ntri,'placed_native_source_mesh_objects':len(D['objects']),'texture_dependencies_checked':pins,'actual_matched_cameras':camera_records,'actual_source_renders':renders},indent=2)+'\n')
