extends SceneTree
const MATERIAL_NAME := "Relay05_Stock_Cast_ProceduralBake"
var failures: Array[String] = []

func _initialize() -> void:
	call_deferred("run")

func bound_material(n: Node, rows: Array) -> void:
	if n is MeshInstance3D and n.mesh is ArrayMesh:
		var m: ArrayMesh = n.mesh
		for i in range(m.get_surface_count()):
			var material := m.surface_get_material(i) as StandardMaterial3D
			if material != null and material.resource_name == MATERIAL_NAME:
				rows.append([n, m, i, material])
	for c in n.get_children(true):
		bound_material(c, rows)

func read_native_texture(t: Texture2D, out: String, tag: String) -> Dictionary:
	if t == null:
		return {"present":false}
	var im := t.get_image()
	if im == null or im.is_empty():
		failures.append("No CPU image for "+tag)
		return {"present":true,"image_present":false}
	var info := {"present":true,"image_present":true,"texture_class":t.get_class(),
		"pixels":[im.get_width(),im.get_height()],"compressed_image":im.is_compressed(),
		"native_format":im.get_format(),"mipmap_count_excluding_base":im.get_mipmap_count(),
		"native_image_data_bytes":im.get_data().size(),"native_resource_name":t.resource_name}
	if im.is_compressed() or im.get_width()!=2048 or im.get_height()!=2048:
		failures.append("Not the uncompressed 2048 square probe: "+tag)
		return info
	# Convert only a readback copy to a canonical 8-bit representation; don't modify the imported resource.
	var cp := im.duplicate() as Image
	cp.convert(Image.FORMAT_RGBA8)
	var b: PackedByteArray = cp.get_data().slice(0,2048*2048*4)
	if b.size()!=2048*2048*4:
		failures.append("Incomplete level-zero image: "+tag)
		return info
	var leaf := tag+".rgba8"
	var f := FileAccess.open(out.path_join(leaf),FileAccess.WRITE)
	if f==null:
		failures.append("Cannot write private readback: "+tag)
		return info
	f.store_buffer(b)
	f.close()
	info.canonical_level0_dump = leaf
	return info

func inspect(arm: String, out: String) -> Dictionary:
	var scene := load("res://visual/"+arm+".glb") as PackedScene
	if scene == null:
		failures.append("Native import missing: "+arm)
		return {}
	var node := scene.instantiate()
	root.add_child(node)
	var rows := []
	bound_material(node, rows)
	if rows.size()!=1:
		failures.append("Expected a single bound baked material surface: "+arm)
		node.free()
		return {}
	var b: Array = rows[0]
	var mesh: ArrayMesh = b[1]
	var s: int = b[2]
	var mat: StandardMaterial3D = b[3]
	var arrays := mesh.surface_get_arrays(s)
	var pos: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var tangents: PackedFloat32Array = arrays[Mesh.ARRAY_TANGENT]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var ix: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var finite := true
	var tv_w := true
	var hand := {"positive":0,"negative":0}
	for i in range(pos.size()):
		finite=finite and pos[i].is_finite() and uv[i].is_finite() and normals[i].is_finite()
	if 4*pos.size()==tangents.size():
		for i in range(0,tangents.size(),4):
			finite=finite and is_finite(tangents[i]) and is_finite(tangents[i+1]) and is_finite(tangents[i+2]) and is_finite(tangents[i+3])
			tv_w=tv_w and absf(absf(tangents[i+3])-1.0)<0.0001
			hand["positive" if tangents[i+3]>0 else "negative"]+=1
	else:
		tv_w=false
	var slots := {"albedo":mat.albedo_texture,"roughness":mat.roughness_texture,"normal":mat.normal_texture}
	var ids := {}
	var image_reads := {}
	for k in slots:
		if slots[k]!=null: ids[slots[k].get_instance_id()]=true
		image_reads[k]=read_native_texture(slots[k],out,arm+"-"+k)
	var w := mat.albedo_color
	var res := {"surface_attached_material":mat.resource_name,"bound_mesh_node_name":b[0].name,
		"triangle_count":int(ix.size()/3.0),"uv0_pairs":uv.size(),"vertices":pos.size(),"normals":normals.size(),
		"tangent_scalars":tangents.size(),"finite_surface_basis":finite,"tangent_w_is_unit_signed":tv_w,
		"handedness_counts":hand,"distinct_texture_resources":ids.size(),
		"wiring":{"base_color_multiplier":[w.r,w.g,w.b,w.a],"roughness_factor":mat.roughness,
			"roughness_channel_enum":mat.roughness_texture_channel,
			"roughness_channel_is_green":mat.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN,
			"metallic_factor":mat.metallic,"normal_enabled":mat.normal_enabled,"normal_scale":mat.normal_scale,
			"texture_filter_enum":mat.texture_filter,"texture_repeat":mat.texture_repeat,
			"unlit":mat.shading_mode==BaseMaterial3D.SHADING_MODE_UNSHADED},
		"slot_images":image_reads}
	node.free()
	return res

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size()!=1:
		push_error("G54 needs a private output directory")
		quit(2)
		return
	var all := {}
	for arm in ["relay_cast_panel","swap","missing"]:
		all[arm]=inspect(arm,args[0])
	print("G54_RESULT=",JSON.stringify({"engine":Engine.get_version_info().string,"commit":Engine.get_version_info().hash,
		"arms":all,"failed_readbacks":failures}))
	quit(0 if failures.is_empty() else 1)
