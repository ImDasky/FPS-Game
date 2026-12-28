extends SceneTree
func _initialize():call_deferred("go")
func go():
 var report={}
 for t in ["Near","Far"]:
  var doc=GLTFDocument.new();var st=GLTFState.new()
  var err=doc.append_from_file("res://SM_Avenwood_"+t+".glb",st)
  if err!=OK:printerr("glTF append failed ",t," ",err);quit(2);return
  var scene=doc.generate_scene(st);root.add_child(scene)
  var m=scene.find_child("F-WOOD-003_"+t,true,false)
  if m==null and scene is MeshInstance3D:m=scene
  if m==null:m=scene.find_children("*","MeshInstance3D",true,false)[0]
  var mesh=m.mesh;var data=mesh.surface_get_arrays(0);var idx=data[Mesh.ARRAY_INDEX];var mat=mesh.surface_get_material(0)
  var expected=10344 if t=="Near"else 5486
  if idx.size()!=expected*3 or mat==null or mat.albedo_texture==null or mat.roughness_texture==null or mat.normal_texture==null or mat.metallic!=0:printerr("unexpected glTF production channels ",t);quit(2);return
  var keys={"triangles":idx.size()/3,"native_imported_dimensions_m":str(mesh.get_aabb().size)}
  for ch in ["albedo","roughness","normal"]:
   var tex=mat.get(ch+"_texture");var img=tex.get_image();img.convert(Image.FORMAT_RGBA8)
   var md=HashingContext.new();md.start(HashingContext.HASH_SHA256);md.update(img.get_data());keys[ch+"_rgba8_sha256"]=md.finish().hex_encode()
  report[t]=keys
 print("AV_GLTF ",JSON.stringify(report));quit(0)
