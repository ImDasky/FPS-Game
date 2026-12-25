extends SceneTree
const W="res://map001/architecture/A-WALL-002/A-WALL-002.tscn"
func _initialize():call_deferred("run")
func run():
 var wall=load(W).instantiate();root.add_child(wall);await process_frame
 var all=PackedVector3Array()
 for mi in wall.get_node("Near").find_children("*","MeshInstance3D",true,false):
  var src:PackedVector3Array=mi.mesh.get_faces();for v in src:all.append((mi.global_transform*v)*1000.)
 var t=TriangleMesh.new();assert(t.create_from_faces(all));var counts=0;var picks=[]
 for ix in range(17):
  for iy in range(11):
   var x=1280.+ix*90.;var y=1780.+iy*70.;var mins=[];var maxs=[];var raw=[];var isgood=true
   for off in [-1167.,-400.,400.,1167.]:
    var lo=INF;var hi=-INF
    for dx in [-29.,0.,29.]:
     for dy in [97.,143.,190.,242.,291.,341.,390.,437.,484.]:
      var xy=Vector2(x+off+dx,y+dy);var res=t.intersect_segment(Vector3(xy.x,xy.y,80.),Vector3(xy.x,xy.y,-180.));counts+=1
      if res.is_empty():isgood=false;continue
      var z:float=res.position.z;raw.append(snappedf(z,.00001));lo=minf(lo,z);hi=maxf(hi,z)
    mins.append(lo);maxs.append(hi)
   if isgood:
    var h:float=maxs.max();var l:float=mins.min();picks.append({"origin_xy_mm":[x,y],"mount_z_mm":h,"max_back_plate_gap_mm":h-l,"per_pad_min_mm":mins,"per_pad_max_mm":maxs,"sample_grid_depths_mm":raw})
 picks.sort_custom(func(a,b):return a.max_back_plate_gap_mm<b.max_back_plate_gap_mm)
 var raw_path=OS.get_environment("TALLO_RAW_RECEIVER")
 if not raw_path.is_empty():
  var sink=FileAccess.open(raw_path,FileAccess.WRITE);sink.store_string(JSON.stringify(picks));sink.close()
 for k in picks:k.erase("sample_grid_depths_mm")
 print(JSON.stringify({"prop":"B-AWNING-001","source_near_face_count":all.size()/3,"wall_donor":W,"source_sha256":FileAccess.get_sha256(W),"tested_rigid_origins":picks.size(),"wall_surface_rays":counts,"eyes_per_pad":27,"best":picks.slice(0,4),"worst":picks.slice(-1),"scope":"Real original held V7 rubberless facade. Locations with any >2mm rear bearing gap are NOT a flush seat. Native import and local mesh witness only; no approval of wall art or real hardware function."}));wall.free();quit()
