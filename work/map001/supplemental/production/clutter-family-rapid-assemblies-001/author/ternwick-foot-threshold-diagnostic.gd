extends SceneTree
func _initialize():call_deferred("run")
func run():
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://assembled-layouts.json")).assets[2];var floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(floor);var o=(load("res://"+cfg.canonical_scene_path)as PackedScene).instantiate();root.add_child(o);o.position=Vector3(cfg.receiver_pivot_m[0],cfg.receiver_pivot_m[1],cfg.receiver_pivot_m[2]);await process_frame;await physics_frame;await physics_frame;var bv=floor.get_node("Near").mesh.generate_triangle_mesh();var node=o.get_node("Ternwick");var report={}
 for tier in ["Near","Far"]:
  var m=node.get_node(tier);var unique={};var arr=m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
  for v in arr:unique[str(v)]=v
  var misses=[];var maximum=0.
  for v in unique.values():
   if abs(v.y)>.000075:continue
   var gp=m.to_global(v);var r=bv.intersect_segment(gp+Vector3.UP*.2,gp-Vector3.UP*.2)
   if r.is_empty():continue
   var delta=(gp.y-r.position.y)*1000.
   var eps=delta-v.y*1000.;maximum=max(maximum,abs(eps))
   if abs(delta)>.075:misses.append({"source_y_mm":v.y*1000.,"actual_receiver_delta_mm":delta,"receiver_plane_y_m":r.position.y,"error_relative_to_authored_source_y_mm":eps,"world_xz":[gp.x,gp.z]})
  report[tier]={"actual_threshold_misses":misses,"max_plane_difference_from_authored_original_foot_y_mm":maximum}
 print(JSON.stringify(report));quit()
