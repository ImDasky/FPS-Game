extends SceneTree
var errors: Array[String] = []
func check(b: bool,m: String) -> void:
	if not b: errors.append(m)
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var p:="res://material/MAT_URB_ServiceEnamel_Rolled_003.tres"
	var mat:=load(p) as ShaderMaterial
	check(mat!=null, "native ShaderMaterial missing")
	if mat==null:
		print(JSON.stringify(errors));quit(1);return
	var sh:=mat.shader
	check(sh!=null and sh.get_mode()==Shader.MODE_SPATIAL,"native spatial shader")
	var names: Array[String] = []
	if sh!=null:
		for u in sh.get_shader_uniform_list(): names.append(u.name)
	for a in ["binder_colour","tiles_per_uv","relief_strength","roughness_bias"]:
		check(a in names,"uniform missing "+a)
	check(mat.resource_name.contains("0.384"),"authored physical scale label")
	var sibling:=mat.duplicate(false) as ShaderMaterial
	sibling.set_shader_parameter("roughness_bias",0.035)
	sibling.set_shader_parameter("tiles_per_uv",3.0)
	check(sibling.shader==sh and mat.get_shader_parameter("tiles_per_uv")==1.0 and sibling.get_shader_parameter("tiles_per_uv")==3.0,"isolated material controls without shader duplication")
	var couple: Array[MeshInstance3D] = []
	for side in 2:
		var tile:=MeshInstance3D.new();var plane:=PlaneMesh.new()
		plane.size=Vector2(0.384,0.384)
		tile.mesh=plane;tile.material_override=mat
		tile.position.x=0.384*side;root.add_child(tile);couple.append(tile)
	check(is_equal_approx(couple[1].position.x-couple[0].position.x,0.384) and couple[0].get_active_material(0)==couple[1].get_active_material(0),"two abutting metric swatches share exact material")
	print("K_PAINTED_003_NATIVE "+JSON.stringify({"pass":errors.is_empty(),"errors":errors,"class":mat.get_class(),"features":names,"engine":Engine.get_version_info().string,"mode":"headless resource + native shader parse and 2-plane fit, not rendered pixels","identical_shared_shader":sibling.shader==sh}))
	quit(0 if errors.is_empty() else 1)
