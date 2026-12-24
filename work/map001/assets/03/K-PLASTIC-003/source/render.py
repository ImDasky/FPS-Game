"""CPU photographic test of actual Godot-returned mesh, UV, PBR texture bytes and calibrated material scales; no native framebuffer or game placement claims."""
import sys,math,json,hashlib
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
arg=sys.argv[sys.argv.index('--')+1:];native,fields,out=[Path(s).resolve() for s in arg[:3]];selection=set(arg[3].split(',')) if len(arg)>3 else None;out.mkdir(exist_ok=True,parents=True)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ncheck=json.loads((native/'native-receipt.json').read_text());assert ncheck['pass'];maps={}
for f in ncheck['source_fields']:
 p=fields/Path(f['source']).name;assert H(p)==f['source_sha256'] and f['native_base_mip_byte_equal'];maps[f['role']]=p
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.seed=63477;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.005;s.cycles.samples=192;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='None';s.view_settings.exposure=0
world=bpy.data.worlds.new('studio');world.use_nodes=True;bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.36,.37,.38,1);s.world=world
def mat(name,col=(.50,.50,.47),rough=.455):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=0;p.inputs['IOR'].default_value=1.47;p.inputs['Specular IOR Level'].default_value=.45;return m,p
def film(control=False):
 m,p=mat('same pigment, deliberately smooth uniform control' if control else 'actual 64 x 48 mm directional mould-lay field')
 nt=m.node_tree
 for role,source in maps.items():
  if control and role!='albedo_texture':continue
  t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(source),check_existing=True);t.image.colorspace_settings.name='sRGB' if role=='albedo_texture' else 'Non-Color';t.extension='REPEAT';t.interpolation='Linear'
  if role=='albedo_texture':nt.links.new(t.outputs['Color'],p.inputs['Base Color'])
  elif role=='roughness_texture':nt.links.new(t.outputs['Color'],p.inputs['Roughness'])
  else:
   nm=nt.nodes.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map='actual native material post-scale UV';nm.inputs['Strength'].default_value=.25;nt.links.new(t.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],p.inputs['Normal'])
 return m
good=film();flatfilm=film(True)
def transform(arr):
 a=np.array(arr);return np.c_[a[:,0],-a[:,2],a[:,1]]
objects={}
for xx in ncheck['test_geometry']:
 key=xx['path'];path=native/(key+'-native.json');assert H(path)==xx['stream_sha256'];j=json.loads(path.read_text());faces=np.array(j['godot_indices'])[:,[0,2,1]].tolist();p=transform(j['positions']);normal_stream=j['normals']
 if key=='cross-axis':
  # The importer jointly repacks normal and tangent as the chart changes. Freeze exactly the original
  # independently returned normals for the brush-direction-only companion; real changed UVs are retained.
  baseline=json.loads((native/'coupon-native.json').read_text());assert j['positions']==baseline['positions'] and j['godot_indices']==baseline['godot_indices'];normal_stream=baseline['normals']
 n=transform(normal_stream);uv=np.array(j['godot_top_left_uv'])
 # Godot samples in top-left texture coordinates AFTER applying authored UV scale; implementing its V origin before scaling gives a different phase.
 extent=np.array(j['metres_per_uv']);uv=uv*extent[None,:]/np.array([.064,.048])[None,:];uv[:,1]=1.-uv[:,1]
 me=bpy.data.meshes.new(key+' actual native');me.from_pydata(p.tolist(),[],faces);me.update();me.normals_split_custom_set_from_vertices(n.tolist());layer=me.uv_layers.new(name='actual native material post-scale UV')
 for face in me.polygons:
  face.use_smooth=True
  for li in face.loop_indices:layer.data[li].uv=uv[me.loops[li].vertex_index]
 ob=bpy.data.objects.new(key,me);s.collection.objects.link(ob);me.materials.append(good);objects[key]=ob
def stage(*keys):
 for k,ob in objects.items():ob.hide_render=k not in keys;ob.location=(0,0,0);ob.data.materials[0]=good
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,-.00534));floor=bpy.context.object;floor.data.materials.append(mat('inert understated studio',(.061,.066,.063),.62)[0])
ca=bpy.data.cameras.new('physical orthographic calibration');camobj=bpy.data.objects.new('fixed matched camera',ca);s.collection.objects.link(camobj);s.camera=camobj;ca.type='ORTHO';ca.clip_start=.00005;ca.clip_end=5
def cam(where,look,width,pix):
 camobj.location=where;camobj.rotation_euler=(Vector(look)-Vector(where)).to_track_quat('-Z','Y').to_euler();ca.ortho_scale=width;s.render.resolution_x,s.render.resolution_y=pix
