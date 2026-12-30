"""Only actual Godot decoded source geometry/mats and native camera transforms.
CPU Cycles optical source comparison; never a native GPU screenshot."""
from pathlib import Path
import math,sys,hashlib,json,bpy,numpy as np,zipfile,ast
from mathutils import Matrix,Vector
data,host,q,archive,oldq=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);out=q/'previews';out.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lock=json.loads((oldq/'source/actual-inner-context-source-lock.json').read_text())['all_source_pins']
for k,v in lock.items():
 if not v['ephemeral_import_sidecar']:assert sha(host/k)==v['sha256'],(k,'exact original source body changed')
j=json.loads((data/'native-geometry-manifest.json').read_text());validation=json.loads((data/'native-validation.json').read_text());assert validation['status']=='PASS' and validation['checks_passed']==1139 and not validation['failures'],validation
assert j['cameras']==json.loads((oldq/'evidence/actual-native-geometry-manifest.json').read_text())['cameras']
for k,v in json.loads((q/'source/exact-detached-placement-lock.json').read_text())['new_unique_reference_text_pins'].items():assert sha(host/k)==v['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def G(t):
 x,y,z,o=t
 return Matrix(((x[0],y[0],z[0],o[0]),(x[1],y[1],z[1],o[1]),(x[2],y[2],z[2],o[2]),(0,0,0,1)))
def nodes(k,m):
 assert m['kind']=='standard',(k,m['kind'],m.get('resource'),'actual unsupported material; do not substitute')
 mat=bpy.data.materials.new(k);mat.use_nodes=True;nt=mat.node_tree;b=nt.nodes['Principled BSDF'];al=m['albedo'];b.inputs['Base Color'].default_value=tuple(al);b.inputs['Roughness'].default_value=m['roughness'];b.inputs['Metallic'].default_value=m['metallic'];b.inputs['Specular IOR Level'].default_value=m['specular'];b.inputs['Alpha'].default_value=al[3]if m['transparent'] else 1.
 # Corresponding CPU optical approximation of source authored UV/color/texture settings.
 # Keep exact original maps; material AO remains on native resource rather than
 # pretending CPU PBR same as Godot AO. Cycles supplies real contact occlusion.
 tc=nt.nodes.new('ShaderNodeTexCoord');rate=nt.nodes.new('ShaderNodeVectorMath');rate.operation='MULTIPLY';rate.inputs[1].default_value=tuple(m['uv_scale'])
 if m['triplanar']:
  n=nt.nodes.new('ShaderNodeNewGeometry');coord=n.outputs['Position']if m['world_triplanar']else tc.outputs['Object']
 else:coord=tc.outputs['UV']
 nt.links.new(coord,rate.inputs[0]);add=nt.nodes.new('ShaderNodeVectorMath');add.operation='ADD';add.inputs[1].default_value=tuple(m['uv_offset']);nt.links.new(rate.outputs[0],add.inputs[0])
 def texture(path,color_space):
  assert path.startswith('res://'),path
  rel=path[6:];f=host/rel;assert rel in lock and f.is_file() and sha(f)==lock[rel]['sha256'],path
  n=nt.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name=color_space;n.image=im;n.extension='REPEAT'if m['repeat']else'EXTEND';nt.links.new(add.outputs[0],n.inputs['Vector'])
  if m['triplanar']:n.projection='BOX';n.projection_blend=.15
  return n
 def mulcolor(out,fac):
  n=nt.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1.;nt.links.new(out,n.inputs[1]);n.inputs[2].default_value=fac;return n.outputs[0]
 def channel(n,which):
  if which==3:return n.outputs['Alpha']
  if which==4:
   x=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(n.outputs['Color'],x.inputs[0]);return x.outputs[0]
  x=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(n.outputs['Color'],x.inputs[0]);return x.outputs[['Red','Green','Blue'][which]]
 def scalar(out,fac):
  n=nt.nodes.new('ShaderNodeMath');n.operation='MULTIPLY';n.inputs[1].default_value=fac;nt.links.new(out,n.inputs[0]);return n.outputs[0]
 base=None
 if m['albedo_map']:
  tex=texture(m['albedo_map'],'sRGB');base=mulcolor(tex.outputs['Color'],tuple(al))
 if m['vertex_color']:
  v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Actual Native Linear Vertex Color'
  if base is None:base=mulcolor(v.outputs['Color'],tuple(al))
  else:
   n=nt.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1.;nt.links.new(base,n.inputs[1]);nt.links.new(v.outputs['Color'],n.inputs[2]);base=n.outputs[0]
 if base is not None:nt.links.new(base,b.inputs['Base Color'])
 if m['rough_map']:nt.links.new(scalar(channel(texture(m['rough_map'],'Non-Color'),m['rough_channel']),m['roughness']),b.inputs['Roughness'])
 if m['metal_map']:nt.links.new(scalar(channel(texture(m['metal_map'],'Non-Color'),m['metal_channel']),m['metallic']),b.inputs['Metallic'])
 if m['normal_map']:
  n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=m['normal_scale'];nt.links.new(texture(m['normal_map'],'Non-Color').outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],b.inputs['Normal'])
 if m['emission_enabled']:
  b.inputs['Emission Color'].default_value=tuple(m['emission']);b.inputs['Emission Strength'].default_value=m['emission_energy']
 return mat
