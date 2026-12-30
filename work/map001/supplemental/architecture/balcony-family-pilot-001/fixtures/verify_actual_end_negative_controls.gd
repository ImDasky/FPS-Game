extends SceneTree
func _initialize():go.call_deferred()
func go():
 var scene=load("res://PF_BalconyFamilyActualReceiverR11Axis.tscn").instantiate();root.add_child(scene);var records={};var failed=[]
 for spec in [["Test1","Westmere_left",2.,.95,-1.,1.15],["Test1","Westmere_right",2.,.95,1.,2.85],["Test2","Kingsmere_left",.95,1.,-1.,.25],["Test2","Kingsmere_right",7.05,1.,1.,7.75]]:
  var group=scene.get_node(spec[0]);var b=load("res://player/relay_player.tscn").instantiate();b.local_input_enabled=false;group.add_child(b);b.position=Vector3(spec[2],.03,spec[3]);await physics_frame;await physics_frame
  var grounded=0
  for j in range(110):
   b.step_motion(1./60.,Vector2(spec[4],0));await physics_frame
   if b.is_on_floor():grounded+=1
  var ok=(b.position.x>float(spec[5]) if float(spec[4])<0 else b.position.x<float(spec[5]))and absf(b.position.y)<.08 and grounded>=105
  records[spec[1]]={"actual_final_player":[b.position.x,b.position.y,b.position.z],"observed_grounded":grounded,"pass":ok}
  if not ok:failed.append(spec[1])
  b.queue_free();await process_frame;await physics_frame
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Actual opposite game-art side rail / optional terminal collider stops unchanged original controller in detached fixture; not real guard safety.","checks":records,"failed":failed},"  ")+"\n");f.close();print("ACTUAL SIDE END NEGATIVES ",records.size()-failed.size(),"/",records.size());quit(0 if failed.is_empty()else 6)