def light(n,src,target,pow,w,h,col,typ='AREA'):
 ll=bpy.data.lights.new(n,typ);ob=bpy.data.objects.new(n,ll);s.collection.objects.link(ob);ob.location=src;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();ll.energy=pow;ll.color=col
 if typ=='SUN':ll.angle=w
 else:ll.shape='RECTANGLE';ll.size=w;ll.size_y=h
 return ob
L=[light('soft broad key',(-.08,.10,.16),(0,0,0),.34,.14,.105,(1,.97,.90)),light('cool long edge',(.091,-.06,.075),(0,0,0),.11,.017,.093,(.88,.94,1)),light('warm rear field',(.066,.105,.128),(0,0,0),.073,.063,.068,(1,.94,.87))]
S=[light('narrow grazing line',(-.085,.042,.031),(.004,-.001,.0012),2.,.012,0,(1,.967,.91),'SUN'),light('soft fill',(.052,-.076,.087),(0,0,0),.20,.08,0,(.89,.95,1),'SUN')]
def mode(graze):
 for k in L:k.hide_render=graze
 for k in S:k.hide_render=not graze
 bg.inputs[1].default_value=.14 if graze else .33;floor.hide_render=graze;s.cycles.samples=216 if graze else 144;s.cycles.adaptive_threshold=.0029 if graze else .009
ledger=json.loads((out/'render-ledger.json').read_text()) if (out/'render-ledger.json').exists() else {}
def shot(name,caption):
 if selection and name not in selection:return
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);ledger[name]={'sha256':H(out/(name+'.png')),'meaning':caption,'graphical_source':'Blender CPU Cycles of actual Godot-returned meshes and original imported maps. Not a Godot device frame.','render_samples_max':s.cycles.samples,'seed':s.cycles.seed,'actual_ortho_width_m':ca.ortho_scale,'camera_world':list(camobj.location),'camera_quaternion':list(camobj.rotation_euler.to_quaternion()),'world_strength':bg.inputs[1].default_value,'lights':[q.name for q in L+S if not q.hide_render],'native_meshes_visible':{k:next(j['stream_sha256'] for j in ncheck['test_geometry'] if j['path']==k) for k,o in objects.items() if not o.hide_render},'pbr_sha256':{k:H(v) for k,v in maps.items()},'engine_data_sha256':H(native/'native-receipt.json')};(out/'render-ledger.json').write_text(json.dumps(ledger,indent=2)+'\n')
stage('coupon','sphere');objects['coupon'].location.x=-.017;objects['sphere'].location=(.043,.006,.013-.00534);mode(False);cam((.091,-.132,.117),(-.002,0,-.0009),.142,(720,460))
shot('01-actual-case-and-material-sphere','Actual completely backed non-functional moulded test fascia, original quiet ivory draw-grain and native 26mm sphere.')
mode(True);stage('coupon');cam((.087,-.043,.033),(.003,-.0005,.0011),.026,(672,420))
shot('02-grazing-original','Same 26mm field from a low viewing angle at real width and restrained satin response.')
objects['coupon'].data.materials[0]=flatfilm;shot('03-identical-smooth-wrong','Exact same geometry, original pigment, camera/lighting; local normal removed and roughness replaced by median. No plastic vs metal deception.')
stage('cross-axis');shot('04-identical-cross-axis','Direction-only companion: real cross-axis native UV on exactly identical original native position, index and normal streams; same camera, pigment and lighting. Raw engine reimport packed normals separately differ by only the measured tolerance.')
stage('coupon');cam((-.040,-.080,.029),(-.020,.017,.0008),.037,(640,420));shot('05-return-and-recess','Actual rounded return, under-edge junction and shaped near-top; same quiet intact material.')
stage('flat');mode(False);floor.hide_render=True;cam((.025,-.041,.233),(0,0,0),.149,(624,508));shot('06-two-tile-sheet','Real 128mm x 96mm passive native flat, material repeats twice along each edge without invented scuffs.')
stage('sphere');floor.hide_render=True;cam((.064,-.097,.087),(0,0,0),.036,(520,460));bg.inputs[1].default_value=.09
for q in L:q.data.energy*=.25
shot('07-low-light-sphere','Exact native calibrated 26mm sphere under lower light and original intact pigment.')
