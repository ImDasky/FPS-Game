"""Photograph the unchanged native read-back geometry of the opened Godot 4.8 scene in CPU Cycles.
Not a Godot GPU screenshot. All geometry, authored UVs, normals, materials and camera transforms come
from the native scene. Explicit sky, physically representative transparent-glazing translation and
radiometric source rig are described in each file's camera receipt; no game-pixel/performance claim."""
import sys,json,math,hashlib
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Matrix
args=sys.argv[sys.argv.index('--')+1:];source,host,dest=map(Path,args[:3]);camname=args[3];samples=int(args[4]);mode=args[5] if len(args)>5 else 'beauty';dest.mkdir(parents=True,exist_ok=True)
j=json.loads((source/'native-geometry-manifest.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.014;scene.cycles.adaptive_min_samples=12
scene.cycles.max_bounces=7;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3;scene.cycles.transmission_bounces=4;scene.cycles.transparent_max_bounces=8;scene.cycles.seed=20261229
scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.resolution_percentage=100
scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_depth='8';scene.view_settings.view_transform='AgX'
B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));Binv=B.inverted()
def Bv(v):return Vector((v[0],-v[2],v[1]))
def G(t):return Matrix([list(x)+[0. if i<3 else 1.] for i,x in enumerate(t)]).transposed()
def aimed(obj,pos,dest):obj.location=Bv(pos);obj.rotation_euler=(Bv(dest)-obj.location).to_track_quat('-Z','Y').to_euler()
images={};palette={};tech={}
def tex(nt,url,raw,vec):
 if not url:return None
 k=(url,raw);p=(host/url.removeprefix('res://')).resolve();assert p.is_file(),p
 if k not in images:
  img=bpy.data.images.load(str(p),check_existing=False);img.colorspace_settings.name='Non-Color' if raw else 'sRGB';images[k]=img
 s=nt.nodes.new('ShaderNodeTexImage');s.image=images[k];s.extension='REPEAT';s.interpolation='Linear';nt.links.new(vec,s.inputs['Vector']);return s.outputs['Color']
def conv(nt,v,factor,offset):
 n=nt.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY_ADD';nt.links.new(v,n.inputs[0]);n.inputs[1].default_value=factor;n.inputs[2].default_value=offset;return n.outputs['Vector']
def scalar(nt,v,operation,a=None,b=None):
 n=nt.nodes.new('ShaderNodeMath');n.operation=operation
 for i,x in enumerate((v,a,b)):
  if x is None:continue
  if isinstance(x,(int,float)):n.inputs[i].default_value=x
  else:nt.links.new(x,n.inputs[i])
 return n.outputs[0]
def component(nt,col,k):
 if col is None:return None
 sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(col,sep.inputs[0]);return sep.outputs[k if k in [0,1,2] else 0]
def att(nt,p,k,val):
 if val is None:return
 if hasattr(val,'node'):nt.links.new(val,p.inputs[k])
 else:p.inputs[k].default_value=val
