"""Blender CPU plates and camera-axis opaque depth for the optional Neris R2 diagnostic.
Invocation: blender -b --factory-startup -t 3 -P this.py -- STUDYDIR CONCRETE_TEXTURES ASPHALT_TEXTURES"""
import bpy,numpy as np,sys,math,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d,con,asp=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:]);q=json.loads((d/'native-source-receiver.json').read_text());h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();G=lambda a:Vector((a[0],-a[2],a[1]))
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=84;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=32;s.cycles.adaptive_threshold=.012;s.cycles.seed=988;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=3;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='32';s.view_settings.view_transform='Standard';W,H=560,360;s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Neutral open shaded inspection');s.world.use_nodes=True;wn=s.world.node_tree.nodes['Background'];wn.inputs[0].default_value=(.49,.60,.69,1);wn.inputs[1].default_value=.50
lamp=bpy.data.lights.new('Original warm exterior','SUN');lamp.energy=1.55;lamp.angle=.05;lamp.color=(1.,.93,.77);ob=bpy.data.objects.new('Original angle approximated in physical CPU light rig',lamp);s.collection.objects.link(ob);light_from=Vector((-.62,-.56,.55)).normalized();ob.rotation_euler=(-light_from).to_track_quat('-Z','Y').to_euler()
used={}
def mat(label):
 m=bpy.data.materials.new(label);m.use_nodes=True;return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def stack(path,pref,keys,title):
 m,n,l,b=mat(title)
 for nom,suf in zip(['rgb','normal','roughness','ao'],keys):
  p=path/(pref+suf+'.png');used[p.name]=h(p);tap=n.new('ShaderNodeTexImage');im=bpy.data.images.load(str(p),check_existing=True);im.colorspace_settings.name='sRGB'if nom=='rgb'else'Non-Color';tap.image=im
  if nom=='rgb':l.new(tap.outputs['Color'],b.inputs['Base Color'])
  elif nom=='normal':
   o=n.new('ShaderNodeNormalMap');o.inputs['Strength'].default_value=1.;l.new(tap.outputs['Color'],o.inputs['Color']);l.new(o.outputs['Normal'],b.inputs['Normal'])
  elif nom=='roughness':l.new(tap.outputs['Color'],b.inputs['Roughness'])
  # AO map retained/pinned, no duplicate AO multiplication on ray-traced receiver.
 return m
