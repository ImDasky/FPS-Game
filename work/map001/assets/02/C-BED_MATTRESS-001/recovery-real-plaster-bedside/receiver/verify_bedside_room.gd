extends SceneTree
var c:Array[String]=[]
var errors:Array[String]=[]
func req(ok:bool,s:String):
 c.append(s)
 if not ok:errors.append(s)
func soup(n:MeshInstance3D)->TriangleMesh:
 var src=n.mesh.get_faces();var f=PackedVector3Array();f.resize(src.size())
 for i in range(src.size()):f[i]=(n.global_transform*src[i])*1000.
 var t=TriangleMesh.new();t.create_from_faces(f);return t
func bounds(n:MeshInstance3D)->AABB:return n.global_transform*n.mesh.get_aabb()
func _initialize():call_deferred("sample")
func sample():
 var ob=load("res://PF_Mere_ActualPlasterCorner_BedsideSet.tscn").instantiate();get_root().add_child(ob)
 for n in range(4):await physics_frame
 var b=ob.get_node("Mere");var table=ob.get_node("Tressa");var cup=ob.get_node("Rook");var corner=ob.get_node("Corner")
 req(is_equal_approx(corner.get_node("Outgoing").rotation.y,PI/2.) and is_equal_approx(corner.get_node("Incoming").position.x,-2.),"unchanged genuine two-wall joint and receiver transforms")
 req(b.get_meta("asset_id")=="C-BED_MATTRESS-001" and table.get_meta("asset_id")=="C-TABLE-004" and cup.get_meta("asset_id")=="C-PLATE_CUP_BOTTLE-001","all three actual inventory props loaded")
 var d=b.get_world_3d().direct_space_state;var report={};var jointly=0
 for level in ["Near","Far"]:
  var timber=soup(b.get_node(level+"_wood"));var bedbox=bounds(b.get_node(level+"_wood"))
  for role in ["felt","linen","ticking","welt","blanket"]:bedbox=bedbox.merge(bounds(b.get_node(level+"_"+role)))
  var tbox=bounds(table.get_node(level+"_tray"))
  for role in ["frame","rubber","zinc"]:tbox=tbox.merge(bounds(table.get_node(level+"_"+role)))
  var bedgap=(bedbox.position.x-tbox.end.x)*1000.;req(bedgap>55 and bedgap<100,"genuine bed-to-side-table horizontal gap "+level)
  var tab=soup(table.get_node(level+"_tray"))
  for mlev in ["Near","Far"]:
   var wing=corner.get_node("Incoming/"+mlev);var walls=[]
   for child in wing.get_children():
    if child is MeshInstance3D:walls.append(soup(child))
   var n=0;var ming=999.;var maxg=-999.
   for ix in range(11):
    var x=-1246.1+ix*69.21
    for y in [618.1,632.43,715.8,730.2,743.8]:
     var hit=timber.intersect_segment(Vector3(x,y,-5),Vector3(x,y,-200));var wz=INF
     for w in walls:
      var actual=w.intersect_segment(Vector3(x,y,-110),Vector3(x,y,225))
      if not actual.is_empty():wz=minf(wz,actual.position.z)
     if not hit.is_empty() and not is_inf(wz):
      var gap=wz-hit.position.z;ming=minf(ming,gap);maxg=maxf(maxg,gap);n+=1
   req(n==55 and ming>29 and maxg<108,"true headboard to original plaster skin in 55 distinct sections "+level+"/"+mlev)
   req(ming-110.<0 and maxg-110.<0,"wrong 110mm move into wall rejected "+level+"/"+mlev)
   var mugmesh=cup.get_node(mlev) as MeshInstance3D;var mug=soup(mugmesh);var mmin=999.;var mmax=-999.;var mc=0
   for i in range(29):
    var a=(i+.471)*TAU/29;var pp=mugmesh.global_transform*Vector3(.02725*cos(a),0,.02725*sin(a));var origin=Vector3(pp.x*1000.,0,pp.z*1000.)
    var face=tab.intersect_segment(origin+Vector3.UP*800.,origin+Vector3.UP*410.);var foot=mug.intersect_segment(origin+Vector3.UP*410.,origin+Vector3.UP*590.)
    if not face.is_empty() and not foot.is_empty():
     var g=foot.position.y-face.position.y;mmin=minf(mmin,g);mmax=maxf(mmax,g);mc+=1
   req(mc==29 and maxf(absf(mmin),absf(mmax))<.075,"actual ceramic sole on true table, 29 sites "+level+"/"+mlev)
   jointly+=mc;report[level+"/"+mlev]={"true_wood_plaster_sections":n,"headboard_wall_clearance_mm":[ming,maxg],"bed_table_gap_mm":bedgap,"mug_foot_sections":mc,"ceramic_gap_mm":[mmin,mmax]}
 var cap=CapsuleShape3D.new();cap.radius=.30;cap.height=1.76;var pq=PhysicsShapeQueryParameters3D.new();pq.shape=cap;pq.collision_mask=1;var clear=0
 for i in range(85):
  pq.transform=Transform3D(Basis.IDENTITY,Vector3(-.02,.91,-.36-i*.024))
  if d.intersect_shape(pq,8).is_empty():clear+=1
 req(clear==85,"85 actual standing-capsule placements along open bedside aisle")
 pq.transform=Transform3D(Basis.IDENTITY,Vector3(-.34,.91,-1.3));req(not d.intersect_shape(pq,8).is_empty(),"wrong inward route clips real bed")
 pq.transform=Transform3D(Basis.IDENTITY,Vector3(.26,.91,-1.3));req(not d.intersect_shape(pq,8).is_empty(),"wrong outward route clips original outgoing plaster wall")
 var down=PhysicsRayQueryParameters3D.create(Vector3(-.02,.17,-1.7),Vector3(-.02,-.25,-1.7),1)
 req(d.intersect_ray(down).is_empty(),"explicit absence of authored floor; do not claim grounded walking")
 var j={"passed":errors.is_empty(),"checks":c,"failures":errors,"engine":Engine.get_version_info().string,"actual_receiver":report,"total_ceramic_contacts":jointly,"open_side_aisle_samples":clear,"scope":"Detached real A-CORNER-002 + two A-INT-003 inward plain plaster returns; complete Mere/Tressa/Rook production resources. Module has no authored floor. Standing shape clearance only, not a walk/nav match, in-map placement, target GPU or proof of a finished apartment."}
 var ar=OS.get_cmdline_user_args();if ar.size()>0:
  var fd=FileAccess.open(ar[0],FileAccess.WRITE);fd.store_string(JSON.stringify(j,"  ")+"\n");fd.close()
 print("MERE_ACTUAL_PLASTER_CORNER ",JSON.stringify(j));ob.free();quit(0 if errors.is_empty() else 3)
