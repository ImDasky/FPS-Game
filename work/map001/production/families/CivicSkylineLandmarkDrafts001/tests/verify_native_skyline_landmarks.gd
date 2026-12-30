extends SceneTree
const HOST="res://civic-skyline-landmark-drafts/"
const IDS=["J-SKYLINE_LANDMARK-001","J-SKYLINE_LANDMARK-002"]
const NAMES=["BelfordClockTower","AlderlineSteppedTower"]
const EXPECTED_MATS={"Stone":"res://MAT_URB_Stone_Plinth_001.tres","Cast":"res://MAT_URB_Concrete_Cast_001.tres","Zinc":"res://MAT_URB_Zinc_Weathered_001.tres","Plaster":"res://MAT_URB_Plaster_Painted_001.tres"}
var passes=0
var fails:Array=[]
var scene:Node3D
func ck(ok:bool,label:String)->void:
 if ok:passes+=1
 else:fails.append(label)
func coord(v:Vector3)->String:return "%d,%d,%d"%[roundi(v.x*100000.0),roundi(v.y*100000.0),roundi(v.z*100000.0)]
func edge(a:Vector3,b:Vector3)->String:
 var x=coord(a);var y=coord(b)
 return x+"|"+y if x<y else y+"|"+x
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func hits(v:PackedVector3Array,p:Vector2,axis:int)->Array[float]:
 var out:Array[float]=[]
 var i=1 if axis==0 else 0;var j=1 if axis==2 else 2
 for k in range(0,v.size(),3):
  var a=Vector2(v[k][i],v[k][j]);var b=Vector2(v[k+1][i],v[k+1][j]);var c=Vector2(v[k+2][i],v[k+2][j]);var det=(b-a).cross(c-a)
  if absf(det)<1e-12:continue
  var s=(p-a).cross(c-a)/det;var t=(b-a).cross(p-a)/det
  if s>=-0.00001 and t>=-0.00001 and s+t<=1.00001:out.append(v[k][axis]+s*(v[k+1][axis]-v[k][axis])+t*(v[k+2][axis]-v[k][axis]))
 return out
func face_hits(v:PackedVector3Array,x:float,y:float,face:int)->Array[float]:
 var rz=PackedVector3Array()
 for pt in v:rz.append(pt.rotated(Vector3.UP,-PI*0.5*face))
 return hits(rz,Vector2(x,y),2)
