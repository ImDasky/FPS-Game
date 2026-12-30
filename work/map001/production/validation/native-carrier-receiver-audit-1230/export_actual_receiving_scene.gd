extends SceneTree
var manifest={"scenes":{},"unique_mesh_resources":{}}
var paths={
 "kit":"res://work/map001/production/fixtures/material-kit-receiver-qa/PF_Map001_MaterialReceiverKit_QA.tscn",
 "linmere_relief":"res://work/map001/assets/03/L-WATER_DAMAGE-001/r1/production/PF_Linmere_TavernellReceiver.tscn",
 "crowhurst_r1_relief":"res://work/map001/assets/03/L-RUST_STAIN-001/r1/production/PF_Crowhurst_TavernellReceiver.tscn",
 "crowhurst_r11_relief":"res://work/map001/assets/03/L-RUST_STAIN-001/r11/production/PF_Crowhurst_TavernellReceiver.tscn",
 "hartward_relief":"res://work/map001/assets/03/L-DIRT_STAIN-001/r1/production/PF_Hartward_BramridgeReceiver.tscn",
 "bramridge_four_period":"res://work/map001/assets/03/K-CERAMIC_TILE-002/r12/production/PF_Bramridge_ActualFourPeriodVariantFixture.tscn",
 "linmere_flat_coupon":"res://work/map001/assets/03/L-WATER_DAMAGE-001/r1/production/PF_Linmere_Concrete040Receiver.tscn",
 "crowhurst_r11_flat_coupon":"res://work/map001/assets/03/L-RUST_STAIN-001/r11/production/PF_Crowhurst_Concrete040Receiver.tscn",
 "hartward_flat_coupon":"res://work/map001/assets/03/L-DIRT_STAIN-001/r1/production/PF_Hartward_Concrete040Receiver.tscn"}
func _initialize():
	call_deferred("run")
func xyz(v:Vector3):
	return [v.x,v.y,v.z]
func xf(t:Transform3D):
	return {"origin":xyz(t.origin),"basis_columns":[xyz(t.basis.x),xyz(t.basis.y),xyz(t.basis.z)]}
func inspect(n,s,res):
	var path=str(s.get_path_to(n));var rec={"node":path,"type":n.get_class()}
	if n is MeshInstance3D:
		var m=n.mesh
		assert(n.material_override!=null)
		rec.merge({"mesh_class":m.get_class(),"mesh_path":m.resource_path,"transform":xf(n.global_transform),"visible_tree":n.is_visible_in_tree(),"range_begin":n.visibility_range_begin,"range_end":n.visibility_range_end,"material":n.material_override.resource_path if n.material_override else ""})
		res.meshes.append(rec)
		if m is ArrayMesh:
			assert(m.get_surface_count()==1 and m.surface_get_primitive_type(0)==Mesh.PRIMITIVE_TRIANGLES)
			if !manifest.unique_mesh_resources.has(m.resource_path):
				var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var f:PackedInt32Array=a[Mesh.ARRAY_INDEX];var vb=v.to_byte_array();var fb=f.to_byte_array()
				assert(vb.size()==v.size()*12 and fb.size()==f.size()*4)
				var key="%02d"%manifest.unique_mesh_resources.size()
				FileAccess.open("res://mesh-"+key+".verts",FileAccess.WRITE).store_buffer(vb)
				FileAccess.open("res://mesh-"+key+".faces",FileAccess.WRITE).store_buffer(fb)
				manifest.unique_mesh_resources[m.resource_path]={"file_key":key,"vertices":v.size(),"indices":f.size()}
	elif n is CollisionShape3D:
		rec.merge({"shape_class":n.shape.get_class(),"transform":xf(n.global_transform),"disabled":n.disabled,"is_visible_geometry":false})
		if n.shape is BoxShape3D:rec["box_size"]=xyz(n.shape.size)
		res.colliders.append(rec)
	elif n is VisualInstance3D:
		res.other_visuals.append(rec)
	for c in n.get_children():inspect(c,s,res)
func run():
	for key in paths:
		var s=(load(paths[key]) as PackedScene).instantiate()
		assert(s!=null)
		root.add_child(s)
		var r={"path":paths[key],"meshes":[],"colliders":[],"other_visuals":[]}
		inspect(s,s,r);manifest.scenes[key]=r
		root.remove_child(s);s.free()
	manifest["engine"]=Engine.get_version_info().string
	FileAccess.open("res://native-receiver-geometry.json",FileAccess.WRITE).store_string(JSON.stringify(manifest,"  "))
	print("Actual receiving scenes ",manifest.scenes.size()," unique native indexed mesh resources ",manifest.unique_mesh_resources.size())
	quit()
