extends "res://civic-fence-family-drafts/fence_family_mesh.gd"
## Two original inert fictional garden/courtyard screen artworks.
## Permanently fixed scene shapes, no mechanism, hinge, working lock, access/security or engineering.
enum GateForm { OPEN_SPLAYED_DECORATION, DOUBLE_ARCH_SCREEN }
@export var gate_form:GateForm=GateForm.OPEN_SPLAYED_DECORATION
var actual_post_stations:Array[float]=[]
var exact_native_compaction_records:Dictionary={}
func _gate_post(x:float,h:float,near:bool)->void:
 part("Actual static post shoe",Vector3(x,0,0),Vector3(x,.020,0),.112,.104,near)
 part("Sculpted static decorative upright",Vector3(x,.020,0),Vector3(x,h-.036,0),.058,.054,near)
 part("Physical static crown",Vector3(x,h-.036,0),Vector3(x,h,0),.066,.061,near)
func _curved(name:String,centers:Array[Vector3],radius:float,near:bool,closed:bool=false)->void:
 var n=12 if near else 8;var ring=[];var start=_ntri
 for i in range(centers.size()):
  var a=posmod(i-1,centers.size()) if closed else maxi(0,i-1)
  var b=(i+1)%centers.size() if closed else mini(i+1,centers.size()-1)
  var d=(centers[b]-centers[a]).normalized()
  var u=d.cross(Vector3.FORWARD).normalized()
  if u.length_squared()<.5:u=d.cross(Vector3.RIGHT).normalized()
  var v=d.cross(u).normalized();var rr=[]
  for j in range(n):rr.append(centers[i]+radius*(u*cos(TAU*j/n)+v*sin(TAU*j/n)))
  ring.append(rr)
 var steps=ring.size() if closed else ring.size()-1
 for i in range(steps):
  var inext=(i+1)%ring.size()
  for j in range(n):
   var k=(j+1)%n
   var uv0=Vector2(float(i)*.04,TAU*radius*j/n);var uv1=Vector2(float(i)*.04,TAU*radius*(j+1)/n)
   var uv2=Vector2(float(i+1)*.04,uv1.y);var uv3=Vector2(uv2.x,uv0.y)
   _face(ring[i][j],ring[i][k],ring[inext][k],uv0,uv1,uv2)
   _face(ring[i][j],ring[inext][k],ring[inext][j],uv0,uv2,uv3)
 if not closed:
  for j in range(n):
   var k=(j+1)%n
   var aa=TAU*j/n;var bb=TAU*k/n
   var uv_a=Vector2(cos(aa),sin(aa))*radius;var uv_b=Vector2(cos(bb),sin(bb))*radius
   _face(centers[0],ring[0][k],ring[0][j],Vector2.ZERO,uv_b,uv_a)
   _face(centers[-1],ring[-1][j],ring[-1][k],Vector2.ZERO,uv_a,uv_b)
 _part_records.append({"name":name,"first_triangle":start,"triangles":_ntri-start,"curve_native_section_count":n,"closed_circular_path":closed})
func _wing(station:float,dx:float,near:bool)->void:
 var start=Vector3(station,0,0);var end=Vector3(station+dx,0,-.63)
 var d=(end-start).normalized()
 var begin=start+d*.028
 part("Actual permanently fixed ornamental wing lower frame",begin+Vector3.UP*.19,end+Vector3.UP*.19,.040,.032,near)
 part("Actual fixed wing outer stile",end+Vector3.UP*.19,end+Vector3.UP*.86,.046,.036,near)
 var path:Array[Vector3]=[]
 var n=14 if near else 6
 for i in range(n+1):
  var t=float(i)/n;path.append(begin.lerp(end,t)+Vector3.UP*(.86+.105*sin(PI*t)))
 _curved("Physical rounded open-splayed wing top arc",path,.022,near)
 for i in range(4):
  var t=float(i+1)/5.0;var p=begin.lerp(end,t)
  part("Actual open-wing narrow decorative vertical",p+Vector3.UP*.207,p+Vector3.UP*(.855+.105*sin(PI*t)),.016,.019,near)
