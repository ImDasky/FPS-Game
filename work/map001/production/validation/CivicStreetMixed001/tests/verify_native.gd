extends SceneTree
var ok_count=0
var failures=[]
func ck(ok:bool,label:String)->void:
 if ok:ok_count+=1
 else:failures.append(label)
func ray(h:Node3D,x:float,z:float)->Dictionary:
 return h.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.60,z),Vector3(x,-.20,z),1))
func y(h:Node3D,x:float,z:float)->float:
 var v=ray(h,x,z)
 return -999. if v.is_empty() else v.position.y
func run()->void:
 var a=load("res://assembly/PF_Map001_CivicStreetMixed001.tscn").instantiate();root.add_child(a)
 await process_frame;await physics_frame;await physics_frame
 var original_walk=load("res://D-SIDEWALK-001.tscn").instantiate()
 var original_curb=load("res://D-CURB-001.tscn").instantiate()
 var original_road=load("res://D-ROAD-001.tscn").instantiate()
 ck(a.get_node("WalkCenter/WalkGrade/Grade").shape==original_walk.get_node("WalkGrade/Grade").shape,"exact original central walk static grade preserved")
 ck(a.get_node("GlenwickAfter/WalkGrade/Grade").shape==original_walk.get_node("WalkGrade/Grade").shape,"exact Glenwick inherited original stock collider not doubled")
 ck(a.get_node("CurbCenter/CurbBody/GradeProfile").shape==original_curb.get_node("CurbBody/GradeProfile").shape,"unchanged exact original curb native collider")
 ck(not a.get_node("GlenwickAfter/Near").visible and not a.get_node("GlenwickAfter/Far").visible,"hidden original uncut visual receiver under native Glenwick replacement")
 var w=a.get_node("WickmarshCenter")
 ck(w.position.is_equal_approx(Vector3(0,0,-4)) and absf(w.rotation.y-PI)<.00001,"exact Wickmarsh original retained scene transform")
 ck(w.get_node("EntrySnap").global_position.is_equal_approx(Vector3(-4,0,-4)) and w.get_node("ExitSnap").global_position.is_equal_approx(Vector3(-4,0,0)),"actual original rotated stock-compatible scene snap interfaces")
 var src_counts={}
 for tier in ["Near","Far"]:
  var wm=w.get_node(tier).find_children("*","MeshInstance3D",true,false)
  ck(wm.size()==7,"exact retained Wickmarsh six source bodies plus actual single rain lens")
  ck(w.get_node(tier).find_child("PhysicalRainLens",true,false)!=null,"actual R2 rain plane exists")
  var count=0
  for n:MeshInstance3D in wm:
   for s in range(n.mesh.get_surface_count()):
    count+=int(n.mesh.surface_get_array_len(s));ck(n.get_surface_override_material(s)!=null,"actual Wickmarsh material override intact")
   var begin=20. if tier=="Far" else 0.;var end=0. if tier=="Far" else 20.
   ck(n.visibility_range_begin==begin and n.visibility_range_end==end,"actual original road tier visibility ranges unchanged")
  src_counts["Wickmarsh_"+tier]=count
  var gm=a.get_node("GlenwickAfter/ActualGrilleReceiverVisuals/"+tier).find_children("*","MeshInstance3D",true,false)
  ck(gm.size()==4,"exact actual Glenwick role set (cut slab, joint, recess, grate)")
  for n:MeshInstance3D in gm:
   ck(n.get_surface_override_material(0)!=null,"actual Glenwick material source intact")
   ck(n.visibility_range_begin==(20. if tier=="Far" else 0.) and n.visibility_range_end==(0. if tier=="Far" else 20.),"actual Glenwick original LOD bound")
  for k in ["Marshfold0","Marshfold1"]:
   var ms=a.get_node(k+"/"+tier).find_children("*","MeshInstance3D",true,false)
   ck(ms.size()==1,"one actual source native Marshfold body")
   var n:MeshInstance3D=ms[0]
   ck(n.mesh.surface_get_array_index_len(0)/3==(2648 if tier=="Near" else 1152),"actual existing Marshfold geometry unchanged")
   ck(n.visibility_range_begin==(15. if tier=="Far" else 0.) and n.visibility_range_end==(0. if tier=="Far" else 15.),"actual original Marshfold independent LOD bounds")
   ck(a.get_node(k+"/StaticGameCollision/ArtMeshCollision").shape is ConcavePolygonShape3D,"actual native static far art collider")
 original_walk.free();original_curb.free();original_road.free()
 var seam_count=0
 for zz in [0.,-4.]:
  for x in [-7.90,-6.00,-4.00,-2.10,-.58,-.36,-.15,-.02, .027,.10,.19,.205,.50,1.2,1.8]:
   var y1=y(a,x,zz+.0005);var y2=y(a,x,zz-.0005)
   var ok=y1>-900 and y2>-900 and absf(y1-y2)<.002
   ck(ok,"actual original native longitudinal join "+str(x)+" "+str(zz)+" "+str(y1)+" "+str(y2));seam_count+=int(ok)
 var gutter_curbs=0
 var step_min=1000.;var step_max=-1000.
 for i in range(101):
  var zz=-3.98+3.96*i/100.
  var a0=y(a,-.0002,zz);var b0=y(a,.0002,zz)
  var ok=a0>-900 and b0>-900 and b0-a0>.025 and b0-a0<.16
  ck(ok,"actual native raised curb step, no floor gap")
  step_min=minf(step_min,b0-a0);step_max=maxf(step_max,b0-a0);gutter_curbs+=int(ok)
 var walk_curbs=0
 for z0 in [-4.,0.]:
  for i in range(71):
   var zz=z0-3.98+3.96*i/70.
   var a0=y(a,.1998,zz);var b0=y(a,.2002,zz)
   var ok=a0>-900 and b0>-900 and absf(a0-b0)<.002
   ck(ok,"actual original native curb-to-walk and adjacent grate receiver join")
   walk_curbs+=int(ok)
 var art=0
 for rot in [PI/2.,PI]:
  for i in range(13):
   var theta=rot+.045+(PI/2.-.09)*i/12.
   for rho in [.430,.46,.48,.51,.530]:
    var v=y(a,.82+rho*cos(theta),-1.-rho*sin(theta));var valid=v>.28 and v<.33
    ck(valid,"actual original combined Marshfold static collision occupancy");art+=int(valid)
 var clear=0
 for i in range(105):
  var zz=3.95-11.90*i/104.
  for x in [1.05,1.26,1.45,1.90]:
   var v=y(a,x,zz);var valid=absf(v-.1)<.0003
   ck(valid,"actual native combined sidewalk clear outside art; Glenwick retains original grade");clear+=int(valid)
 var direct_joint={"native_curb_grade_at_original_visual_mortar":y(a,.0002,-2.),"native_gutter_grade_at_joint":y(a,-.0002,-2.),"scope":"same original stock collider remains raised even where exact original visual front mortar joint falls to zero at the lip"}
 var controllers=[]
 for x in [1.26,-2.0]:
  for d in [1.,-1.]:
   var p=load("res://player/relay_player.tscn").instantiate()
   p.local_input_enabled=false;a.add_child(p);p.position=Vector3(x,.25,2. if d>0 else -6.);await physics_frame
   for k in range(25):p.step_motion(1./60.,Vector2.ZERO);await physics_frame
   var z0=p.position.z;var grounded=0;var walls=0
   for k in range(123):
    p.step_motion(1./60.,Vector2(0,d));await physics_frame;grounded+=int(p.is_on_floor());walls+=int(p.is_on_wall())
   var delta=absf(p.position.z-z0);var valid=grounded==123 and walls==0 and delta>7.75 and absf(p.position.x-x)<.005
   ck(valid,"actual original controller unchanged across combined native road or sidewalk "+str(x)+" "+str(d)+" "+str(delta)+" "+str(grounded));controllers.append({"x":x,"direction":d,"ticks":123,"grounded":grounded,"wall_hits":walls,"advance_m":delta});p.free();await physics_frame
 var out={"status":"PASS" if failures.is_empty()else"FAIL","engine":Engine.get_version_info().string,"passed":ok_count,"failures":failures,"actual_source_runtime_vertex_counts":src_counts,"actual_native_longitudinal_seam_rays":seam_count,"actual_native_raised_curb_rays":gutter_curbs,"actual_native_raised_curb_step_mm_minmax":[step_min*1000,step_max*1000],"native_lateral_curb_walk_rays":walk_curbs,"actual_marshfold_art_occupancy_rays":art,"original_combined_native_clear_ground_rays":clear,"original_curb_visual_collision_difference":direct_joint,"original_controller_runs":controllers,"scope":"Exact native existing fixture, independent material and LOD body references, scoped collision/source mismatch measured separately. No native graphics or performance claim."}
 var f=FileAccess.open("res://assembly-native-results.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));print("ASSEMBLY ",ok_count," ",failures.slice(0,10));quit(int(not failures.is_empty()))
func _initialize()->void:call_deferred("run")