def mat(key,part):
 pair=(key,part)
 if pair in palette:return palette[pair]
 m=j['materials'][key];clay=mode in ('clay','topology');native=m.get('resource','unlabelled');name=native.split('/')[-1]+'.'+part
 cm=bpy.data.materials.new(name=name);cm.use_nodes=True;nt=cm.node_tree;p=nt.nodes.get('Principled BSDF');o=nt.nodes.get('Material Output');vec=nt.nodes.new('ShaderNodeTexCoord').outputs['UV'];palette[pair]=cm
 if clay:
  p.inputs['Base Color'].default_value=(.36,.36,.36,1.);p.inputs['Roughness'].default_value=.77
  if mode=='topology' and any(x in native for x in ['A-INT-008']):
   wire=nt.nodes.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs[0].default_value=.57
   rgb=nt.nodes.new('ShaderNodeMixRGB');rgb.inputs[1].default_value=(.52,.58,.63,1.);rgb.inputs[2].default_value=(.012,.027,.042,1.)
   nt.links.new(wire.outputs[0],rgb.inputs[0]);nt.links.new(rgb.outputs[0],p.inputs['Base Color'])
  return cm
 if m['kind']=='standard':
  s=m['uv_scale'];off=m['uv_offset'];v=conv(nt,vec,(s[0],s[1],1.),(off[0],1.-s[1]-off[1],0.));base=tex(nt,m['albedo_map'],False,v);col=m['albedo']
  if base is not None:
   if col[:3]!=[1.,1.,1.]:
    mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.;mult.inputs[2].default_value=col;nt.links.new(base,mult.inputs[1]);base=mult.outputs[0]
   att(nt,p,'Base Color',base)
  else:att(nt,p,'Base Color',col)
  rr=component(nt,tex(nt,m['rough_map'],True,v),m['rough_channel'])
  if rr is not None:rr=scalar(nt,rr,'MULTIPLY',float(m['roughness']))
  att(nt,p,'Roughness',rr if rr is not None else m['roughness']);att(nt,p,'Metallic',m['metallic']);nm=tex(nt,m['normal_map'],True,v);strength=m['normal_scale']
  if m['transparent']:
   # Two real surfaces per 6mm fixed pane; physical Fresnel+sky reflection, clear interior transmission.
   # This is deliberately not advertised as the Compatibility renderer's alpha blend.
   tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.989,.998,.995,1.)
   gl=nt.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=m['roughness'];fr=nt.nodes.new('ShaderNodeFresnel');fr.inputs['IOR'].default_value=1.52
   mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(fr.outputs[0],mix.inputs[0]);nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(gl.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],o.inputs[0]);return cm
 else:
  u=m['uniforms'];nm=None;strength=0.
  if 'role_row' in u:
   # Native four-row atlas. Driver-specific dFdx mip footprint is not modeled by CPU sampler.
   fract=nt.nodes.new('ShaderNodeVectorMath');fract.operation='FRACTION';nt.links.new(vec,fract.inputs[0]);v=conv(nt,fract.outputs[0],(1.,.25,1.),(0.,(3-u['role_row'])*.25,0.));base=tex(nt,u['base'],False,v);rough=component(nt,tex(nt,u['rgh'],True,v),0);nm=tex(nt,u['nrm'],True,v);strength=u['micro_strength'];att(nt,p,'Metallic',u['metal_fraction'])
  elif 'face_color' in u:
   if part=='end':base=tex(nt,u['end_color'],False,vec);rough=.548
   else:
    base=tex(nt,u['face_color'],False,vec);rough=scalar(nt,component(nt,tex(nt,u['face_rough'],True,vec),0),'MULTIPLY_ADD',.82,.09);rough=scalar(nt,scalar(nt,rough,'MAXIMUM',.18),'MINIMUM',.82);nm=tex(nt,u['face_normal'],True,vec);strength=.72
  elif 'weave_color' in u:
   if part=='sole':base=(.035,.039,.036,1.);rough=.88
   else:
    base=tex(nt,u['weave_color'],False,vec);rough=component(nt,tex(nt,u['weave_rough'],True,vec),0);nm=tex(nt,u['weave_normal'],True,vec);strength=.43 if part=='binding' else .70
    if part=='binding':
     n=nt.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1.;n.inputs[2].default_value=(.74,.74,.74,1.);nt.links.new(base,n.inputs[1]);base=n.outputs[0];rough=scalar(nt,rough,'ADD',.022)
  else:raise ValueError('Unknown native object material '+native)
  att(nt,p,'Base Color',base);att(nt,p,'Roughness',rough)
 if nm is not None:
  n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=strength;nt.links.new(nm,n.inputs['Color']);nt.links.new(n.outputs[0],p.inputs['Normal'])
 return cm
def path(k,ext):return np.fromfile(source/(k+ext),dtype='<i4' if ext=='.idx' else '<f4')
def rgb_to_b(a):return np.column_stack((a[:,0],-a[:,2],a[:,1])).astype(np.float32)
def loaded(k,h):
 if (k,h) in tech:return tech[k,h]
 g=j['meshes'][k];v=rgb_to_b(path(k,'.xyz').reshape(-1,3));ns=path(k,'.norm').reshape(-1,3);ns=rgb_to_b(ns) if len(ns)>0 else ns;uv=path(k,'.uv').reshape(-1,2);ix=path(k,'.idx').reshape(-1,3).copy();assert len(ix)==g['tris']
 sign=0.
 if len(ns)==len(v):
  cp=np.cross(v[ix[:,1]]-v[ix[:,0]],v[ix[:,2]]-v[ix[:,0]]);mag=np.linalg.norm(cp,axis=1);usable=mag>1e-12
  score=(cp[usable]*(ns[ix[usable]].mean(axis=1))).sum(axis=1)/mag[usable];sign=float(np.median(score))
 if sign<0 or not len(ns):ix[:,[1,2]]=ix[:,[2,1]]
 mesh=bpy.data.meshes.new(k+'-'+h);mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v.ravel());mesh.loops.add(ix.size);mesh.loops.foreach_set('vertex_index',ix.ravel());mesh.polygons.add(len(ix));mesh.polygons.foreach_set('loop_start',np.arange(0,ix.size,3,dtype=np.int32));mesh.polygons.foreach_set('loop_total',np.full(len(ix),3,dtype=np.int32));mesh.update(calc_edges=True)
 if len(ns)==len(v):mesh.polygons.foreach_set('use_smooth',np.ones(len(ix),dtype=np.bool_));mesh.normals_split_custom_set_from_vertices(ns.tolist())
 m=j['materials'][h];parts=['authored']
 if len(uv)==len(v):
  uvB=uv.copy();uvB[:,1]=1.-uvB[:,1];spec=m.get('uniforms',{});slots=np.zeros(len(ix),dtype=np.int32)
  if 'face_color' in spec:
   parts+=['end'];idx=np.abs(uv[:,1])>90;uvB[idx,0]-=64.;uvB[idx,1]-=99.;slots[idx[ix].all(axis=1)]=1
  elif 'weave_color' in spec:
   parts+=['binding','sole'];vm=np.abs(uv[ix,1]).mean(axis=1);slots[vm>25.]=1;slots[vm>74.]=2
  ux=mesh.uv_layers.new(name='Native authored primary');ux.data.foreach_set('uv',np.ascontiguousarray(uvB[ix].reshape(-1,2).ravel()))
  for pn in parts:mesh.materials.append(mat(h,pn))
  mesh.polygons.foreach_set('material_index',slots)
 else:mesh.materials.append(mat(h,'authored'))
 tech[k,h]=mesh;return mesh
