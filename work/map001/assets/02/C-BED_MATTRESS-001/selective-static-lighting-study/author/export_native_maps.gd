extends SceneTree
const BASE = "res://Map001/Props/C-BED_MATTRESS-001/"
func _initialize():call_deferred("run")
func run():
 var args=OS.get_cmdline_user_args();var dest=args[0];var rows=[];var p=load(BASE+"PF_MereResidentialSingle.tscn") as PackedScene
 if p==null:quit(3);return
 var bed=p.instantiate();get_root().add_child(bed)
 for role in ["wood","felt","ticking","welt","linen","blanket"]:
  for tier in ["Near","Far"]:
   var n=bed.get_node(tier+"_"+role) as MeshInstance3D;var m=n.mesh as ArrayMesh;var a=m.surface_get_arrays(0)
   var stem=tier+"-"+role
   var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var tex:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX];var uv2=PackedVector2Array()
   if a[Mesh.ARRAY_TEX_UV2]!=null:uv2=a[Mesh.ARRAY_TEX_UV2]
   if idx.is_empty():
    for i in v.size():idx.append(i)
   var f=FileAccess.open(dest+"/"+stem+".bin",FileAccess.WRITE)
   for col in [v,normals,tex,uv2,idx]:f.store_buffer(col.to_byte_array())
   f.close()
   var hint=m.get_lightmap_size_hint()
   rows.append({"role":role,"tier":tier,"stem":stem,"vertices":v.size(),"normals":normals.size(),"uv":tex.size(),"uv2":uv2.size(),"indices":idx.size(),"layer_hint":[hint.x,hint.y],"source":m.resource_path,"native_material":n.material_override.resource_path,"surfaces":m.get_surface_count()})
 var f=FileAccess.open(dest+"/native.json",FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"meshes":rows},"  ")+"\n");f.close();print("MERE_REAL_IMPORTED_UV",rows.size());bed.free();quit(0)