# Exact old original furnished room's material shader correspondence from
# the already retained source archive, for native ShaderMaterial roles only.
assert sha(archive)=='d9f7737f96d960ece1b47d128daaa7af7eed543a25ba2dff90d83a45bdaded6b'
with zipfile.ZipFile(archive)as z:
 oldshader=z.read('Editable-sources/work/map001/assets/01/A-WALL-008/r1.4-assembled/source/photograph_godot_receiver.py')
assert hashlib.sha256(oldshader).hexdigest()=='1e1dff5fef801525bb6399e7545f3ffd9e770902dfea56bf8a530be788458829'
tree=ast.parse(oldshader);mode='beauty';images={};palette={}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ['tex','conv','scalar','component','att','mat']],type_ignores=[]),'exact archived source shader correspondence','exec'))
for m in j['materials'].values():
 if m['kind']=='shader':
  assert m.get('shader','').startswith('res://')
  for path in [m['shader']]+[v for v in m['uniforms'].values()if isinstance(v,str)and v.startswith('res://')]:
   k=path[6:];assert k in lock and sha(host/k)==lock[k]['sha256']
mats={k:nodes(k,v)for k,v in j['materials'].items()if v['kind']=='standard'}
assert sum(v['kind']=='shader'for v in j['materials'].values())==5
geometry={}
def mesh(ident,mh):
 key=ident,mh
 if key in geometry:return geometry[key]
 d=j['meshes'][ident]
 v=np.fromfile(data/(ident+'.xyz'),'<f4').reshape(-1,3)
 n=np.fromfile(data/(ident+'.norm'),'<f4').reshape(-1,3)
 t=np.fromfile(data/(ident+'.uv'),'<f4').reshape(-1,2)
 idx=np.fromfile(data/(ident+'.idx'),'<i4').reshape(-1,3)
 assert len(v)==d['vertices']and len(idx)==d['tris'],ident
 assert len(n)==len(v),(ident,'missing actual native normals')
 assert len(t)==len(v) or not j['materials'][mh].get('albedo_map') and j['materials'][mh]['kind']=='standard',(ident,'missing UV for actual material map')
 # Godot native clockwise face order vs Blender counterclockwise. Select actual
 # source winding orientation against native normals, not a guessed silhouette.
 # Explicit native Y-up to Blender Z-up local basis conversion keeps world-
 # coordinate box projections and mesh local normals in the same frame.
 v=v[:,[0,2,1]].copy();v[:,1]*=-1;n=n[:,[0,2,1]].copy();n[:,1]*=-1
 tri=v[idx];dots=np.einsum('ij,ij->i',np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),n[idx].mean(1))
 if np.median(dots)<0:idx=idx[:,[0,2,1]]
 m=bpy.data.meshes.new(ident);m.from_pydata(v.tolist(),[],idx.tolist());m.update()
 loops=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',loops)
 native=j['materials'][mh];shader=native.get('uniforms',{});parts=['authored'];slots=np.zeros(len(idx),np.int32)
 if len(t):
  uv=t.copy();uv[:,1]=1-uv[:,1]
  # Same exact original source material role thresholds from prior Wicklow
  # source renderer; no texture changes or synthetic fallback.
  if 'face_color'in shader:
   parts+=['end'];end=np.abs(t[:,1])>90;uv[end,0]-=64.;uv[end,1]-=99.;slots[end[idx].all(axis=1)]=1
  elif 'weave_color'in shader:
   parts+=['binding','sole'];vm=np.abs(t[idx,1]).mean(axis=1);slots[vm>25.]=1;slots[vm>74.]=2
  m.uv_layers.new(name='Actual decoded native UV').data.foreach_set('uv',uv[loops].astype('float32').ravel())
 m.normals_split_custom_set([tuple(w)for w in n[loops]])
 for x in m.polygons:x.use_smooth=True
 if d['vertex_color']:
  c=np.fromfile(data/(ident+'.col'),'<f4').reshape(-1,4);assert len(c)==len(v)
  attr=m.color_attributes.new(name='Actual Native Linear Vertex Color',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',c.ravel())
 if native['kind']=='standard':m.materials.append(mats[mh])
 else:
  for part in parts:m.materials.append(mat(mh,part))
  m.polygons.foreach_set('material_index',slots)
 geometry[key]=m;return m
actual=[]
for obj in j['objects']:
 for ident,mh in obj['parts']:
  m=mesh(ident,mh);o=bpy.data.objects.new(obj['path']+' source '+ident,m);sc.collection.objects.link(o);o.matrix_world=B@G(obj['world'])@B.inverted();actual.append((o,obj))
# Diagnostic neutral ground under the source art, not building/foundation or map geometry.
floor=bpy.data.materials.new('Non-source diagnostic backdrop ONLY');floor.diffuse_color=(.22,.23,.24,1)
bpy.ops.mesh.primitive_plane_add(size=55,location=(0,2,-.20));bpy.context.object.data.materials.append(floor)
world=bpy.data.worlds.new('Same inspection sky');world.use_nodes=True;sc.world=world;bg=world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.76,.84,.95,1);bg.inputs['Strength'].default_value=.60
sun=bpy.data.lights.new('Single matched raking direct inspection','SUN');sun.energy=3.0;sun.angle=.07;sun.color=(1,.94,.84);s=bpy.data.objects.new('Actual matched source key',sun);sc.collection.objects.link(s);s.rotation_euler=Vector((.65,.55,-.42)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Actual native player eyes');co=bpy.data.objects.new('Actual two camera transforms',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_width=36.
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.device='CPU';sc.cycles.seed=17;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=720;sc.render.resolution_y=480;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=81;sc.view_settings.look='AgX - Medium High Contrast'
res=[]
for view in ['EyeAcross','EyeWalk']:
 c=j['cameras'][view];co.matrix_world=B@G(c['transform']);cam.lens=36/(2*(720/480)*math.tan(math.radians(c['vertical_fov'])/2));cam.clip_start=c['near'];cam.clip_end=c['far']
 for context in [True]:
  n=0;tri=0;old=0;new=0
  for o,x in actual:
   o.hide_render=view not in x['selected_views']or x['context']and not context
   if not o.hide_render:
    n+=1;tri+=len(o.data.polygons);new+=int(x['context']);old+=int(not x['context'])
  fn=view+'-actual-placement-clearance-alternative.jpg'
  sc.render.filepath=str(out/fn);bpy.ops.render.render(write_still=True)
  res.append({'file':fn,'exact_sha256':sha(out/fn),'fixed_native_eye':view,'camera_transform':c['transform'],'inner_room_added':context,'actual_visible_native_surface_instances':n,'actual_unchanged_original_frontage_surfaces':old,'actual_added_original_inner_room_surfaces':new,'actual_selected_source_tris':tri,'raster':[720,480],'samples':64})
  print('FRONTAGE_PLACEMENT_ALT_SOURCE',fn,res[-1],flush=True)
(out/'actual-matched-camera-register.json').write_text(json.dumps({'scope':'Actual native Godot decoded source arrays, explicit exact Y-up to Z-up local/world basis correction for CPU triplanar projection, original material/vertex color resources, two genuine engine camera transforms and selected LOD. CPU Cycles optical approximation; direct ambient placement in native source unchanged, no native GPU/performance claim; no backdrop masquerading as architecture/foundation. Exact original held inner-room matched camera/lighting unchanged. Only actual bin and paired Marshfold instance positions moved in detached alternative. Native clearance now passes original full gates without exceptions; previous source room strict 15 failures remain separate, no whole approval. Reference held controls are existing actual prior source frame images, not rerendered. Shader role CPU correspondence exact prior archived source driver on only five actual native ShaderMaterial roles, not GPU parity.','records':res},indent=2)+'\n')