func _open(near:bool)->void:
 actual_post_stations=[0.0,1.48]
 for x in actual_post_stations:_gate_post(x,1.05,near)
 _wing(0.0,.095,near)
 _wing(1.48,-.095,near)
func _leaf(x0:float,x1:float,near:bool)->void:
 var center=(x0+x1)*.5
 part("Static paired leaf lower molded frame",Vector3(x0,.17,0),Vector3(x1,.17,0),.05,.036,near)
 for x in [x0,x1]:part("Actual fixed leaf vertical perimeter",Vector3(x,.17,0),Vector3(x,1.08,0),.046,.038,near)
 var path:Array[Vector3]=[];var n=16 if near else 8
 for i in range(n+1):
  var t=float(i)/n
  path.append(Vector3(lerpf(x0,x1,t),1.08+.22*sin(PI*t),0))
 _curved("Actual physical arched decorative leaf head",path,.026,near)
 var ring:Array[Vector3]=[];var count=32 if near else 16
 for j in range(count):
  var a=TAU*j/count;ring.append(Vector3(center+.184*cos(a),.76+.184*sin(a),0))
 _curved("Actual continuous closed toroidal cast ornament with open interior",ring,.023,near,true)
 for x in [center-.22,center+.22]:
  part("Actual sculpture-support decorative vertical around ring",Vector3(x,.195,0),Vector3(x,1.225,0),.020,.023,near)
 for x in [center-.12,center,center+.12]:
  part("Physical lower field small decorative stem",Vector3(x,.195,0),Vector3(x,.55,0),.014,.020,near)
func _double(near:bool)->void:
 actual_post_stations=[0.0,2.0]
 for x in actual_post_stations:_gate_post(x,1.32,near)
 _leaf(.054,.966,near);_leaf(1.034,1.946,near)
func _key_native(v:Vector3,n:Vector3,u:Vector2,t:PackedFloat32Array,i:int)->String:
 return PackedFloat32Array([v.x,v.y,v.z,n.x,n.y,n.z,u.x,u.y,t[i*4],t[i*4+1],t[i*4+2],t[i*4+3]]).to_byte_array().hex_encode()
func _raw_row(v:PackedByteArray,a:PackedByteArray,n:int,ps:int,ns:int,ats:int,i:int)->String:
 return v.slice(i*ps,(i+1)*ps).hex_encode()+v.slice(n*ps+i*ns,n*ps+(i+1)*ns).hex_encode()+a.slice(i*ats,(i+1)*ats).hex_encode()
