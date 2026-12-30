"""Original fictional Glenwick rectangular dual-bank decorative street drain grille and actual cut existing sidewalk receiver. Static art only. Exact existing stock and shared PBR bodies reused, not repackaged."""
from pathlib import Path
import sys,json,struct,hashlib,math,os
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
r,foundation,zinc,rr=map(Path,sys.argv[sys.argv.index('--')+1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prev=json.loads((rr/'source/shared-dependency-register.json').read_text());zp=json.loads((zinc/'source/shared-dependencies.json').read_text());metaltex=zinc/'source/textures';stock={k:v for k,v in prev['retained_original_stock_capsule']['actual_stock_game_members'].items()if 'D-SIDEWALK-001' in k};assert len(stock)==2
for name,pin in stock.items():assert sha(foundation/name)==pin['sha256']
# Godot native X across path, Y up, -Z advance; Blender X,+Y plan,-Z world transforms below. All dimensions fictitious game scenery metres.
CX=1.1;CY=1.;OLD_WIDTH=1.8;OLD_LENGTH=4.;HW=.58;HL=.24;BOX=(CX-HW,CX+HW,CY-HL,CY+HL);RIM_HW=.578;RIM_HL=.238;INNER_HW=.541;INNER_HL=.201;GRADE=.1;SEAT=.055;FLOOR=-.025
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.;imagepins={};mats={}
def material(name,kind):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF');nodes=nt.nodes;links=nt.links;outs={}
 ismetal=kind=='Zinc';rate=None if ismetal else 1/1.4
 if rate:
  pos=nodes.new('ShaderNodeNewGeometry');v=nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(rate,)*3;links.new(pos.outputs['Position'],v.inputs[0])
 for channel in ['BaseColor','NormalGL','Roughness','AO']+(['Metallic']if ismetal else[]):
  fname=('TEX_URB_Zinc_Weathered_001_' if ismetal else 'TEX_URB_Concrete_Cast_001_')+channel+'.png';p=(metaltex if ismetal else foundation/'textures')/fname;pin=(zp['shared_zinc_maps']if ismetal else prev['shared_photographic_texture_bodies'])[fname];assert sha(p)==pin['sha256'];target=r/'source/textures'/fname;target.parent.mkdir(parents=True,exist_ok=True)
  if not target.exists():os.link(p,target)
  assert sha(target)==pin['sha256'];im=bpy.data.images.load(str(target.resolve()),check_existing=True);im.colorspace_settings.name='sRGB'if channel=='BaseColor'else'Non-Color';im.filepath_raw='//textures/'+fname;im.use_fake_user=True;imagepins[fname]=pin['sha256'];tx=nodes.new('ShaderNodeTexImage');tx.image=im;tx.extension='REPEAT';tx.label='Exact registered '+channel;outs[channel]=tx.outputs['Color']
  if rate:tx.projection='BOX';tx.projection_blend=.15;links.new(v.outputs[0],tx.inputs['Vector'])
 c=outs['BaseColor']
 if kind=='Joint':mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(.76,.70,.64,1.);links.new(c,mix.inputs[1]);c=mix.outputs[0]
 links.new(c,b.inputs['Base Color']);normal=nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=1. if ismetal else .65;links.new(outs['NormalGL'],normal.inputs['Color']);links.new(normal.outputs['Normal'],b.inputs['Normal']);links.new(outs['Roughness'],b.inputs['Roughness']);
 if ismetal:links.new(outs['Metallic'],b.inputs['Metallic'])
 return m
for name,kind in [('CastSlab','Cast'),('WalkJoint','Joint'),('GrilleZinc','Zinc')]:mats[name]=material(name,kind)
def read(path):
 b=path.read_bytes();size=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+size]);raw=b[size+28:]
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d).copy()
 return [({k:ac(i)for k,i in q['attributes'].items()},ac(q['indices']).reshape(-1,3).astype(int))for q in j['meshes'][0]['primitives']]
def bl(v):v=v[:,[0,2,1]].astype(float);v[:,1]*=-1;return v
def mesh_obj(name,v,f,mat,col):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(mats[mat]);return o
def active(o):bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def manifold(o,weld=False):
 b=bmesh.new();b.from_mesh(o.data)
 if weld:bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.0000007)
 bmesh.ops.recalc_face_normals(b,faces=list(b.faces));bad=[e for e in b.edges if not e.is_manifold];assert not bad,(o.name,len(bad),len(b.edges));bmesh.ops.triangulate(b,faces=list(b.faces));b.to_mesh(o.data);b.free();o.data.update();return len(o.data.polygons)
