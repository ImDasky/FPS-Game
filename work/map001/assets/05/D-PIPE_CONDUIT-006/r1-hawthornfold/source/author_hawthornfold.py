"""Original nonfunctional decorative facade silhouette for the game; all ends solid and closed. Not utility engineering or a usable design. Builds exact near/far meshes in this asset's own directory."""
from pathlib import Path
import math,sys,hashlib,json,bpy,bmesh,numpy as np
from mathutils import Vector
r=Path(sys.argv[sys.argv.index('--')+1]).resolve();host=Path(sys.argv[sys.argv.index('--')+2]).resolve();p=r/'production';sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.0
# Shared localized purpose-authored visual material. This is the appearance of aged exterior coating, not a material engineering specification.
role_specs={'DecorativeCurve':(1.,1.,1.,.18,.85),'FormedJointAndEndEdges':(.91,.985,1.015,.34,.78),'MountingClipAndPads':(.81,.91,.96,.24,.92)}
mats={}
for name,(a,b,c,metal,rough) in role_specs.items():
 m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;bs=t.nodes['Principled BSDF'];bs.inputs['Metallic'].default_value=metal
 for role,target in [('Base','Base Color'),('Rough','Roughness'),('Normal','Normal')]:
  f='Hawthornfold_'+role+'.jpg';im=bpy.data.images.load(str(p/'finish'/f),check_existing=True);im.colorspace_settings.name='sRGB'if role=='Base'else'Non-Color';im.filepath_raw='//../production/finish/'+f;n=t.nodes.new('ShaderNodeTexImage');n.image=im;n.label=role;out=n.outputs[0]
  if role=='Base':v=t.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(a,b,c);t.links.new(out,v.inputs[0]);out=v.outputs[0]
  elif role=='Rough':v=t.nodes.new('ShaderNodeMath');v.operation='MULTIPLY';v.inputs[1].default_value=rough;t.links.new(out,v.inputs[0]);out=v.outputs[0]
  else:v=t.nodes.new('ShaderNodeNormalMap');v.inputs['Strength'].default_value=.8;t.links.new(out,v.inputs['Color']);out=v.outputs[0]
  t.links.new(out,bs.inputs[target])
 mats[name]=m
def setactive(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def mesh(name,vs,fs,mat,col,smooth=False):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),name;bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update();m.materials.append(mats[mat]);o=bpy.data.objects.new(name,m);col.objects.link(o)
 for f in m.polygons:f.use_smooth=smooth
 return o
def sweep(name,rings,mat,col,N,solid=True):
 # Each ring has a measured center, in-plane direction, visual silhouette radius and elliptical depth factor.
 v=[]
 for x,y,z,angle,rad,depth in rings:
  for i in range(N):
   a=2*math.pi*i/N;v.append((x+rad*math.sin(a)*(-math.sin(angle)),y+rad*depth*math.cos(a),z+rad*math.sin(a)*math.cos(angle)))
 f=[]
 for j in range(len(rings)-1):
  for i in range(N):f.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 if solid:f.extend([tuple(reversed(range(N))),tuple((len(rings)-1)*N+i for i in range(N))])
 else:
  for i in range(N):f.append(((len(rings)-1)*N+i,(len(rings)-1)*N+(i+1)%N,(i+1)%N,i))
 return mesh(name,v,f,mat,col,True)
