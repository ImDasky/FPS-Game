extends SceneTree
func _initialize():
 var r=load("res://work/map001/assets/04/F-DAMAGED_CARDBOARD-002/r4/production/F-DAMAGED_CARDBOARD-002.tscn").instantiate();var arrs={};var bytes_by_tier={"Near":0,"Far":0};var textures={}
 for child in r.get_children():
  var tier=child.name.split("_")[0];var a=child.mesh.surface_get_arrays(0);var counts={};var bytes=0
  for el in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
   if a[el]==null:continue
   var b=a[el].to_byte_array().size();counts[str(el)]=b;bytes+=b
  arrs[child.name]={"surface_count":child.mesh.get_surface_count(),"decoded_attribute_bytes":counts,"attribute_bytes_total":bytes};bytes_by_tier[tier]+=bytes
  var mat=child.material_override as StandardMaterial3D
  for tex in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture]:
   if textures.has(tex.resource_path.get_file()):continue
   var image=tex.get_image();textures[tex.resource_path.get_file()]={"w":image.get_width(),"h":image.get_height(),"godot_Format_enum":image.get_format(),"mip_levels_after_base":image.get_mipmap_count(),"decoded_mip_chain_bytes":image.get_data().size()}
 var sum=0
 for z in textures.values():sum+=z.decoded_mip_chain_bytes
 print("HARROW_BYTES ",JSON.stringify({"scope":"Measured detached Godot 4.8 actual decoded mesh arrays and complete native decoded textures with mip chains. Not driver VRAM, observed drawcalls, frame time or multiplayer cost.","mesh_arrays":arrs,"bytes_per_tier":bytes_by_tier,"textures":textures,"all_unique_decoded_texture_bytes_with_mips":sum}));r.free();quit()
