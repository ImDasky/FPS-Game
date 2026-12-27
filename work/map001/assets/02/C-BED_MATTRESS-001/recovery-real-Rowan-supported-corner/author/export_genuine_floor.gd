extends SceneTree
func V(q:Vector3):return [q.x,q.y,q.z]
func T(t:Transform3D):return [V(t.basis.x),V(t.basis.y),V(t.basis.z),V(t.origin)]
func _initialize():call_deferred("sample")
func sample():
 var dest=OS.get_cmdline_user_args()[0];var incoming=load("res://PF_Mere_ActualRowanFloor_Corner.tscn").instantiate();get_root().add_child(incoming);await process_frame
 var bays={};var refs={}
 for ch in incoming.get_node("Parquet").get_children():bays[ch.name]=T(ch.global_transform)
 var exemplar=incoming.get_node("Parquet/Bay11")
 for nm in ["NearParquet","ReceivingBond","ExistingConcreteSubfloor"]:
  var ob=exemplar.get_node(nm) as MeshInstance3D;var msh=ob.mesh;var a=msh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  if ii.is_empty():
   for k in v.size():ii.append(k)
  var f=FileAccess.open(dest+"/"+nm+".bin",FileAccess.WRITE)
  for arr in [v,n,u,ii]:f.store_buffer(arr.to_byte_array())
  f.close();var mat=ob.get_active_material(0) as StandardMaterial3D;var tex={}
  for kn in ["albedo_texture","roughness_texture","normal_texture","ao_texture"]:
   var im=mat.get(kn) as Texture2D;tex[kn]=im.resource_path if im else ""
  refs[nm]={"local_transform":T(ob.transform),"mesh":msh.resource_path,"vertices":v.size(),"indices":ii.size(),"material":mat.resource_path,"albedo":[mat.albedo_color.r,mat.albedo_color.g,mat.albedo_color.b],"roughness":mat.roughness,"normal_scale":mat.normal_scale,"rough_channel":mat.roughness_texture_channel,"ao_channel":mat.ao_texture_channel,"textures":tex}
 var f=FileAccess.open(dest+"/native-floor-geometry-register.json",FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Real installed floor-facing native geometry, raw local coordinate arrays and actual shader parameters. One source representation instanced by four actual native transforms.","bays":bays,"assets":refs},"  ")+"\n");f.close()
 print("EXACT_FLOOR_EXPORT ",refs.NearParquet.indices/3," triangles x ",bays.size());incoming.free();quit(0)
