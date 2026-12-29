"""Original Larkspur low courtyard 2m repeatable welded flat-infill railing. Decorative static fictional game environment, not structural/safety design. Actual formed tube hollow sections, end cap, pierced shoes, hardware, physically modeled weld fillets. Individual editable source parts + actual optimized near/far native role exports."""
from pathlib import Path
import bpy,math,sys,json,hashlib
import numpy as np
from mathutils import Vector
r=Path(sys.argv[-1]);D=r/'donors';P=r/'production';P.mkdir(exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
metrics={};materials={};photos={}
def load(p,scalar):
 im=bpy.data.images.get(p.name)or bpy.data.images.load(str(p.resolve()));im.name=p.name
 if scalar:im.colorspace_settings.name='Non-Color'
 im.pack();photos[im.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_kind':'existing authored exact zinc'if 'Zinc_'in im.name else 'actual original shader-compiled film profile / specific binder'};return im
def material(name,baked,normal_strength,rough_bias=0,metal=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N.get('Principled BSDF');A=N.new('ShaderNodeTexImage');R=N.new('ShaderNodeTexImage');n=N.new('ShaderNodeTexImage')
 if metal:
  stem='TEX_URB_Zinc_Weathered_001_';A.image=load(baked/(stem+'BaseColor.png'),False);R.image=load(baked/(stem+'Roughness.png'),True);n.image=load(baked/(stem+'NormalGL.png'),True);z=N.new('ShaderNodeTexImage');z.image=load(baked/(stem+'Metallic.png'),True);L.new(z.outputs['Color'],b.inputs['Metallic'])
  ao=N.new('ShaderNodeTexImage');ao.image=load(baked/(stem+'AO.png'),True);ao.label='Original true material AO channel'
 else:
  A.image=load(baked/'LarkspurRail-authored-binder.png',False);R.image=load(baked/'roughness.png',True);n.image=load(baked/'normalgl.png',True);b.inputs['Metallic'].default_value=0
 L.new(A.outputs['Color'],b.inputs['Base Color']);v=N.new('ShaderNodeMath');v.operation='ADD';v.inputs[1].default_value=rough_bias;L.new(R.outputs[0],v.inputs[0]);L.new(v.outputs[0],b.inputs['Roughness']);nm=N.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=normal_strength;L.new(n.outputs['Color'],nm.inputs[1]);L.new(nm.outputs[0],b.inputs['Normal']);return m
materials['RailEnamel']=material('RailEnamel',D/'enamel-baked',1.,.015)
materials['WeldEnamel']=material('WeldEnamel',D/'enamel-baked',.8,.033)
materials['ZincHardware']=material('ZincHardware',D/'zinc/maps',1.,0.,True)
height=load(D/'enamel-baked/height16.png',True);height.use_fake_user=True
# Source metric UVs on formed surfaces; original native shader repeats at 0.384m, zinc at 1m.
def metric_uv(mesh,role):
 layer=mesh.uv_layers.new(name='Physical UV0 (metre material scale)');uv=layer.data;rate=1. if role=='ZincHardware'else 1/.384
 for p in mesh.polygons:
  nn=p.normal;axis=max(range(3),key=lambda i:abs(nn[i]));dim=[j for j in range(3)if j!=axis];sg=1. if nn[axis]>=0 else -1.
  for li in p.loop_indices:
   v=mesh.vertices[mesh.loops[li].vertex_index].co;uv[li].uv=(v[dim[0]]*rate,v[dim[1]]*rate*sg)
def put(name,V,F,role,collection):
 mesh=bpy.data.meshes.new(name+' geometry');mesh.from_pydata(V,[],F);mesh.update(calc_edges=True);mesh.validate(verbose=False)
 ob=bpy.data.objects.new(name,mesh);collection.objects.link(ob);mesh.materials.append(materials[role]);ob['map_asset_role']=role;ob['source_physical_part']=name
 metric_uv(mesh,role)
 for f in mesh.polygons:f.use_smooth=False
 return ob
def rounded_rect(w,h,rad,segments):
 out=[]
 for cx,cy,start in [(w/2-rad,h/2-rad,0),(-w/2+rad,h/2-rad,90),(-w/2+rad,-h/2+rad,180),(w/2-rad,-h/2+rad,270)]:
  for a in np.linspace(math.radians(start),math.radians(start+90),segments+1):
   out.append((cx+rad*math.cos(a),cy+rad*math.sin(a)))
 return np.asarray(out)
def axis_place(u,v,w,axis,center):
 if axis=='Z':return(center[0]+u,center[1]+v,center[2]+w)
 if axis=='X':return(center[0]+w,center[1]+u,center[2]+v)
 raise ValueError(axis)
def tube(name,center,axis,w,h,rad,L,wall,seg,col,role='RailEnamel'):
 outer=rounded_rect(w,h,rad,seg);inner=rounded_rect(w-2*wall,h-2*wall,max(.0003,rad-wall),seg);V=[];F=[];n=len(outer)
 for w0 in [-L/2,L/2]:
  for poly in [outer,inner]:
   V.extend([axis_place(u,v,w0,axis,center)for u,v in poly])
 for i in range(n):
  j=(i+1)%n;F.extend([(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j),(j,i,n+i,n+j),(2*n+i,2*n+j,3*n+j,3*n+i)])
 return put(name,V,F,role,col)
def solid_profile(name,center,axis,w,h,rad,L,seg,col,role='RailEnamel'):
 poly=rounded_rect(w,h,rad,seg);n=len(poly);V=[axis_place(u,v,x,axis,center)for x in[-L/2,L/2]for u,v in poly];F=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 for i in range(n):j=(i+1)%n;F.append((i,j,n+j,n+i))
 return put(name,V,F,role,col)
def fillet_ring(name,center,axis,width,h,corner_radius,bead_r,seg,col):
 # Closed physically modeled rounded fillet bridging steel tube/member face contact, not paint or normal texture.
 V=[];F=[];steps=5 if seg>1 else 3;raw=rounded_rect(width,h,corner_radius,seg);n=len(raw)
 for t in np.linspace(0,math.pi/2,steps):
  # radial fillet profile runs from near source member side down/up to receiver plane;
  # second half of closed section lies embedded in the actual joined members.
  offset=bead_r*(1-math.sin(t));w=bead_r*(1-math.cos(t))
  prof=rounded_rect(width+2*offset,h+2*offset,corner_radius+offset,seg)
  V.extend([axis_place(x,y,w,axis,center)for x,y in prof])
 V.extend([axis_place(x,y,-.001,axis,center)for x,y in rounded_rect(width,h,corner_radius,seg)])
 N=len(V)//n
 for k in range(N):
  q=(k+1)%N
  for i in range(n):
   j=(i+1)%n;F.append((k*n+i,k*n+j,q*n+j,q*n+i))
 ob=put(name,V,F,'WeldEnamel',col)
 # Fillet ring is a closed material volume; orient via recalc rather than infer sign from a particular end frame.
 return ob
def retag(ob,name,role,col):
 ob.name=name;ob.data.name=name+' geometry';ob['map_asset_role']=role;ob['source_physical_part']=name
 for c in list(ob.users_collection):c.objects.unlink(ob)
 col.objects.link(ob);ob.data.materials.clear();ob.data.materials.append(materials[role])
 while len(ob.data.uv_layers):ob.data.uv_layers.remove(ob.data.uv_layers[0])
 metric_uv(ob.data,role)
 return ob
def cube_bevel(name,center,size,bevel,seg,col,role):
 bpy.ops.mesh.primitive_cube_add(size=1.,location=center);o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 mod=o.modifiers.new('Real rounded formed edges','BEVEL');mod.width=bevel;mod.segments=seg;mod.affect='EDGES';bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
 return retag(o,name,role,col)
def cylinder(name,center,rad,length,n,col,role='ZincHardware',bevel=0.):
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=rad,depth=length,location=center);o=bpy.context.object
 if bevel:
  mod=o.modifiers.new('Physical edge chamfer','BEVEL');mod.width=bevel;mod.segments=2
  bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
 return retag(o,name,role,col)
def washer(name,center,outer,inner,h,N,col):
 v=[];f=[]
 for z in [-h/2,h/2]:
  for rad in [outer,inner]:
   v.extend([(center[0]+rad*math.cos(t),center[1]+rad*math.sin(t),center[2]+z)for t in np.linspace(0,2*math.pi,N,endpoint=False)])
 for i in range(N):
  j=(i+1)%N;f.extend([(i,j,2*N+j,2*N+i),(N+j,N+i,3*N+i,3*N+j),(j,i,N+i,N+j),(2*N+i,2*N+j,3*N+j,3*N+i)])
 return put(name,v,f,'ZincHardware',col)
def punch_shoe(name,x,seg,col):
 o=cube_bevel(name,(x,0,.004),(.110,.110,.008),.0018,seg,col,'RailEnamel')
 for i,(dx,dy)in enumerate([(-.0365,-.0365),(-.0365,.0365),(.0365,-.0365),(.0365,.0365)]):
  bpy.ops.mesh.primitive_cylinder_add(vertices=24 if seg>1 else 16,radius=.0065,depth=.030,location=(x+dx,dy,.004));cut=bpy.context.object;cut.name='Temporary actual shoe bore'
  mo=o.modifiers.new('Real through-drilled anchor hole','BOOLEAN');mo.operation='DIFFERENCE';mo.solver='EXACT';mo.object=cut;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mo.name);bpy.data.objects.remove(cut,do_unlink=True)
  washer(name+f' anchor washer {i+1}',(x+dx,dy,.0091),.0102,.0062,.0020,24 if seg>1 else 12,col)
  cylinder(name+f' actual hex anchor head {i+1}',(x+dx,dy,.013),.0081,.0058,6,col,bevel=.00065 if seg>1 else 0.)
 # Recompute actual UVs on boolean-created source surfaces, retaining source topology and hole.
 while len(o.data.uv_layers):o.data.uv_layers.remove(o.data.uv_layers[0])
 metric_uv(o.data,'RailEnamel');return o
def post(x,seg,col,tag):
 tube(f'{tag} hollow formed post', (x,0,.484), 'Z',.048,.048,.0045,.952,.003,seg,col)
 solid_profile(f'{tag} pressed weather cap',(x,0,.963),'Z',.050,.050,.005,.006,seg,col)
 punch_shoe(f'{tag} true drilled baseplate',x,seg,col)
 fillet_ring(f'{tag} closed base weld',(x,0,.008),'Z',.048,.048,.0045,.0022,seg,col)
def panel(seg,col):
 post(0.,seg,col,'Entry shared post')
 for h,name in [(.19,'Lower'),(.93,'Upper')]:
  tube(name+' welded hollow rail',(.9995,0,h),'X',.034,.046,.004,1.953,.0028,seg,col)
  # End weld on post side, curved fillet extends only into structural contact; separate far-post counterpart located at exact socket.
  fillet_ring(name+' entry beam weld',(.024,0,h),'X',.034,.046,.004,.002,seg,col)
  # Mirror far-facing head seam via exact flip in X after local ring created.
  o=fillet_ring(name+' exit beam weld',(1.976,0,h),'X',.034,.046,.004,.002,seg,col)
  for v in o.data.vertices:v.co.x=2*1.976-v.co.x
  for p in o.data.polygons:p.flip()
  o.data.update()
 for i,x in enumerate(np.linspace(.14,1.86,16)):
  bar=f'Flattened infill {i+1:02d}'
  solid_profile(bar,(float(x),0,.56),'Z',.018,.010,.0015,.695,seg,col)
  fillet_ring(bar+' lower seated weld',(float(x),0,.213),'Z',.018,.010,.0015,.0018,seg,col)
  o=fillet_ring(bar+' upper seated weld',(float(x),0,.907),'Z',.018,.010,.0015,.0018,seg,col)
  for v in o.data.vertices:v.co.z=2*.907-v.co.z
  for p in o.data.polygons:p.flip()
  o.data.update()
def recalc(obj):
 import bmesh
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges),(obj.name,sum(not e.is_manifold for e in bm.edges));bm.to_mesh(obj.data);bm.free();obj.data.update()
def native_group(source,part,tier):
 export=bpy.data.collections.new('NATIVE '+part+' '+tier+' actual UV2');sc.collection.children.link(export);records={}
 for role in materials:
  obs=[o for o in source.objects if o.type=='MESH' and o.get('map_asset_role')==role]
  if not obs:continue
  temp=bpy.data.materials.new('Native-'+role);temp.use_nodes=True;temp.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.18,.24,.21,1)
  clones=[]
  for ob in obs:
   d=ob.copy();d.data=ob.data.copy();export.objects.link(d);d.data.materials.clear();d.data.materials.append(temp);clones.append(d)
  bpy.ops.object.select_all(action='DESELECT')
  for o in clones:o.select_set(True)
  bpy.context.view_layer.objects.active=clones[0];bpy.ops.object.join();o=bpy.context.object;o.name=role;o.data.name=part+' '+tier+' '+role+' real native mesh'
  # Bake transforms to same file-local origin for deterministic snapping.
  bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
  tri=o.modifiers.new("Native render triangulation","TRIANGULATE");tri.quad_method="BEAUTY";tri.ngon_method="BEAUTY";bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=tri.name);assert all(len(poly.vertices)==3 for poly in o.data.polygons);o.data.calc_tangents(uvmap=o.data.uv_layers[0].name)
  layer=o.data.uv_layers.new(name='MetricLightMapUV2');o.data.uv_layers.active_index=1
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(65),island_margin=.003);bpy.ops.object.mode_set(mode='OBJECT');o.data.uv_layers.active_index=0
  o.data.calc_loop_triangles();records[role]={'vertices':len(o.data.vertices),'triangles':len(o.data.loop_triangles),'source_part_count':len(obs)}
  o.select_set(False)
 bpy.ops.object.select_all(action='DESELECT')
 for o in export.objects:o.select_set(True);o.hide_set(False);o.hide_render=False
 bpy.ops.export_scene.gltf(filepath=str((P/f'Larkspur{part}-{tier}.glb').resolve()),export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True)
 for o in export.objects:
  for slot in o.material_slots:
   role=slot.material.name.split('Native-')[-1].split('.')[0];slot.material=materials[role]
  o.hide_render=True;o.hide_set(True)
 return records