func _exact_native_compact(mesh:ArrayMesh,label:String)->ArrayMesh:
 # Native 4.8 serializer byte-preserving compaction only. No decoded-array re-encode:
 # codec re-encoding was rejected in the retained prior experiment. Guard exact
 # native buffer layout and fail closed on other versions/format. Verify complete
 # expanded raw encoded and decoded position/normal/UV/tangent equivalence.
 var ver=Engine.get_version_info()
 if ver.major!=4 or ver.minor!=8 or mesh.get_surface_count()!=1:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"version or surface layout not exactly tested"}
  return mesh
 var surfaces=mesh.get("_surfaces")
 var s:Dictionary=surfaces[0]
 var fmt=int(s.format);var count=int(s.vertex_count)
 var ps=RenderingServer.mesh_surface_get_format_vertex_stride(fmt,count);var ns=RenderingServer.mesh_surface_get_format_normal_tangent_stride(fmt,count);var ats=RenderingServer.mesh_surface_get_format_attribute_stride(fmt,count);var its=RenderingServer.mesh_surface_get_format_index_stride(fmt,count)
 var oldv:PackedByteArray=s.vertex_data;var olda:PackedByteArray=s.attribute_data;var oldi:PackedByteArray=s.index_data
 if ps!=12 or ns!=8 or ats!=8 or its!=2 or RenderingServer.mesh_surface_get_format_skin_stride(fmt,count)!=0 or oldv.size()!=count*(ps+ns) or olda.size()!=count*ats or oldi.size()!=int(s.index_count)*2:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"unexpected actual serialized native raw buffer layout"}
  return mesh
 if RenderingServer.mesh_surface_get_format_offset(fmt,count,Mesh.ARRAY_VERTEX)!=0 or RenderingServer.mesh_surface_get_format_offset(fmt,count,Mesh.ARRAY_NORMAL)!=count*ps or RenderingServer.mesh_surface_get_format_offset(fmt,count,Mesh.ARRAY_TANGENT)!=count*ps+4 or RenderingServer.mesh_surface_get_format_offset(fmt,count,Mesh.ARRAY_TEX_UV)!=0:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"unexpected actual native row offsets"}
  return mesh
 var lookup={};var remap=PackedInt32Array();var pv=PackedByteArray();var nt=PackedByteArray();var at=PackedByteArray()
 for i in range(count):
  var key=_raw_row(oldv,olda,count,ps,ns,ats,i)
  if not lookup.has(key):
   lookup[key]=lookup.size()
   pv.append_array(oldv.slice(i*ps,(i+1)*ps))
   nt.append_array(oldv.slice(count*ps+i*ns,count*ps+(i+1)*ns))
   at.append_array(olda.slice(i*ats,(i+1)*ats))
  remap.append(int(lookup[key]))
 var new_count=lookup.size();var didx=PackedByteArray();didx.resize(oldi.size())
 for k in range(int(s.index_count)):didx.encode_u16(k*2,remap[oldi.decode_u16(k*2)])
 if RenderingServer.mesh_surface_get_format_index_stride(fmt,new_count)!=its:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"native index stride would change"}
  return mesh
 pv.append_array(nt)
 var out=s.duplicate(true);out.vertex_count=new_count;out.vertex_data=pv;out.attribute_data=at;out.index_data=didx
 var candidate=ArrayMesh.new();candidate.set("_surfaces",[out])
 if candidate.get_surface_count()!=1 or candidate.surface_get_format(0)!=fmt:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"native serialized surface format did not reconstruct identically"}
  return mesh
 var cs=candidate.get("_surfaces")[0]
 var byte_row_mismatch=0
 for k in range(int(s.index_count)):
  if _raw_row(oldv,olda,count,ps,ns,ats,oldi.decode_u16(k*2))!=_raw_row(cs.vertex_data,cs.attribute_data,new_count,ps,ns,ats,cs.index_data.decode_u16(k*2)):byte_row_mismatch+=1
 var a=mesh.surface_get_arrays(0);var b=candidate.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var t:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var vv:PackedVector3Array=b[Mesh.ARRAY_VERTEX];var vn:PackedVector3Array=b[Mesh.ARRAY_NORMAL];var vu:PackedVector2Array=b[Mesh.ARRAY_TEX_UV];var vt:PackedFloat32Array=b[Mesh.ARRAY_TANGENT];var vi:PackedInt32Array=b[Mesh.ARRAY_INDEX]
 var mismatch=0;var position_mismatch=0;var normal_max=0.0;var uv_max=0.0;var tangent_max=0.0
 for k in range(idx.size()):
  var x=idx[k];var y=vi[k]
  if v[x]!=vv[y]:position_mismatch+=1
  normal_max=maxf(normal_max,n[x].distance_to(vn[y]));uv_max=maxf(uv_max,u[x].distance_to(vu[y]))
  for j in range(4):tangent_max=maxf(tangent_max,absf(t[x*4+j]-vt[y*4+j]))
  if _key_native(v[x],n[x],u[x],t,x)!=_key_native(vv[y],vn[y],vu[y],vt,y):mismatch+=1
 var old_bytes=v.size()*48+idx.size()*4;var new_bytes=vv.size()*48+vi.size()*4
 var raw_old=oldv.size()+olda.size()+oldi.size();var raw_new=cs.vertex_data.size()+cs.attribute_data.size()+cs.index_data.size()
 var ok=byte_row_mismatch==0 and mismatch==0 and position_mismatch==0 and vi.size()==idx.size() and cs.vertex_data==pv and cs.attribute_data==at and cs.index_data==didx and new_bytes<old_bytes and raw_new<raw_old
 exact_native_compaction_records[label]={"prior_vertices":v.size(),"candidate_vertices":vv.size(),"prior_indexed_native_bytes":old_bytes,"candidate_indexed_native_bytes":new_bytes,"prior_actual_encoded_buffer_bytes":raw_old,"candidate_actual_encoded_buffer_bytes":raw_new,"actual_expanded_encoded_corner_row_mismatches":byte_row_mismatch,"all_expanded_attribute_corners":idx.size(),"actual_expanded_attribute_row_mismatches":mismatch,"actual_position_mismatches":position_mismatch,"max_normal_delta":normal_max,"max_uv_delta":uv_max,"max_tangent_delta":tangent_max,"accepted_exact_compaction":ok,"raw_serializer_version_guard":"Godot4.8 exact native surface serializer with verified position12 normal/tangent8 UV0 attr8 and index2 byte strides; future unsupported format retains original"}
 return candidate if ok else mesh
