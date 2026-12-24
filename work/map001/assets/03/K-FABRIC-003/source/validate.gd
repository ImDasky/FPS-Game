extends SceneTree
var issues:Array[String]=[]
func test(b:bool,k:String)->void:
	if not b: issues.append(k)
func _initialize() -> void: call_deferred("run")
func run() -> void:
	var m=load("res://material/MAT_URB_InsectScreen_PlainWeave_003.tres") as ShaderMaterial
	test(m!=null,"missing native material")
	if m==null: quit(1);return
	test(m.shader!=null and m.shader.get_mode()==Shader.MODE_SPATIAL,"not a spatial shader")
	var names:Array[String]=[]
	for x in m.shader.get_shader_uniform_list(): names.append(x.name)
	test("metres_per_uv" in names and "coating" in names and "finish_roughness" in names,"source shader parameters did not compile")
	test(m.get_shader_parameter("metres_per_uv")==Vector2(.14,.16),"native original metric UV range")
	var fixture:=PlaneMesh.new();fixture.size=Vector2(.14,.16);fixture.material=m
	var a:=MeshInstance3D.new();a.mesh=fixture;root.add_child(a)
	var b:=MeshInstance3D.new();b.mesh=fixture;b.position.x=.14;root.add_child(b)
	test(a.get_active_material(0)==b.get_active_material(0) and is_equal_approx(b.position.x,.14),"fixture fit or instancing")
	var bad=m.duplicate(false) as ShaderMaterial;bad.set_shader_parameter("metres_per_uv",Vector2(1,1));test(bad.get_shader_parameter("metres_per_uv")!=m.get_shader_parameter("metres_per_uv"),"scale control alias")
	var insert:=load("res://material/PF_URB_WindowScreen_Insert.tscn") as PackedScene
	test(insert!=null,"insert cannot be loaded")
	if insert==null: quit(1);return
	var small:=insert.instantiate() as MeshInstance3D;var wide:=insert.instantiate() as MeshInstance3D;root.add_child(small);root.add_child(wide)
	wide.set("pane_size_m",Vector2(.7,.8))
	var sq:=small.mesh as QuadMesh;var wq:=wide.mesh as QuadMesh
	var sf:=small.get_active_material(0) as ShaderMaterial;var wf:=wide.get_active_material(0) as ShaderMaterial
	test(sq!=null and wq!=null and sq!=wq and sq.size==Vector2(.14,.16) and wq.size==Vector2(.7,.8),"independent metre-based pane geometry")
	test(sf!=null and wf!=null and sf!=wf and sf.shader==wf.shader and sf.get_shader_parameter("metres_per_uv")==sq.size and wf.get_shader_parameter("metres_per_uv")==wq.size,"resizing fails to preserve physical pitch/other insert")
	test(small.find_children("*","CollisionObject3D",true,false).is_empty() and wide.find_children("*","CollisionObject3D",true,false).is_empty(),"unexpected gameplay collision")
	print("K_FABRIC_003_NATIVE "+JSON.stringify({"pass":issues.is_empty(),"errors":issues,"properties":names,"native_insert_sizes_m":[[.14,.16],[.7,.8]],"independent_native_insert_instances":2,"mode":"native detached resource + shared planar specimen only; not a Godot rendered composition"}))
	quit(0 if issues.is_empty() else 1)
