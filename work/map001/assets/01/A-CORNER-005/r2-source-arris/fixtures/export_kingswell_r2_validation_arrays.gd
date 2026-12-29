extends SceneTree
func _initialize():go.call_deferred()
func store(p:String,x:PackedByteArray):
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_buffer(x);f.close()
func go():
 var out=OS.get_cmdline_user_args()[0];DirAccess.make_dir_recursive_absolute(out)
 var paths={}
 for t in ["Near","Far"]:
  paths["R11Brick"+t]="res://assets/map001/architecture/A-CORNER-005/KingswellR11/SM_URB_KingswellIndividualBrick"+t+"_005.obj"
  paths["R2Brick"+t]="res://assets/map001/architecture/A-CORNER-005/KingswellR2/SM_URB_KingswellIndividualBrick"+t+"_005.obj"
 paths["R11Mortar"]="res://assets/map001/architecture/A-CORNER-005/Kingswell/SM_URB_KingswellRealMortarJoints_005.obj"
 paths["R2Mortar"]="res://assets/map001/architecture/A-CORNER-005/KingswellR2/SM_URB_KingswellRealMortarJoints_005.obj"
 var counts={}
 for key in paths:
  var m=load(paths[key]) as Mesh;var a=m.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX] as PackedVector3Array;var uv=a[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var ix=a[Mesh.ARRAY_INDEX] as PackedInt32Array;var sh=m.create_trimesh_shape();sh.backface_collision=true;var f=sh.get_faces()
  store(out+"/"+key+".xyz",v.to_byte_array());store(out+"/"+key+".uv",uv.to_byte_array());store(out+"/"+key+".idx",ix.to_byte_array());store(out+"/"+key+".concave",f.to_byte_array())
  counts[key]={"mesh_vertices":v.size(),"mesh_triangles":ix.size()/3,"concave_source_faces":f.size()/3,"mesh_path":paths[key]}
 var g=FileAccess.open(out+"/native-array-counts.json",FileAccess.WRITE);g.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"physics_engine":ProjectSettings.get_setting("physics/3d/physics_engine"),"counts":counts,"scope":"Actual imported Godot mesh positions/indices and ConcavePolygonShape3D.get_faces source arrays. This is not raster or physics-backend internal collision representation."},"  ")+"\n");g.close()
 print("KINGSWELL_ACTUAL_VALIDATION_ARRAYS ",counts);quit(0)