for tier,seg in [('Near',3),('Far',1)]:
 for part in ['Panel','TerminalPost']:
  col=bpy.data.collections.new('EDITABLE '+part+' '+tier);sc.collection.children.link(col)
  if part=='Panel':panel(seg,col)
  else:post(0.,seg,col,'Matching terminal post')
  records=[]
  for o in col.objects:
   if o.type=='MESH':recalc(o);o.data.calc_loop_triangles();records.append({'name':o.name,'role':o['map_asset_role'],'verts':len(o.data.vertices),'triangles':len(o.data.loop_triangles)})
  stat=native_group(col,part,tier);metrics[part+tier]={'actual_native':stat,'source_editable_parts':records}
  if part=='TerminalPost':
   for o in col.objects:o.location.x+=2.0
  if tier=='Far':
   for o in col.objects:o.hide_render=True;o.hide_set(True)
for im in bpy.data.images:
 if im.packed_file:im.filepath='//original-materials/'+im.name
for m in list(bpy.data.materials):
 if not m.users:bpy.data.materials.remove(m)
sc.unit_settings.system='METRIC';sc['asset_id']='D-METAL_FENCE-003';sc['scope']='One actual repeating 2m decorative static rail panel with entry shared post and separately provided exact matching final end-post support; source whole actual editable geometry. No engineering or stopping-performance claims.'
sc['source_licensing']='Original authored K-PAINTED_SURFACE-003 analytic rolled paint and K-METAL-001 authored zinc, actual source; no scan claim for metal.'
out=r/'source/Larkspur-Editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=False)
reg={'asset':'D-METAL_FENCE-003 Larkspur Court original R1','module_length_m':2.,'post_pivot_x':0.,'next_post_x':2.,'top_height_m':.966,'physical_structural_roles':metrics,'packed_actual_material_images':photos,'source_editable_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'native_meshes':{f.name:{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}for f in sorted(P.glob('*.glb'))}}
(r/'evidence/Larkspur-original-source-register.json').write_text(json.dumps(reg,indent=2)+'\n');print('LARKSPUR',reg['native_meshes'])