def block(name,where,size,rad,seg,mat,col):
 bpy.ops.mesh.primitive_cube_add(size=1.,location=where);o=bpy.context.object;o.name=name;o.dimensions=size;setactive(o);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);a=o.modifiers.new('Physical formed edge','BEVEL');a.width=rad;a.segments=seg;bpy.ops.object.modifier_apply(modifier=a.name);bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(mats[mat]);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bmesh.ops.triangulate(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(o.data);bm.free();return o
def join(name,objs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;return o
def unwrap(o):
 m=o.data
 while len(m.uv_layers):m.uv_layers.remove(m.uv_layers[0])
 layer=m.uv_layers.new(name='Physical wall projection UV')
 for f in m.polygons:
  i=max(range(3),key=lambda j:abs(f.normal[j]))
  for k in f.loop_indices:
   v=m.vertices[m.loops[k].vertex_index].co
   if i==1:uv=((v.x+.71)/1.24,(v.z+.105)/.42)
   elif i==0:uv=((v.y+.135)/.23,(v.z+.105)/.42)
   else:uv=((v.x+.71)/1.24,(v.y+.135)/.17)
   layer.data[k].uv=uv
 # True small side-face UV chart fallback only where a projected geometric face would collapse.
 for f in m.polygons:
  q=np.asarray([layer.data[k].uv[:]for k in f.loop_indices]);a=q[1]-q[0];b=q[2]-q[0]
  if abs(a[0]*b[1]-a[1]*b[0])>1e-10:continue
  ps=np.asarray([m.vertices[m.loops[k].vertex_index].co[:]for k in f.loop_indices]);e=ps[1]-ps[0];e/=np.linalg.norm(e);u=np.cross(np.asarray(f.normal),e);xy=np.column_stack(((ps-ps[0])@e,(ps-ps[0])@u))
  for k,z in zip(f.loop_indices,xy):layer.data[k].uv=z
 m.uv_layers.new(name='Packed lightmap UV2');m.uv_layers.active_index=1;setactive(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(65),island_margin=.003,area_weight=.2,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT');m.uv_layers.active_index=0;m.calc_loop_triangles();m.calc_tangents(uvmap=m.uv_layers[0].name)
cent=-.064;path_x_end=.245;turn_rad=.165;endx=path_x_end+turn_rad
mount_points=[-.47,.055];wall_place=(2.,2.61,.25073);roles={};tier_data={}
for tier,N,kseg in [('Near',32,26),('Far',12,10)]:
 col=bpy.data.collections.new(tier+' production');sc.collection.children.link(col);body=[]
 # The elbow is part of the contiguous sealed decorative sculpture; both ends have visible rounded closure geometry.
 rings=[(-.662,cent,0,0,.033,.80),(-.657,cent,0,0,.037,.80),(-.647,cent,0,0,.040,.80),(-.615,cent,0,0,.041,.80),(-.27,cent,0,0,.0406,.80),(.08,cent,0,0,.0401,.80),(path_x_end,cent,0,0,.041,.80)]
 for i in range(1,kseg+1):
  a=math.pi/2*i/kseg;r0=.0406+.0005*math.sin(a*3);rings.append((path_x_end+turn_rad*math.sin(a),cent,turn_rad*(1-math.cos(a)),a,r0,.80))
 rings.extend([(endx,cent,.204,math.pi/2,.0405,.80),(endx,cent,.231,math.pi/2,.0398,.80),(endx,cent,.236,math.pi/2,.0360,.80),(endx,cent,.240,math.pi/2,.032,.80)])
 body=sweep('DecorativeCurve',rings,'DecorativeCurve',col,N)
 accents=[]
 for ix,verts in enumerate([(-.65,-.621),(.184,.215)]):
  s,e=verts;r2=.0439
  rr=[(s,cent,0,0,.0410,.80),(s+.003,cent,0,0,r2,.80),(e-.003,cent,0,0,r2,.80),(e,cent,0,0,.0410,.80)]
  # Independent closed relief collar: annular visual trim adjacent to the casing only; no interior/functional connector.
  rr.extend([(e,cent,0,0,.0405,.80),(s,cent,0,0,.0405,.80)])
  accents.append(sweep('Decorative formed return '+str(ix),rr,'FormedJointAndEndEdges',col,N,False))
 # A matching short formed rim at the inert upright termination.
 rr=[(endx,cent,z,math.pi/2,rad,.80)for z,rad in [(.212,.041),(.216,.044),(.230,.044),(.233,.041),(.233,.0402),(.212,.0402)]]
 accents.append(sweep('Decorative perpendicular highlight ring',rr,'FormedJointAndEndEdges',col,N,False));bands=join('FormedJointAndEndEdges',accents)
 mount=[]
 for i,x in enumerate(mount_points):
  # Rounded solid wall art pad with rear exactly the original facade datum; protruding folded saddle terminates into closed decorative lower trim. Geometry reads as seating, not engineering.
  mount.append(block('Rounded rear art plate '+str(i),(x,-.009,0),(.053,.018,.107),.004,2 if tier=='Near'else 1,'MountingClipAndPads',col))
  mount.append(block('Shallow integral shaped web '+str(i),(x,-.025,0),(.031,.016,.053),.0034,2 if tier=='Near'else 1,'MountingClipAndPads',col))
  rings=[(x-.014,cent,0,0,.0418,.82),(x-.012,cent,0,0,.046,.82),(x+.012,cent,0,0,.046,.82),(x+.014,cent,0,0,.0418,.82),(x+.014,cent,0,0,.0400,.80),(x-.014,cent,0,0,.0400,.80)]
  mount.append(sweep('Actual folded band '+str(i),rings,'MountingClipAndPads',col,N,False))
 clips=join('MountingClipAndPads',mount);objs=[body,bands,clips]
 for o in objs:unwrap(o)
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];f=p/('Hawthornfold-'+tier+'.glb');bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_tangents=True,export_texcoords=True,export_normals=True)
 tier_data[tier]={'roles':{o.name:len(o.data.loop_triangles)for o in objs},'bytes':f.stat().st_size,'sha256':sha(f)}
 if tier=='Far':
  for o in objs:o.hide_set(True);o.hide_render=True
b=r/'source/Hawthornfold-Editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(b),relative_remap=False,compress=True);bpy.ops.wm.open_mainfile(filepath=str(b));actual={}
for im in bpy.data.images:
 if im.source=='FILE':
  pp=Path(bpy.path.abspath(im.filepath));assert not im.packed_file and pp.is_file();im.reload();assert min(im.size)>0;actual[pp.name]=sha(pp)
assert len(actual)==3
j={'asset_id':'D-PIPE_CONDUIT-006','name':'Hawthornfold Corner Sweep','receiver_native_position':wall_place,'visual_wall_datum_native_z':.25073,'original_native_collision_plane_z':.25,'mount_local_x':mount_points,'raster_source_shape':'Original authored visual coating and physically closed silhouette, not a utility device.','actual_tiers':tier_data,'role_specs':role_specs,'editable_source':{'sha256':sha(b),'bytes':b.stat().st_size,'fresh_open_maps':actual},'original_receiver_external':True}
(p/'Hawthornfold-physical-register.json').write_text(json.dumps(j,indent=2)+'\n');print('HAWTHORNFOLD',tier_data,actual,flush=True)
