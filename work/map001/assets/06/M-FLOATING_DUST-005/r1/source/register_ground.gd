extends SceneTree
func _initialize():go.call_deferred()
func go():
 var p=load("res://henshaw/PF_Map001_Henshaw_Linked_Streets.tscn").instantiate()
 root.add_child(p)
 await physics_frame;await physics_frame
 var space=root.world_3d.direct_space_state
 var rows=[]
 for ix in range(51):
  for iz in range(51):
   var x=3.5+ix*.05;var z=-6.7+iz*.05
   var q=PhysicsRayQueryParameters3D.create(Vector3(x,1,z),Vector3(x,-.4,z))
   var a=space.intersect_ray(q)
   if not a.is_empty():rows.append([x,z,a.position.y,str(p.get_path_to(a.collider))])
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(rows)+"\n");f.close()
 print("QUAYMERE_REGISTER ",rows.size());quit(0)
