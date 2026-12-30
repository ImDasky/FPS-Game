extends SceneTree
func _initialize():go.call_deferred()
func go():
 var s=load("res://PF_BalconyFamilyActualReceiverR11.tscn").instantiate();root.add_child(s);var st=s.get_node("Test3/OriginalRotatedStair");var fl=s.get_node("Test3/OriginalLowerFloor")
 print("ACTUAL ",st.global_transform," TOP ",st.global_transform*Vector3(1,.5,-2)," LOWER ",fl.global_transform*Vector3(1,0,1))
 st.rotation_degrees.y=90
 print("EXPLICIT ",st.global_transform," TOP ",st.global_transform*Vector3(1,.5,-2))
 quit()