def planar_uv(o,rate=1):
 m=o.data
 while len(m.uv_layers):m.uv_layers.remove(m.uv_layers[0])
 old=m.uv_layers.new(name='Native material UV0');
 for f in m.polygons:
  t=f.normal;axis=max(range(3),key=lambda i:abs(t[i]));idx=[i for i in range(3)if i!=axis]
  for k in f.loop_indices:
   p=m.vertices[m.loops[k].vertex_index].co;old.data[k].uv=(p[idx[0]]*rate,p[idx[1]]*rate)
def lightmap(o):
 m=o.data;m.uv_layers.new(name='Metric lightmap UV2');m.uv_layers.active_index=1;active(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.003,area_weight=.2,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT');m.uv_layers.active_index=0

def cut_stock(attrs,faces,role,col):
 v=bl(attrs['POSITION']);no=bl(attrs['NORMAL']);uv=attrs['TEXCOORD_0'].astype(float);uv[:,1]=1-uv[:,1];o=mesh_obj(role,v.tolist(),faces.tolist(),role,col);o0=manifold(o,True)
 # Actual stock solid receiver cut. Boolean operand intersects both real imported stock material solids, never a painted opening.
 bpy.ops.mesh.primitive_cube_add(size=1,location=(CX,CY,.03));operand=bpy.context.object;operand.name='Exact temporary cavity cutter';operand.dimensions=(2*HW,2*HL,.40);active(operand);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);active(o);mod=o.modifiers.new('True stock cavity cut','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=operand;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(operand,do_unlink=True);cnt=manifold(o,True)
 # Use one centroid-selected real source triangle chart per output face rather than equivocating between adjacent face charts at edge vertices; actual interpolated original normal/UV; newly created interior cut plane loops receive proper actual flat normal/UV.
 tree=BVHTree.FromPolygons([Vector(p)for p in v],[tuple(f)for f in faces],all_triangles=True)
 while len(o.data.uv_layers):o.data.uv_layers.remove(o.data.uv_layers[0])
 layer=o.data.uv_layers.new(name='Actual original surface UV0');norm=[];newfaces=0;source_distance=[];physical_local_charts=0
 for poly in o.data.polygons:
  coords=np.array([o.data.vertices[i].co[:]for i in poly.vertices]);cent=Vector(coords.mean(0));hit=tree.find_nearest(cent);is_cut=bool(hit[3]>.000002 and (np.ptp(coords[:,0])<.000002 or np.ptp(coords[:,1])<.000002) and (abs(coords[:,0].mean()-BOX[0])<.000002 or abs(coords[:,0].mean()-BOX[1])<.000002 or abs(coords[:,1].mean()-BOX[2])<.000002 or abs(coords[:,1].mean()-BOX[3])<.000002));newfaces+=int(is_cut);poly.use_smooth=True
  for li in poly.loop_indices:
   q=Vector(o.data.vertices[o.data.loops[li].vertex_index].co)
   if is_cut:
    norm.append(tuple(poly.normal));idx=1 if abs(poly.normal.x)>.5 else 0;layer.data[li].uv=(q[idx]/1.4,q.z/1.4);continue
   nearest,_,_,dist=tree.find_nearest(q);index=faces[hit[2]];a,b,c=v[index];w=np.asarray(q)-np.asarray(a);u=b-a;z=c-a;vv=np.column_stack((u,z));bc=np.linalg.lstsq(vv,np.asarray(w),rcond=None)[0];weights=np.array([1-bc.sum(),bc[0],bc[1]]);normal=weights@no[index];normal/=max(np.linalg.norm(normal),1.e-15);norm.append(tuple(normal));layer.data[li].uv=weights@uv[index];source_distance.append(float(dist))
 # A Boolean may leave extremely small physical sliver faces where even the correct original source chart collapses in float export. For only those actual faces, use their true metric local planar basis, preserving original world-triplanar PBR and geometry. Record actual count.
 for poly in o.data.polygons:
  li=list(poly.loop_indices);q=np.array([layer.data[i].uv[:]for i in li]);du=q[1]-q[0];dv=q[2]-q[0]
  if abs(du[0]*dv[1]-du[1]*dv[0])>1.e-9:continue
  coords=np.array([o.data.vertices[o.data.loops[k].vertex_index].co[:]for k in li]);pairs=[(0,1),(1,2),(2,0)];i,j=max(pairs,key=lambda k:np.linalg.norm(coords[k[1]]-coords[k[0]]));direction=coords[j]-coords[i];direction/=np.linalg.norm(direction);u=np.cross(np.asarray(poly.normal),direction);u/=np.linalg.norm(u);delta=coords-coords[i];local=np.column_stack((delta@u/1.4,.3+delta@direction/1.4));
  for k,xy in zip(li,local):layer.data[k].uv=xy
  physical_local_charts+=1
 # Preserve real existing normals outside the new cavity. Exact cut surfaces have flat physical normals.
 o.data.normals_split_custom_set(norm);lightmap(o);o.data.calc_loop_triangles();return o,{'actual_original_triangles':int(len(faces)),'actual_pre_cut_welded_triangles':o0,'actual_cut_receiver_triangles':cnt,'actual_new_cut_side_triangles':newfaces,'actual_only_tiny_physical_local_UV_chart_repairs':physical_local_charts,'actual_max_untouched_loop_registration_m':max(source_distance) if source_distance else None}
def rectloop(hw,hl,y):return [(CX+x*hw,CY+z*hl,y)for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def ring(name,loops,mat,col,close=True):
 v=[p for hw,hl,y in loops for p in rectloop(hw,hl,y)];f=[]
 for j in range(len(loops)-1):
  for i in range(4):f.append((j*4+i,j*4+(i+1)%4,(j+1)*4+(i+1)%4,(j+1)*4+i))
 if close:
  for i in range(4):f.append(((len(loops)-1)*4+i,(len(loops)-1)*4+(i+1)%4,(i+1)%4,i))
 else:f.extend([(len(loops)*4-4,len(loops)*4-3,len(loops)*4-2,len(loops)*4-1),(3,2,1,0)])
 o=mesh_obj(name,v,f,mat,col);manifold(o);planar_uv(o);return o

def box(name,center,size,bevel,segments,col):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=name;o.dimensions=size;active(o);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);mod=o.modifiers.new('Real rolled/beveled physical edges','BEVEL');mod.width=bevel;mod.segments=segments;mod.affect='EDGES';bpy.ops.object.modifier_apply(modifier=mod.name);bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(mats['GrilleZinc']);manifold(o);planar_uv(o);return o

def cap(name,x,z,tier,col):
 bpy.ops.mesh.primitive_cylinder_add(vertices=16 if tier=='Near'else 8,radius=.0085,depth=.004,location=(x,z,.099));o=bpy.context.object;o.name=name;active(o);mod=o.modifiers.new('Soft physical cap edge','BEVEL');mod.width=.0015;mod.segments=2 if tier=='Near'else 1;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(mats['GrilleZinc']);manifold(o);planar_uv(o);return o

def join(name,objs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;manifold(o);lightmap(o);return o
records={};slot=[]
for tier in ['Near','Far']:
 col=bpy.data.collections.new('Editable actual '+tier);sc.collection.children.link(col);s=read(foundation/('D-SIDEWALK-001-'+tier+'.glb'));parts=[];receipts={}
 for i,role in enumerate(['CastSlab','WalkJoint']):o,rec=cut_stock(*s[i],role,col);o.name='Receiver'+role;parts.append(o);receipts[role]=rec
 # physically closed cast pocket, real inside floor and sloping vertical interior walls. Top ring exact supporting seat, outer face touches actual cut stock boundary; no opaque sheet at grille grade.
 basin=ring('ClosedRecessPocket',[(HW,HL,-.03),(HW,HL,SEAT),(INNER_HW,INNER_HL,SEAT),(INNER_HW-.005,INNER_HL-.005,FLOOR)],'CastSlab',col,False);lightmap(basin);parts.append(basin)
 # Continuous formed frame with actual beveled outer and inner edges; precise seat underside at y=.055.
 rim=ring('ContinuousZincFrame',[(RIM_HW-.003,RIM_HL-.003,.1),(RIM_HW,RIM_HL,.097),(RIM_HW,RIM_HL,SEAT+.002),(RIM_HW-.002,RIM_HL-.002,SEAT),(INNER_HW,INNER_HL,SEAT),(INNER_HW,INNER_HL,.097),(INNER_HW+.002,INNER_HL+.002,.1)],'GrilleZinc',col,True)
 metal=[rim];seg=2 if tier=='Near'else 1;metal.append(box('Straight central spine',(CX,CY,.077),((INNER_HW+.001)*2,.038,.041),.002,seg,col));bars=[]
 # Staggered straight opposing banks, 12 distinct ribs each. Repeated open channels span actual scene geometry, not decorative painted slots.
 for bank,dy,phase in [(0,-.109,-.012),(1,.109,.012)]:
  xs=np.linspace(CX-.484,CX+.484,12)+phase
  for i,x in enumerate(xs):
   o=box(f'Straight rib {bank+1}.{i+1}',(float(x),CY+dy,.077),(.030,.186,.039),.002,seg,col);metal.append(o);bars.append({'bank':bank,'rib':i,'center_x':float(x),'center_blender_y':CY+dy})
  if tier=='Near':
   for i,(a,b) in enumerate(zip(xs,xs[1:])):slot.append({'bank':bank,'slot':i,'actual_probe_x':float((a+b)*.5),'actual_probe_z':float(-(CY+dy)),'rib_x':float(a),'rib_z':float(-(CY+dy))})
 for xp in [-.559,.559]:
  for yp in [-.219,.219]:metal.append(cap('Flush captured decorative cap',CX+xp,CY+yp,tier,col))
 met=join('GrilleZinc',metal);parts.append(met)
 for o in parts:
  assert len(o.data.uv_layers)==2,(o.name,len(o.data.uv_layers));o.data.calc_loop_triangles();o.data.calc_tangents(uvmap=o.data.uv_layers[0].name)
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];p=r/'production'/('Glenwick-'+tier+'.glb');bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_tangents=True,export_texcoords=True,export_normals=True)
 rec={'actual_receiver_cut_scope':receipts,'native_glb':{'sha256':sha(p),'bytes':p.stat().st_size},'source_roles':{o.name:len(o.data.loop_triangles) for o in parts},'actual_straight_bar_centers':bars,'original_stock_source_sha256':sha(foundation/('D-SIDEWALK-001-'+tier+'.glb'))};records[tier]=rec;print(tier,rec['source_roles'],rec['actual_receiver_cut_scope'],flush=True)
 if tier=='Far':
  for o in parts:o.hide_render=True;o.hide_set(True)