func _gate_tier(near:bool)->MeshInstance3D:
 _current=SurfaceTool.new();_current.begin(Mesh.PRIMITIVE_TRIANGLES);_current.set_smooth_group(-1)
 _ntri=0;_part_records=[]
 if gate_form==GateForm.OPEN_SPLAYED_DECORATION:_open(near)
 else:_double(near)
 _current.generate_tangents();_current.index()
 var raw_mesh=_current.commit()
 var mesh=_exact_native_compact(raw_mesh,"Near" if near else "Far");mesh.surface_set_material(0,FINISH)
 var n=MeshInstance3D.new();n.name="Near" if near else "Far";n.mesh=mesh;n.gi_mode=GeometryInstance3D.GI_MODE_STATIC
 if near:n.visibility_range_end=14.0
 else:n.visibility_range_begin=14.0
 part_records[str(n.name)]=_part_records.duplicate(true)
 add_child(n);return n
func _body(name:String,center:Vector3,size:Vector3,yaw:float=0.0)->void:
 var b=StaticBody3D.new();b.name=name;b.collision_layer=1;b.collision_mask=0
 b.position=center;b.rotation.y=yaw;add_child(b)
 var s=CollisionShape3D.new();var box=BoxShape3D.new();box.size=size;s.shape=box;b.add_child(s)
func _ready()->void:
 var a=_gate_tier(true);var b=_gate_tier(false)
 var ext=a.mesh.get_aabb().merge(b.mesh.get_aabb());a.custom_aabb=ext;b.custom_aabb=ext
 if gate_form==GateForm.OPEN_SPLAYED_DECORATION:
  for x in [0.0,1.48]:_body("StaticOrnamentalPost",Vector3(x,.52,0),Vector3(.112,1.04,.104))
  for i in range(2):
   var start=Vector3(0.0 if i==0 else 1.48,0,0);var end=start+Vector3(.095 if i==0 else -.095,0,-.63)
   var delta=end-start
   _body("StaticOpenSplayedArtworkProxy",(start+end)*.5+Vector3.UP*.46,Vector3(delta.length(),.92,.09),atan2(-delta.z,delta.x))
 else:
  _body("StaticClosedScreenSceneProxy",Vector3(1.0,.66,0),Vector3(2.11,1.32,.112))
 # No operability, locks, real security/safety equipment, gameplay mechanism, or working hardware.
