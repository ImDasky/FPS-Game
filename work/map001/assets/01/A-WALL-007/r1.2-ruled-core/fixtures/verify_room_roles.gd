extends SceneTree
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3):
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func run():
 var sc=load("res://PF_RidgemereActualStreetInspection_007.tscn") as PackedScene;if not sc:quit(3);return
 var all=sc.instantiate();root.add_child(all);await physics_frame;await physics_frame
 var facts={};var g=0;var w=0;var ceiling=0;var bay=0;var cams=0
 for p in ["Front","WestExtension","Back","Left","Right"]:
  if all.get_node(p).get_node("Glazing").get_child_count()==4:bay+=1
 for p in ["PlayerStreet","PlayerInside","SillDetail"]:
  var cam=all.get_node(p) as Camera3D
  if cam and absf(cam.global_transform.basis.determinant()-1)<.001 and cam.near<=.0251:cams+=1
 for i in range(15):
  for j in range(15):
   var x=.22+3.56*i/14.;var z=-3.78+3.56*j/14.;var hit=ray(Vector3(x,.12,z),Vector3(x,-.12,z));if not hit.is_empty() and absf(hit.position.y)<.00015:g+=1
   hit=ray(Vector3(x,2.65,z),Vector3(x,3.30,z));if not hit.is_empty() and hit.position.y>2.90 and hit.position.y<3.18:ceiling+=1
 for i in range(31):
  var x=.05+3.90*i/30.;var hit=ray(Vector3(x,.13,.63),Vector3(x,-.08,.63));if not hit.is_empty() and absf(hit.position.y)<.0001 and hit.collider==all.get_node("Sidewalk/WalkGrade"):w+=1
 var c=all.get_node("PlayerStreet") as Camera3D;var dir=-c.global_transform.basis.z;var aim=(Vector3(1.99,1.63,.12)-c.global_position).normalized();var ang=rad_to_deg(dir.angle_to(aim))
 var report={"native":Engine.get_version_info().string,"actual_instantiated_sash_bays":bay,"frame_camera_fixtures":cams,"primary_eye_at_m":[c.position.x,c.position.y,c.position.z],"camera_axis_error_deg":ang,"original_Rowan_ground_hits":g,"actual_sidewalk_ground_hits":w,"original_Merrin_soffit_or_real_aperture":ceiling,"ceiling_expected_one_center_hole":true,"scope":"Actual Godot native room/camera and collision; no display, pixel output or performance claim.","pass":bay==5 and cams==3 and ang<.02 and g==225 and w==31 and ceiling>=223}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close();print("RIDGEMERE assembled native ",report);quit(0 if report["pass"] else 4)