cn=stack(con,'TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness','AO'],'Original source Concrete040')
ad=stack(asp,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness','AmbientOcclusion'],'Original source Asphalt033')
water,n,l,b=mat('Existing transparent test film');b.inputs['Base Color'].default_value=(.57,.65,.62,1);b.inputs['Roughness'].default_value=.095;b.inputs['Specular IOR Level'].default_value=.56;b.inputs['Alpha'].default_value=.36
vv=[];tt=[]
def mesh(key,material):
 row=q[key];offset=q['roof_pos'if key=='roof'else'ground_pos'];v=np.array(row['v'])+offset;nrm=np.array(row['n']);ix=np.array(row['ix']).reshape(-1,3);v3=[G(t)for t in v];faces=[]
 for ii in ix:
  a,b,c=ii;p=v[b]-v[a];rr=v[c]-v[a];faces.append((int(a),int(c),int(b))if np.dot(np.cross(p,rr),nrm[a]+nrm[b]+nrm[c])<0 else tuple(map(int,ii)))
 m=bpy.data.meshes.new(key);m.from_pydata(v3,[],faces);m.update();u=m.uv_layers.new(name='Godot source UV');uv=row['uv']
 for poly in m.polygons:
  poly.use_smooth=True
  for li in poly.loop_indices:
   a,b=uv[m.loops[li].vertex_index];u.data[li].uv=(a,1-b)
 m.normals_split_custom_set_from_vertices([G(x)for x in nrm]);o=bpy.data.objects.new(key,m);s.collection.objects.link(o);m.materials.append(material)
 if key!='wet':
  n0=len(vv);vv.extend(v3);tt.extend([tuple(i+n0 for i in z)for z in faces])
 else:o.visible_shadow=False
 return o
roo=mesh('roof',cn);bed=mesh('substrate',ad);film=mesh('wet',water);bvh=BVHTree.FromPolygons(vv,tt,all_triangles=True)
camdata=bpy.data.cameras.new('Original case inspection');cam=bpy.data.objects.new('Registered camera',camdata);s.collection.objects.link(cam);s.camera=cam;camdata.sensor_fit='HORIZONTAL';camdata.sensor_width=36;camdata.clip_start=.005;camdata.clip_end=40
j={'backplates':'Actual original A-ROOF-002 native near plus native detached WetPocket substrate/film arrays. Cycles CPU 84 max samples, neutral/warm studio approximating original fixture. No city/model props or native engine pixels. Opaque and visible-with-film backgrounds separately rendered. Opaque depth read with exact original metric BVH.', 'w':W,'h':H,'texture_sha256':used,'native_source_arrays_sha256':h(d/'native-source-receiver.json'),'views':{},'light_from_blender':list(light_from),'viewport_emulation':'Blender scene-linear diagnostic with standard sRGB display transfer; not a promise of exact Godot tone mapping, GI or shader recompile.'}
eye=(1.11,1.55,1.52);look=(eye[0],eye[1]-math.sin(.604),eye[2]-math.cos(.604))
visions={'source':((1.29,.968,.38),(1.11,1.05,.16),62.),'landing':((1.174,.118,.44),(1.11,.003,.16),49.),'player':(eye,look,36*.5/((W/H)*math.tan(math.radians(49*.5))))}
for name,(eye,look,lens) in visions.items():
 cam.location=G(eye);cam.rotation_euler=(G(look)-cam.location).to_track_quat('-Z','Y').to_euler();camdata.lens=lens;bpy.context.view_layer.update();vm=cam.matrix_world.inverted();P=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=W,y=H);M=P@vm;camera=cam.location
 j['views'][name]={'eye':eye,'look':look,'lens_mm':lens,'view_blender':[list(x) for x in vm],'clip_blender':[list(x) for x in M],'projection':[list(x)for x in P]}
 local=cam.matrix_world.to_3x3();xaxis=local@Vector((1,0,0));yaxis=local@Vector((0,1,0));fw=local@Vector((0,0,-1));depth=np.zeros((H,W),np.float32)
 for y in range(H):
  row=fw+yaxis*((1-2*(y+.5)/H)/P[1][1])
  for x in range(W):
   ray=row+xaxis*((2*(x+.5)/W-1)/P[0][0]);hit=bvh.ray_cast(camera,ray.normalized(),40.)
   depth[y,x]=(hit[0]-camera).dot(fw)if hit[0] is not None else 40.
 np.save(d/(name+'-opaque-depth.npy'),depth)
 for state in (['opaque','wet'] if name!='source' else ['opaque']):
  film.hide_render=state=='opaque';p=d/(name+'-'+state+'.exr');s.render.filepath=str(p);bpy.ops.render.render(write_still=True);im=bpy.data.images.load(str(p),check_existing=False);a=np.empty(W*H*4,np.float32);im.pixels.foreach_get(a);arr=np.flipud(a.reshape(H,W,4))[:,:,:3].copy();np.save(d/(name+'-'+state+'.npy'),arr);bpy.data.images.remove(im)
 if name=='source':
  # Entire metric field of view is around the 1.06m-high eave; the substrate and film are outside the view.
  assert np.min(depth)>.13 and np.count_nonzero(depth<.8)>0;np.save(d/'source-wet.npy',np.load(d/'source-opaque.npy'))
 (d/'source-view-provenance.json').write_text(json.dumps(j,indent=2)+'\n')