func inspect(p:Node3D,tier:String,id:String)->Dictionary:
 var combined=PackedVector3Array()
 var roles={};var total=0;var actual_parts=0;var mem=0
 var box=AABB();var first=true
 for m:MeshInstance3D in p.get_node(tier).get_children():
  var role=str(m.name);var a=m.mesh.surface_get_arrays(0)
  var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var mat=m.mesh.surface_get_material(0)
  ck(role in EXPECTED_MATS and mat.resource_path==EXPECTED_MATS[role],id+tier+" actual exact existing native material role "+role)
  ck(mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,id+tier+" actual complete original applicable PBR source maps "+role)
  if role=="Zinc":ck(mat.metallic_texture!=null and mat.metallic>0.8,id+tier+" actual existing authored metal source")
  ck(v.size()==norm.size() and uv.size()==v.size() and tan.size()==v.size()*4,id+tier+" actual real native normals UV0 tangents")
  ck(m.visibility_range_begin==(45.0 if tier=="Near" else 120.0) and m.visibility_range_end==(120.0 if tier=="Near" else 500.0),id+tier+" distant-only native range")
  var rp=p.actual_records[tier].roles[role];var count=0;var minimum_volume=INF
  for r in rp:
   var start=int(r.first_triangle)*3;var stop=start+int(r.triangles)*3;var edges={};var vol=0.0;var valid=true
   for i in range(start,stop,3):
    var aa=v[i];var bb=v[i+1];var cc=v[i+2];var g=(bb-aa).cross(cc-aa);vol-=aa.dot(bb.cross(cc))/6.0
    valid=valid and g.length_squared()>1e-18 and -g.normalized().dot(norm[i])>0.999
    for j in [i,i+1,i+2]:
     valid=valid and v[j].is_finite() and norm[j].is_finite() and uv[j].is_finite()
     for k in range(4):valid=valid and is_finite(tan[j*4+k])
    for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:edges[e]=int(edges.get(e,0))+1
   ck(valid and edges.values().all(func(c):return c==2),id+tier+" actual closed nondegenerate modeled component "+r.part)
   ck(vol>0.000001,id+tier+" correct positive actual closed source volume "+r.part)
   minimum_volume=minf(minimum_volume,vol);count+=int(r.triangles)
  ck(count*3==v.size() and count==int(p.actual_records[tier].triangle_counts[role]),id+tier+" full actual native surface coverage "+role)
  roles[role]={"actual_triangles":count,"actual_closed_parts":rp.size(),"raw_decoded_native_vertex_sha256":sha(v.to_byte_array()),"native_normal_sha256":sha(norm.to_byte_array()),"native_uv0_sha256":sha(uv.to_byte_array()),"actual_smallest_closed_volume_m3":minimum_volume}
  actual_parts+=rp.size();total+=count;mem+=v.size()*48
  combined.append_array(v)
  if first:box=m.mesh.get_aabb();first=false
  else:box=box.merge(m.mesh.get_aabb())
 var shape={}
 var min_window_depth=INF
 if id==IDS[0]:
  for side in range(4):
   for row in range(3):
    var yy=0.45+3.25*(row+0.50)
    var hole=face_hits(combined,0.30,yy,side);var wall=face_hits(combined,1.3,yy,side)
    var dep=wall.max()-hole.max() if not hole.is_empty() and not wall.is_empty() else -INF
    ck(dep>0.23,id+tier+" actual deep window recess around all four tower exterior faces")
    min_window_depth=minf(min_window_depth,dep)
   var dial=face_hits(combined,0.38,11.52,side)
   var rim=face_hits(combined,0.77,11.78,side)
   var relief=rim.max()-dial.max() if not dial.is_empty() and not rim.is_empty() else -INF
   ck(relief>0.035 and relief<0.15,id+tier+" actual sculpted four dial ring depth")
   shape["actual_dial_ring_recess_m_face_"+str(side)]=relief
  var roof=hits(combined,Vector2(0,0),1);var eave=hits(combined,Vector2(0,1.8),1)
  var rise=roof.max()-eave.max() if not roof.is_empty() and not eave.is_empty() else -INF
  ck(rise>1.3,id+tier+" physical hip roof and central crown silhouette")
  shape["actual_hip_roof_center_to_eave_m"]=rise
 else:
  for side in range(4):
   # Broad side centers differ on 2-bay and 3-bay faces.
   var center=0.0 if side%2==0 else -1.0
   var outside=face_hits(combined,center+0.7,1.86,side)
   var inset=face_hits(combined,center+0.16,1.86,side)
   var dep=outside.max()-inset.max() if not outside.is_empty() and not inset.is_empty() else -INF
   ck(dep>0.23,id+tier+" actual physical recessed lower stepped skyline bay across four facades")
   min_window_depth=minf(min_window_depth,dep)
  var broad=hits(combined,Vector2(4.0,0),0);var narrow=hits(combined,Vector2(11.5,0),0);var crown=hits(combined,Vector2(16.2,0),0)
  var wide=broad.max()-broad.min() if not broad.is_empty() else -INF
  var thin=narrow.max()-narrow.min() if not narrow.is_empty() else INF
  var upper=crown.max()-crown.min() if not crown.is_empty() else INF
  ck(wide-thin>0.9 and thin-upper>1.6,id+tier+" true physically stepped skyline width")
  shape["actual_stepped_body_widths_m"]=[wide,thin,upper]
 ck(absf(box.position.y)<0.00001 and box.end.y>(15.5 if id==IDS[0] else 16.3),id+tier+" actual metric base and distinctive skyline height")
 shape["actual_min_window_recess_m"]=min_window_depth
 return {"actual_triangles":total,"actual_closed_component_count":actual_parts,"actual_native_geometry_raw_buffer_bytes":mem,"actual_bounds":[[box.position.x,box.position.y,box.position.z],[box.end.x,box.end.y,box.end.z]],"actual_material_roles":roles,"physical_shape_metrics":shape}
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var stock=load("res://D-SIDEWALK-001.tscn").instantiate();scene.add_child(stock);stock.position=Vector3(-12,0,0)
 await physics_frame;await physics_frame
 var scale=[]
 for tier in ["Near","Far"]:
  var lo=INF;var hi=-INF
  for m:MeshInstance3D in stock.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for v in m.mesh.get_faces():var z=m.to_global(v).z;lo=minf(lo,z);hi=maxf(hi,z)
  ck(absf(hi-lo-4.0)<0.00001,"actual original known 4m stock source scale "+tier);scale.append(hi-lo)
 var rec=[]
 for i in range(2):
  var p=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate()
  scene.add_child(p);p.position=Vector3(12.0*i,0,-32)
  await physics_frame
  ck(p.find_children("*","CollisionObject3D",true,false).is_empty() and p.find_children("*","Light3D",true,false).is_empty() and p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),IDS[i]+" truly distant inert scene no functional systems, no playable collider")
  var a=inspect(p,"Near",IDS[i]);var b=inspect(p,"Far",IDS[i])
  ck(a.actual_triangles>b.actual_triangles and b.actual_triangles>0,IDS[i]+" genuine native reduced farther scene tier")
  ck(absf(a.actual_bounds[1][1]-b.actual_bounds[1][1])<0.001,IDS[i]+" actual same skyline native height across LODs")
  rec.append({"asset_id":IDS[i],"tiers":{"Near":a,"Far":b}})
 var info={"engine":Engine.get_version_info().string,"actual_native_pass_count":passes,"failures":fails,"actual_original_metric_scale_near_far_m":scale,"actual_native_drafts":rec,"scope":"Actual native landmark scenery, physically modeled near/far depth, native original PBR material refs, source shape geometry, non-playable distant-only original 4m source scale witness. No structural/function claim; no actual map placement, GPU/render, material detail or performance measurement."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(info,"  "));f.close()
 print("SKYLINE_DRAFT_ACTUAL ",passes," failures ",fails.slice(0,12)," total_failed ",fails.size())
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")
