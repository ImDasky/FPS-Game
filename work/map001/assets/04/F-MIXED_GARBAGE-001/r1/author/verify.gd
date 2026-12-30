extends SceneTree
var checks=[]
var failed=[]
func ck(n,b):
 checks.append({"name":n,"pass":b})
 if not b:failed.append(n)
func vec(a):return Vector3(a[0],a[1],a[2])
func arr(v):return [v.x,v.y,v.z]
func interval(h,axis):
 var lo=INF;var hi=-INF
 for v in h:
  var x=v.dot(axis);lo=min(lo,x);hi=max(hi,x)
 return Vector2(lo,hi)
func separation(a,b):
 var best=-INF
 for h in [a,b]:
  for j in range(h.size()-1):
   var edge=h[j+1]-h[j]
   if edge.length_squared()<1e-14:continue
   var n=Vector2(-edge.y,edge.x).normalized();var ia=interval(a,n);var ib=interval(b,n)
   best=max(best,max(ia.x-ib.y,ib.x-ia.y))
 return best
func centroid(h):
 var q=Vector2.ZERO
 for i in range(h.size()-1):q+=h[i]
 return q/float(h.size()-1)
func _initialize():call_deferred("run")
func run():
 var p=OS.get_environment("HEDGEMILL_PATH")
 var a=OS.get_environment("HEDGEMILL_ASSETS")
 var use=OS.get_environment("HEDGEMILL_RECEIVER")=="1"
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://layout.json"))
 var h=Node3D.new();root.add_child(h)
 var o=(load(p+"/F-MIXED_GARBAGE-001.tscn") as PackedScene).instantiate();h.add_child(o)
 ck("Exact original assembly three referencing PackedScenes; no collision",o.get_child_count()==3 and o.get_meta("asset_id")=="F-MIXED_GARBAGE-001" and o.find_children("*","CollisionObject3D").is_empty())
 var floorobj
 var floor_bvh
 if use:
  floorobj=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();h.add_child(floorobj)
  floor_bvh=floorobj.get_node("Near").mesh.generate_triangle_mesh()
  o.position=vec(cfg.test_receiver_pivot_m)
  if OS.get_environment("HEDGEMILL_EXPORT")=="1":
   var arrs=[]
   var msh=floorobj.get_node("Near").mesh
   for i in msh.get_surface_count():
    var q=msh.surface_get_arrays(i)
    var vs=[];var normals=[];var uv=[];var ids=[]
    for v in q[Mesh.ARRAY_VERTEX]:vs.append(arr(v))
    for v in q[Mesh.ARRAY_NORMAL]:normals.append(arr(v))
    for v in q[Mesh.ARRAY_TEX_UV]:uv.append([v.x,v.y])
    for j in q[Mesh.ARRAY_INDEX]:ids.append(j)
    arrs.append({"surface":i,"v":vs,"n":normals,"uv":uv,"idx":ids})
   var f=FileAccess.open("res://receiver-export.json",FileAccess.WRITE);f.store_string(JSON.stringify(arrs));f.close()
 else:
  floorobj=StaticBody3D.new();h.add_child(floorobj)
  var c=CollisionShape3D.new();floorobj.add_child(c);var box=BoxShape3D.new();box.size=Vector3(2,.1,2);c.shape=box;c.position.y=-.05
 await physics_frame;await physics_frame
 var space=h.get_world_3d().direct_space_state
 var actual={}
 var hulls={}
 var separations={}
 var bound=AABB()
 var first=true
 for l in cfg.components:
  var node=o.get_node(l.name) as Node3D
  ck(l.name+" original exact native instanced scene path",node.scene_file_path==a+"/"+l.scene)
  ck(l.name+" actual authored unit scale and transform",node.position.distance_to(vec(l.local_position_m))<.000001 and node.scale.distance_to(Vector3.ONE)<.000001 and abs(rad_to_deg(node.rotation.y)-float(l.yaw_deg))<.001)
  ck(l.name+" exact original two visual LODs without collider",node.get_child_count()==2 and node.find_children("*","CollisionObject3D").is_empty())
  var detail={}
  for i in 2:
   var k="Near" if i==0 else "Far"
   var n=node.get_node(k) as MeshInstance3D
   var m=n.mesh;var d=m.surface_get_arrays(0)
   ck(l.name+" "+k+" exact referenced mesh path",m.resource_path==a+"/"+l.mesh_dir+"/"+l.mesh_prefix+k+".obj")
   ck(l.name+" "+k+" exact original imported topology",m.get_surface_count()==1 and d[Mesh.ARRAY_INDEX].size()/3==int(l.triangles[i]))
   ck(l.name+" "+k+" original LOD interval and same original material",abs(n.visibility_range_begin-(0. if i==0 else float(l.lod[0])))<.0001 and abs(n.visibility_range_end-float(l.lod[i]))<.0001 and n.material_override==node.get_node("Near").material_override)
   var vs=d[Mesh.ARRAY_VERTEX]
   var coords={}
   for v in vs:coords[str(v)]=v
   var outline=PackedVector2Array()
   var contact=0;var below=0;var miss=0;var max_above=-INF;var min_above=INF;var raised_negative_hits=0;var sunk_negative_hits=0;var actual_contact=[]
   for v in coords.values():
    var gp=node.to_global(v)
    if i==0:outline.append(Vector2(gp.x,gp.z))
    var patch_y=0.
    if use:
     var hit=floor_bvh.intersect_segment(gp+Vector3.UP*.2,gp-Vector3.UP*.2)
     if hit.is_empty():miss+=1;continue
     patch_y=hit.position.y
    var delta=(gp.y-patch_y)*1000.
    min_above=min(min_above,delta);max_above=max(max_above,delta)
    if delta<-.025:below+=1
    if abs(delta)<=.075:
     contact+=1
     if actual_contact.size()<12:actual_contact.append(arr(gp))
     var r=space.intersect_ray(PhysicsRayQueryParameters3D.create(gp+Vector3.UP*.12,gp-Vector3.UP*.12))
     ck(l.name+" "+k+" exact grade support "+str(contact),not r.is_empty() and abs(r.position.y-gp.y)<.00012)
    if abs(delta+4.)<=.075:raised_negative_hits+=1
    if delta-2.<-.025:sunk_negative_hits+=1
   ck(l.name+" "+k+" true actual receiver support zero penetration",miss==0 and below==0 and contact>=1)
   ck(l.name+" "+k+" raised +4mm wrong negative and sunk -2mm actual failure",raised_negative_hits==0 and sunk_negative_hits>=1)
   if i==0:hulls[l.name]=Geometry2D.convex_hull(outline)
   var bb=n.global_transform*m.get_aabb()
   if first:bound=bb;first=false
   else:bound=bound.merge(bb)
   detail[k]={"triangle_count":d[Mesh.ARRAY_INDEX].size()/3,"source_native_mesh":m.resource_path,"unique_vertices":coords.size(),"contact_vertices":contact,"receiver_ray_misses":miss,"below_receiver_count":below,"min_above_mm":min_above,"max_above_mm":max_above,"raised_4mm_wrong_contact_count":raised_negative_hits,"sunk_2mm_wrong_penetration_count":sunk_negative_hits,"actual_contact_positions_m":actual_contact,"material":n.material_override.resource_path}
  actual[l.name]=detail
 for i in cfg.components.size():
  for j in range(i+1,cfg.components.size()):
   var na=cfg.components[i].name;var nb=cfg.components[j].name
   var ha=hulls[na];var hb=hulls[nb];var fake=PackedVector2Array();var shift=centroid(ha)-centroid(hb)
   for v in hb:fake.append(v+shift)
   var gap=separation(ha,hb)*1000.;var penetrating=separation(ha,fake)*1000.;var pair=na+" / "+nb
   ck(pair+" disjoint actual native mesh footprint including folded geometry",gap>.5)
   ck(pair+" deliberately co-located projected convex hulls reject",penetrating<-.5)
   separations[pair]={"separating_axis_lower_bound_mm":gap,"co_located_negative_signed_mm":penetrating,"first_hull_corners":ha.size()-1,"second_hull_corners":hb.size()-1}
 var report={"asset_id":cfg.asset_id,"engine":Engine.get_version_info().string,"actual_original_receiver":use,"pairwise_near_footprint_clearance":separations,"count":checks.size(),"failed":failed,"checks":checks,"actual":actual,"world_union_aabb_m":{"min":arr(bound.position),"max":arr(bound.end)},"scope":"Actual headless original nested PackedScene, exact mesh references, physical native visual support against original receiver triangle mesh for every unique native vertex plus actual physics-grade foot ray, deliberate raised/sunk negative. No GPU/performance/liveness or integration claim."}
 print("HEDGEMILL_RESULT ",JSON.stringify(report));quit(0 if failed.is_empty()else 5)
