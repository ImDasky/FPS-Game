extends SceneTree
## Original draft01 direct material control, active draft02 actual diagnostic scene. No attempt to execute old known parse-invalid scene or render GPU.
const B="res://work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-001/"
func _initialize()->void:call_deferred("_run")
func sha_bytes(x:PackedByteArray)->String:
 var c=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(x);return c.finish().hex_encode()
func tex(t:Texture2D)->Dictionary:
 var i=t.get_image();assert(i!=null)
 return {"resource_path":t.resource_path,"identity":t.get_instance_id(),"width":i.get_width(),"height":i.get_height(),"native_mipmap_count":i.get_mipmap_count(),"decoded_all_mip_data_sha256":sha_bytes(i.get_data())}
func _run()->void:
 var rec=[]
 var p=load(B+"draft02-explicit-shader-mip-guard/native/PF_URB_PaleMasonryTrimAtlas_ActualSharedDiagnostic_001.tscn").instantiate()
 root.add_child(p)
 for pair in [["Near","Near"],["Raw","RawControl"]]:
  var old=load(B+"draft01/native/MAT_URB_PaleMasonryTrimAtlas_"+pair[0]+"_001.tres")
  var node=p.get_node(pair[1]) as MeshInstance3D
  var active=node.material_override
  assert(old is StandardMaterial3D and active is ShaderMaterial)
  var atex=[tex(old.albedo_texture),tex(old.normal_texture),tex(old.roughness_texture)]
  var btex=[tex(active.get_shader_parameter("atlas_color")),tex(active.get_shader_parameter("atlas_normal")),tex(active.get_shader_parameter("atlas_orm"))]
  rec.append({"role":pair[0],"old_direct_material_path":old.resource_path,"old_direct_material_type":old.get_class(),"old_filter_enum":old.texture_filter,"active_material_path":active.resource_path,"active_material_type":active.get_class(),"active_shader_path":active.shader.resource_path,"active_guarded_max_lod":active.get_shader_parameter("guarded_max_lod"),"active_mesh_resource_path":node.mesh.resource_path,"active_mesh_surfaces":node.mesh.get_surface_count(),"old_texture_roles":atex,"active_texture_roles":btex})
 var report={"scope":"Actual loaded prior d01 direct material and d02 guarded scene resource identity. Imported texture mip data measured, guard parameter actual CPU native; no GPU sample or optical claim. Original d01 known parse-invalid scene deliberately not run.","engine":Engine.get_version_info().string,"records":rec}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(report));f.close()
 print("ACTUAL_TRIM_ACTIVE_REVISION_NATIVE_ROLES ",rec.size());quit()
