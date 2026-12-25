extends SceneTree
const W="res://map001/architecture/A-WALL-002/A-WALL-002.tscn"
func _initialize():call_deferred("run")
func run():
 var wall=load(W).instantiate();root.add_child(wall);await process_frame;var ff=PackedVector3Array()
 for m in wall.get_node("Near").find_children("*","MeshInstance3D",true,false):
  var src=m.mesh.get_faces();for n in src:ff.append((m.global_transform*n)*1000.)
 var native=TriangleMesh.new();assert(native.create_from_faces(ff));var raw=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TALLO_FIT_INPUT")));var out=[];var nr=0
 for cfg in raw:
  var x:float=cfg.xy_mm[0];var y:float=cfg.xy_mm[1];var tx=cfg.axis_local_x_to_z;var ty=cfg.axis_local_y_to_z;var u=Vector3(1,0,tx).normalized();var v=Vector3(0,1,ty);v=(v-u*u.dot(v)).normalized();var w=u.cross(v);var basis=Basis(u,v,w);var mins=[];var maxs=[];var missing=0
  for off in [-1167.,-400.,400.,1167.]:
   var lo=INF;var hi=-INF
   for ix in range(13):
    for iy in range(55):
     var p=basis*Vector3(off-30.3+ix*60.6/12,96.+iy*390./54,0);var xx=x+p.x;var yy=y+p.y;var h=native.intersect_segment(Vector3(xx,yy,85.),Vector3(xx,yy,-150.));nr+=1
     if h.is_empty():missing+=1;continue
     var dep=h.position.z-p.z;lo=minf(lo,dep);hi=maxf(hi,dep)
   mins.append(lo);maxs.append(hi)
  var hi:float=maxs.max();var lo:float=mins.min();out.append({"nominal_xy_mm":[x,y],"no_penetration_origin_z_mm":hi,"max_clearance_over_all_2860_sites_mm":hi-lo,"per_pad_minimum_rigid_ref_z_mm":mins,"per_pad_maximum_rigid_ref_z_mm":maxs,"true_basis_[x_y_z_columns]":[[u.x,u.y,u.z],[v.x,v.y,v.z],[w.x,w.y,w.z]],"misses":missing,"sampled_flush_under_2mm":missing==0 and hi-lo<2.})
 out.sort_custom(func(a,b):return a.max_clearance_over_all_2860_sites_mm<b.max_clearance_over_all_2860_sites_mm);print(JSON.stringify({"asset":"B-AWNING-001","donor_native":FileAccess.get_sha256(W),"donor_held":"Original A-WALL-002 V7, independent facade not newly approved.","native_near_triangles":ff.size()/3,"measured_scenarios":out.size(),"wall_surface_segment_queries":nr,"per_stance_actual_projected_stations":2860,"candidates":out,"scope":"Actually transformed rigid awning 4 backing footprints. Only a tested seat with no sampled clipping and <=2mm sampled clearance qualifies for this local visual study. Unsampled wall points, real-world fastening, hardware/graphics and gameplay not claimed."}));wall.free();quit()
