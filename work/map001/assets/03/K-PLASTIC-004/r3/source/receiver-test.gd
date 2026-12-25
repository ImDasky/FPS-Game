extends SceneTree
const GRAFT="%%P%%"
var err:Array[String]=[]
func ck(v:bool,s:String)->void:
	if not v:err.append(s)
func _init()->void:call_deferred("run")
func savej(n:String,o)->void:
	var f:=FileAccess.open("user://"+n,FileAccess.WRITE);f.store_line(JSON.stringify(o))
func mesh_entries(m:Mesh)->Array:
	var rows=[]
	for j in m.get_surface_count():
		var a=m.surface_get_arrays(j);var pp:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX];var p=[];var n=[];var u=[];var ids=[]
		for k in pp.size():p.append([pp[k].x,pp[k].y,pp[k].z]);n.append([nn[k].x,nn[k].y,nn[k].z]);u.append([uv[k].x,uv[k].y])
		for k in range(0,ii.size(),3):ids.append([ii[k],ii[k+1],ii[k+2]])
		var mat:Material=m.surface_get_material(j);rows.append({"p":p,"n":n,"uv":u,"indices":ids,"actual_material":mat.resource_path,"actual_bound_material":mat.resource_name})
	return rows
func run()->void:
	var pack:PackedScene=load("res://receiver/D-SIDEWALK-003.tscn");var d=pack.instantiate();d.create_walk_proxy=false;root.add_child(d)
	var near:MeshInstance3D=d.get_node("Near");var far:MeshInstance3D=d.get_node("Far");ck(near.mesh.get_surface_count()==3 and far.mesh.get_surface_count()==3,"true native donor surfaces");ck(not d.has_node("WalkGrade"),"no new gameplay collider in receiving study")
	var polymer=load(GRAFT+"PF_URB_RibbedGraphite_004_Witness.tscn").instantiate();polymer.length_m=.650;polymer.repeats=12;polymer.position=Vector3(1.915,.1021,-3.555);root.add_child(polymer);ck(is_equal_approx(polymer.mesh.get_aabb().size.x,.072) and is_equal_approx(polymer.mesh.get_aabb().size.z,.65),"new receiving parameterization actual")
	savej("receiver-near.json",mesh_entries(near.mesh));savej("receiver-far.json",mesh_entries(far.mesh));savej("strip65cm.json",mesh_entries(polymer.mesh))
	var pm:StandardMaterial3D=polymer.mesh.surface_get_material(0);var ground:Material=near.mesh.surface_get_material(1);ck(pm.resource_path.begins_with(GRAFT) and ground.resource_path=="res://MAT_URB_Curb_Limestone.tres","independent material and relocated refs resolved")
	var pins=JSON.parse_string(FileAccess.get_file_as_string("res://source-pins.json"));var arr=[]
	for name_ in ["receiver-near.json","receiver-far.json","strip65cm.json"]:arr.append([name_,FileAccess.get_sha256("user://"+name_)])
	var report={"id":"K-PLASTIC-004","engine":Engine.get_version_info().string,"donor":"D-SIDEWALK-003 R2 original generator incl. actual stone/concrete material native library dependencies; detached receiving test only.","placement_origin":[1.915,.1021,-3.555],"source_pins":pins,"native_geometry_pins":arr,"actual_material":pm.resource_path,"actual_stone":ground.resource_path,"errors":err,"pass":err.is_empty()};savej("receive.json",report);d.free();polymer.free();print(report.pass);quit(0 if err.is_empty() else 2)
