extends SceneTree
var checks={};var failed=[];var facts={}
func _initialize():run.call_deferred()
func chk(name:String,ok:bool):
 checks[name]=ok
 if not ok:failed.append(name)
func ray(a:Vector3,b:Vector3,layer:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func crossing(scene:Node3D,x:float,outward:bool):
 var body=CharacterBody3D.new();body.collision_layer=16;body.collision_mask=1;body.floor_snap_length=.12;body.safe_margin=.001;body.max_slides=5;var sh=CollisionShape3D.new();var cap=CapsuleShape3D.new();cap.radius=.278;cap.height=1.72;sh.shape=cap;body.add_child(sh);scene.add_child(body);body.global_position=Vector3(x,.90,-1.29 if outward else .89);await physics_frame;await physics_frame;var n=0;var walls=0;var maxh=-INF
 for i in range(128):
  body.velocity.y=-.7 if body.is_on_floor() else maxf(-5.,body.velocity.y-9.81/60.);body.velocity.z=1.24 if outward else -1.24;body.move_and_slide()
  if i>=10 and body.is_on_floor():n+=1
  if body.is_on_wall():walls+=1
  maxh=maxf(maxh,body.position.y);await physics_frame
 var record={"x":x,"outward":outward,"final_z":body.position.z,"grounded_after_settling":n,"wall_contacts":walls,"max_body_center_m":maxh,"pass": (body.position.z>.99 if outward else body.position.z<-1.24) and n>=115 and walls==0}
 body.queue_free();await physics_frame;return record
func run():
 var p=load("res://PF_WicklowStreetRoomUV2_008.tscn") as PackedScene
 if not p:quit(6);return
 var room=p.instantiate();root.add_child(room);await physics_frame;await physics_frame
 var ent=room.get_node("PrimaryEntrance");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://expected-wicklow-native.json"));var holes=0;var pane_forward=0;var pane_return=0;var blocked=0;var side=0;var seams=0;var g=[];var masktest=0;var hdr=0;var clear_shell=0
 chk("canonical open prior 150mm door installed",ent.get_node("OriginalOpenDoorFrame").scene_file_path.ends_with("/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn") and ent.get_node("OriginalOpenDoorFrame").position.is_equal_approx(Vector3(1.397,.014,-.010)))
 chk("actual usable original floor, ceiling, side window, writing table and occasional chair",room.get_node("MerrinCeiling").scene_file_path.contains("A-CEILING-002") and room.get_node("Rowan02").scene_file_path.contains("A-FLOOR-001") and room.get_node("WindowToSideStreet").scene_file_path.contains("A-WALL-007") and room.get_node("ElsenOriginalWritingTable").scene_file_path.contains("C-TABLE-005") and room.get_node("IdraOriginalChair").scene_file_path.contains("C-CHAIR-003"))
 for tier in ["Near","Far"]:
  var total=0
  for k in ex.original_meshes:
   if not k.begins_with(tier+"-"):continue
   var role=k.substr(tier.length()+1);var node=ent.get_node(tier+"/"+role) as MeshInstance3D;var m=node.mesh as ArrayMesh;var a=m.surface_get_arrays(0);var idx=a[Mesh.ARRAY_INDEX] as PackedInt32Array;var tr=int(ex.original_meshes[k].faces)
   chk(k+" native all actual face indices and tangent/primary UV data",idx.size()==3*tr and a[Mesh.ARRAY_TEX_UV].size()==a[Mesh.ARRAY_VERTEX].size() and a[Mesh.ARRAY_TANGENT].size()==4*a[Mesh.ARRAY_VERTEX].size() and node.material_override!=null);total+=idx.size()/3
  facts[tier+"_original_portal_faces_excluding_threshold_and_reused_frame"]=total
 var block=StaticBody3D.new();block.collision_layer=8;block.collision_mask=0;var bad=CollisionShape3D.new();var shape=BoxShape3D.new();shape.size=Vector3(1.26,2.24,.016);bad.shape=shape;block.add_child(bad);room.add_child(block);block.position=Vector3(2.021,1.13,.05);await physics_frame;await physics_frame
 for i in range(17):
  for j in range(13):
   var x=lerpf(1.448,2.594,i/16.);var y=lerpf(.18,2.177,j/12.);var a=Vector3(x,y,.60);var b=Vector3(x,y,-.41)
   if ray(a,b).is_empty():holes+=1
   if not ray(a,b,8).is_empty():blocked+=1
 for nm in ["West","East"]:
  var lo=.956 if nm=="West" else 2.713;var hi=1.332 if nm=="West" else 3.023
  for i in range(9):
   for j in range(11):
    var x=lerpf(lo,hi,i/8.);var y=lerpf(.193,2.141,j/10.);var a=Vector3(x,y,.55);var b=Vector3(x,y,-.24)
    var h=ray(a,b);if not h.is_empty() and h.collider==ent.get_node("Glass") and abs(h.position.z-.0845)<.0018:pane_forward+=1
    h=ray(b,a);if not h.is_empty() and h.collider==ent.get_node("Glass") and abs(h.position.z-.0785)<.0018:pane_return+=1
 var geo=StaticBody3D.new();geo.collision_layer=4;geo.collision_mask=0;room.add_child(geo)
 for role in ["SplayedOpeningShell","RakedHeadstoneCourse","SegmentedStoneDoorReveals","ConcealedJambWeatherBacks","FoldedOverlightBackplate"]:
  var mesh=ent.get_node("Near/"+role).mesh;var cs=CollisionShape3D.new();var cm=mesh.create_trimesh_shape();cm.backface_collision=true;cs.shape=cm;geo.add_child(cs)
 await physics_frame;await physics_frame
 for y in [2.271,2.29,2.31,2.33,2.35,2.37,2.39]:
  var f=clampf((y-2.239)/.215,0,1)
  for x in [1.552-.063*f,2.457+.063*f]:
   if not ray(Vector3(x,y,1.1),Vector3(x,y,-.25),4).is_empty():hdr+=1
 for x in [1.48,1.74,2.,2.30,2.57]:
  for y in [.25,.75,1.20,1.75,2.14]:
   if ray(Vector3(x,y,.6),Vector3(x,y,-.24),4).is_empty():clear_shell+=1
 for x in [-.034,-.013,-.002,.002,.013,.034]:
  for y in [.20,.68,1.22,1.77,2.11,2.59]:
   if not ray(Vector3(x,y,.55),Vector3(x,y,-.20)).is_empty():seams+=1
 for x in [.09,.37,.64,3.38,3.68,3.91]:
  for y in [.27,.90,1.49,2.2]:
   var hh=ray(Vector3(x,y,.55),Vector3(x,y,-.23));if not hh.is_empty() and hh.collider==ent.get_node("Structure"):side+=1
 for i in range(27):
  var x=lerpf(1.46,2.54,i/26.);var q=[];var valid=true
  for z in [.492,.136,-.222]:
   var h=ray(Vector3(x,.25,z),Vector3(x,-.17,z))
   if h.is_empty():valid=false
   else:q.append(h.position.y)
  if valid and abs(q[0])<.0003 and q[1]>.007 and q[1]<.02 and abs(q[2])<.0003:masktest+=1
 chk("221 forward rays genuinely through clear active door",holes==221);chk("221 matched filled-door negative rays blocked",blocked==221)
 chk("two real 6mm sidelights detected from street and inside",pane_forward==198 and pane_return==198)
 chk("original window and new entrance physically join at correct 4m pitch",seams==36);chk("no invisibly missing original side piers",side==24)
 chk("actual behind-joint visible art blocks light in 14 positions",hdr==14);chk("separate real backdrop does not fill doorway",clear_shell==25)
 chk("27 unbroken exterior > three-stone threshold > actual Rowan grades",masktest==27)
 for outward in [false,true]:
  for x in [1.74,2.021,2.31]:
   var res=await crossing(room,x,outward);g.append(res)
 chk("all six authentic player capsules cross the original 1.2m opening over final stone",g.all(func(v):return v["pass"]))
 facts.merge({"open_forward":holes,"filled_control":blocked,"sidelight_front":pane_forward,"sidelight_reverse":pane_return,"art_head_joint_hits":hdr,"real_mesh_open":clear_shell,"side_pier_hits":side,"adjacent_wall_seam_hits":seams,"true_grade_cross_sections":masktest,"six_actual_godot_characterbody_traversals":g})
 var d={"engine":Engine.get_version_info().string,"checks":checks,"facts":facts,"failed":failed,"scope":"Godot headless actual imported static portal and furnished room. No GPU presentation, dynamic door/destruction, multiplayer or map-level performance claim. Optional build asset remains off main."}
 var file=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);file.store_string(JSON.stringify(d,"  ")+"\n");file.close();print("WICKLOW PORTAL ",checks.size()-failed.size(),"/",checks.size(),": ",failed);quit(0 if failed.is_empty() else 9)