# exact source pins and actual editable data, no embedded repeated prior donor source photographs.
for im in bpy.data.images:
 if im.name in imagepins:im.filepath_raw='//textures/'+im.name;assert im.packed_file is None
f=r/'source/Glenwick-Editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f.resolve()),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(f.resolve()));checked={}
for name,h in imagepins.items():
 im=bpy.data.images[name];assert im.filepath_raw=='//textures/'+name;assert sha(r/'source/textures'/name)==h;im.reload();assert min(im.size)>0;checked[name]=h
for tier,record in records.items():
 c=bpy.data.collections['Editable actual '+tier];got={}
 for o in c.objects:
  if o.type=='MESH':o.data.calc_loop_triangles();assert len(o.data.uv_layers)==2 and len(o.data.materials)==1;got[o.name]=len(o.data.loop_triangles)
 assert got==record['source_roles'],(tier,got,record['source_roles'])
report={'asset_id':'D-GRATE-003','name':'Glenwick Transverse Service Grille','scope':'Original fictional urban two-bank straight staggered rectangular static grille, actual cut existing 1.8x4m shared sidewalk receiver. Not actual drainage engineering. No real performance/load/installation certification.','stock_receiver_outer_native_bounds_m':[[.2,-.03,-4.],[2.,.1007,0.]],'actual_cavity_native_rectangle_x_z_m':[[BOX[0],-BOX[3]],[BOX[1],-BOX[2]]],'actual_grade_m':GRADE,'actual_seat_m':SEAT,'actual_visible_floor_m':FLOOR,'actual_rim_extents_m':[RIM_HW,RIM_HL],'actual_open_slot_samples_and_rib_controls':slot,'native_tiers':records,'editable_source':{'sha256':sha(f),'bytes':f.stat().st_size,'reopened_exact_original_images':checked,'actual_editable_both_tiers_reopened':True},'original_source_bodies_referenced_not_duplicated':True}
(r/'production/Glenwick-physical-register.json').write_text(json.dumps(report,indent=2)+'\n');print('ACTUAL EDITABLE BLEND REOPEN',report['editable_source'],flush=True)