drawn=0
for obj in j['objects']:
 for k,h in obj['parts']:
  me=loaded(k,h);ob=bpy.data.objects.new(obj['path'].replace('/','·'),me);scene.collection.objects.link(ob);ob.matrix_world=B@G(obj['world'])@Binv;drawn+=1
info=j['cameras'][camname];camera=bpy.data.cameras.new('Exact native '+camname);co=bpy.data.objects.new(camname,camera);scene.collection.objects.link(co);ct=info['transform'];co.location=Bv(ct[3]);co.rotation_euler=(-Bv(ct[2])).to_track_quat('-Z','Y').to_euler();camera.sensor_fit='HORIZONTAL';camera.sensor_width=36.;camera.lens=36./(2.*(640/404)*math.tan(math.radians(info['vertical_fov'])*.5));camera.clip_start=info['near'];camera.clip_end=info['far'];scene.camera=co
world=bpy.data.worlds.new('Outdoor horizon, no studio cards');scene.world=world;world.use_nodes=True;n=world.node_tree.nodes;ln=world.node_tree.links;bg=n.get('Background');t=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');ln.new(t.outputs['Normal'],sp.inputs[0]);r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='EASE';r.color_ramp.elements[0].position=0.;r.color_ramp.elements[0].color=(.68,.72,.76,1.);r.color_ramp.elements[1].position=.78;r.color_ramp.elements[1].color=(.25,.41,.65,1.);ln.new(sp.outputs['Z'],r.inputs[0]);ln.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.46
sun=bpy.data.lights.new('Native sun direction, clear late daylight','SUN');sun.energy=2.25;sun.color=(1.,.91,.81);sun.angle=math.radians(1.2);sunob=bpy.data.objects.new('Street sun',sun);scene.collection.objects.link(sunob);aimed(sunob,(-2.1,1.42,2.7),(1.,.25,-.075))
pr=bpy.data.lights.new('Native-position room practical','POINT');pr.energy=0.;pr.color=(1.,.80,.64);pr.shadow_soft_size=.13;po=bpy.data.objects.new('Warm point',pr);scene.collection.objects.link(po);po.location=Bv((3.06,2.43,-2.75))
if mode=='neutral':
 bg.inputs[1].default_value=0.90;sun.energy=1.1;sun.angle=math.radians(12.);sun.color=(1.,1.,1.)
d=dest/(camname+'-'+mode+'.png');scene.render.filepath=str(d.resolve());bpy.ops.render.render(write_still=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
(d.with_suffix('.json')).write_text(json.dumps({'map':'Map001 / A-INT-008 Briarwell R2 wrapped terminal','scope':'Actual native-geometry readback, professionally framed but fixed native camera and CPU Cycles evidence; no GPU/frame-rate claim.','native_geometry_lock_sha256':sha(source/'native-geometry-manifest.json'),'source_material_count':len(j['materials']),'source_placements':len(j['objects']),'actual_drawn_surface_placements':drawn,'distinct_actual_meshes':len(j['meshes']),'world_space_visible_triangles_at_street_lod':sum(j['meshes'][k]['tris'] for obj in j['objects'] for k,h in obj['parts']),'camera':info,'view':camname,'inspection':mode,'raster':[720,455],'blender':bpy.app.version_string,'samples_max':samples,'rendered_png_sha256':sha(d),'lighting':('Neutral inspection only: broad gradient sky at 0.90 strength and 12-degree soft white sun, unchanged source native camera/material/geometry. CPU renderer, not native pixels.' if mode=='neutral' else 'Gradient sky (no studio cards), approximately 21-degree oblique daylight into an explicitly open-top diagnostic apartment receiver and no artificial practical lamp; CPU exposure and clear glass Fresnel translated, not native renderer equivalence. Real imported normal/roughness/albedo maps; indirect contact from path tracing, not multiplied AO; derivative-capped Godot atlas footprint does not transfer exactly to Cycles. No new set dressing.')},indent=2)+'\n')
print('WICKLOW_ACTUAL_RENDER',d,sha(d),drawn,flush=True)
