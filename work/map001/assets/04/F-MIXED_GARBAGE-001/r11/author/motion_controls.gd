extends SceneTree
# Independently move the native instances, not just the stored bounds or comparison offsets.
var checks=[]
var failed=[]
func ck(n,b):
 checks.append({"name":n,"pass":b})
 if not b:failed.append(n)
func v3(a):return Vector3(a[0],a[1],a[2])
func hull(node):
 var near=node.get_node("Near")as MeshInstance3D
 var vs=near.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
 var d=PackedVector2Array()
 for v in vs:
  var p=near.to_global(v);d.append(Vector2(p.x,p.z))
 return Geometry2D.convex_hull(d)
func center(h):
 var total=Vector2.ZERO
 for i in range(h.size()-1):total+=h[i]
 return total/float(h.size()-1)
func _initialize():call_deferred("run")
func run():
 var p=OS.get_environment("HEDGEMILL_PATH");var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://layout.json"))
 var h=Node3D.new();root.add_child(h);var o=(load(p+"/F-MIXED_GARBAGE-001.tscn")as PackedScene).instantiate();h.add_child(o);o.position=v3(cfg.test_receiver_pivot_m)
 var floorobj=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();h.add_child(floorobj)
 await physics_frame;await physics_frame
 var surface=floorobj.get_node("Near").mesh.generate_triangle_mesh();var sp=h.get_world_3d().direct_space_state
 var result={};var pair={}
 for l in cfg.components:
  var node=o.get_node(l.name);var orig=node.transform;var lod_data={}
  for tier in ["Near","Far"]:
   var inst=node.get_node(tier)as MeshInstance3D;var vs=inst.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX];var unique={};var feet=[]
   for v in vs:unique[str(v)]=v
   for v in unique.values():
    var gp=inst.to_global(v);var hit=surface.intersect_segment(gp+Vector3.UP*.12,gp-Vector3.UP*.12)
    if not hit.is_empty() and abs(hit.position.y-gp.y)<.000075:feet.append(v)
   ck(l.name+"/"+tier+" original real support set exists",feet.size()>0)
   var states=[]
   for d in [4.,-2.,0.]:
    node.transform=orig;node.position.y+=d*.001;node.force_update_transform();inst.force_update_transform()
    var accept=0;var lifted=0;var sunk=0;var ray_miss=0;var mint=INF;var maxt=-INF
    for v in feet:
     var gp=inst.to_global(v);var hit=surface.intersect_segment(gp+Vector3.UP*.12,gp-Vector3.UP*.12)
     var physics=sp.intersect_ray(PhysicsRayQueryParameters3D.create(gp+Vector3.UP*.12,gp-Vector3.UP*.12))
     if hit.is_empty()or physics.is_empty():ray_miss+=1;continue
     var dt=(gp.y-hit.position.y)*1000.;var dp=(gp.y-physics.position.y)*1000.;mint=min(mint,dt);maxt=max(maxt,dt)
     if abs(dt)<=.075 and abs(dp)<=.12:accept+=1
     if dt>3.9 and dp>3.85:lifted+=1
     if dt< -1.9 and dp< -1.85:sunk+=1
    ck(l.name+"/"+tier+" native mesh+physics rays all resolve after moving "+str(d)+"mm",ray_miss==0)
    ck(l.name+"/"+tier+" moved "+str(d)+"mm returns expected physical support condition",(d==4. and lifted==feet.size() and accept==0)or(d== -2. and sunk==feet.size()and accept==0)or(d==0. and accept==feet.size()))
    states.append({"node_vertical_change_mm":d,"exact_geometric_floor_delta_mm":[mint,maxt],"native_foot_count":feet.size(),"supported":accept,"lifted":lifted,"sunk":sunk,"geometric_or_physics_ray_misses":ray_miss})
   node.transform=orig;node.force_update_transform();inst.force_update_transform();lod_data[tier]=states
  result[l.name]=lod_data
 for i in cfg.components.size():
  for j in range(i+1,cfg.components.size()):
   var na=o.get_node(cfg.components[i].name);var nb=o.get_node(cfg.components[j].name);var saved=nb.transform;var ha=hull(na);var hb=hull(nb)
   var before=Geometry2D.intersect_polygons(ha,hb);var shift=center(ha)-center(hb)
   nb.global_position+=Vector3(shift.x,0,shift.y);nb.force_update_transform();nb.get_node('Near').force_update_transform();var moved=Geometry2D.intersect_polygons(ha,hull(nb))
   nb.transform=saved;nb.force_update_transform();nb.get_node('Near').force_update_transform();var restored=Geometry2D.intersect_polygons(ha,hull(nb));var label=na.name+" / "+nb.name
   ck(label+" real native instances begin disjoint",before.is_empty());ck(label+" actually translated native subtree overlaps",not moved.is_empty());ck(label+" real restored native instance disjoint",restored.is_empty())
   pair[label]={"real_xz_displacement_m":[shift.x,shift.y],"initial_intersection_polygons":before.size(),"moved_intersection_polygons":moved.size(),"restored_intersection_polygons":restored.size()}
 var report={"asset_id":cfg.asset_id,"engine":Engine.get_version_info().string,"native_instance_changes":true,"count":checks.size(),"failed":failed,"checks":checks,"role_motion":result,"pair_motion":pair,"scope":"Actual in-memory Node3D translation of each instance, real near/far refitted vertices against original D-SIDEWALK-003 triangle mesh and physics proxy; actual subtree co-location and restored footprints. Separate from artwork or frame performance."}
 print("HEDGEMILL_RESULT ",JSON.stringify(report));quit(0 if failed.is_empty() else 5)
