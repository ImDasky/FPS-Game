extends SceneTree
## Supplementary actual loaded-scene camera only; original archived source scene and cameras unmodified.
func ar(v:Vector3):return [v.x,v.y,v.z]
func _initialize():go.call_deferred()
func go():
 var room=load("res://henshaw/PF_Map001_Henshaw_Linked_Streets.tscn").instantiate();root.add_child(room)
 var group=load("res://validation/civic_group/PF_URB_HenshawCivicAccessories_Validation001.tscn").instantiate();room.add_child(group);group.position=room.get_node("RightFootway0").global_position
 await physics_frame;await physics_frame
 var cam=Camera3D.new();cam.name="ActualGroupOverviewEye";room.add_child(cam);cam.position=Vector3(2.75,1.62,-10.20);cam.look_at(Vector3(5.39,.98,-9.80),Vector3.UP);cam.fov=rad_to_deg(2.*atan((36./(2.*24.))/(640./384.)));cam.near=.02;cam.far=80.
 var t=cam.global_transform
 var evidence={"scope":"Actual supplementary native diagnostic camera registration; original loaded receiver and source accessory group; no changes to original geometry or scene.","engine":Engine.get_version_info().string,"name":cam.name,"camera":{"transform":[ar(t.basis.x),ar(t.basis.y),ar(t.basis.z),ar(t.origin)],"vertical_fov":cam.fov,"near":cam.near,"far":cam.far}}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(evidence,"  ")+"\n");f.close();quit()
