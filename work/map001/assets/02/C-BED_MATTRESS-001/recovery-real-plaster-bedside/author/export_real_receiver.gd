extends SceneTree
var rows=[]
var destination:String
func mesh(n:MeshInstance3D,path:String):
 for s in range(n.mesh.get_surface_count()):
  var m=n.get_active_material(s);var textures={};var color=Color(1,1,1);var roughness=.8;var metallic=0.;var uv_scale=Vector3.ONE;var uv_offset=Vector3.ZERO
  if m is StandardMaterial3D:
   color=m.albedo_color;roughness=m.roughness;metallic=m.metallic;uv_scale=m.uv1_scale;uv_offset=m.uv1_offset
   for p in ["albedo_texture","roughness_texture","normal_texture","ao_texture"]:
    var t=m.get(p) as Texture2D
    textures[p]=t.resource_path if t!=null else ""
  var a=n.mesh.surface_get_arrays(s);var vv:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  if ii.size()==0:
   for i in range(vv.size()):ii.append(i)
  var fname="actual-wall-"+str(rows.size()).pad_zeros(2)+".obj";var out=FileAccess.open(destination+"/"+fname,FileAccess.WRITE);out.store_line("# Genuine locally instantiated native mesh in room coordinate system. No scene reconstruction by eye.")
  var t=n.global_transform
  for v in vv:
   var p=t*v;out.store_line("v %.8f %.8f %.8f"%[p.x,p.y,p.z])
  for q in uv:
   # Preserve actual Godot UV transform; OBJ/Blender ordinate is bottom-up, Godot top-down.
   out.store_line("vt %.8f %.8f"%[q.x*uv_scale.x+uv_offset.x,1.-(q.y*uv_scale.y+uv_offset.y)])
  for nor in nn:
   var v=(t.basis.inverse().transposed()*nor).normalized();out.store_line("vn %.8f %.8f %.8f"%[v.x,v.y,v.z])
  # Godot uses clockwise front-facing surfaces under its rendering convention; reverse for OBJ.
  for j in range(0,ii.size(),3):
   var x=ii[j]+1;var y=ii[j+2]+1;var z=ii[j+1]+1;out.store_line("f %d/%d/%d %d/%d/%d %d/%d/%d"%[x,x,x,y,y,y,z,z,z])
  out.close()
  rows.append({"mesh":fname,"native_entity":path,"source_mesh":n.mesh.resource_path,"triangles":ii.size()/3,"native_material_name":m.resource_name if m else "", "source_material":m.resource_path if m else "","texture":textures,"base_color":[color.r,color.g,color.b],"roughness":roughness,"metallic":metallic})
func visit(n:Node):
 var np=str(n.get_path())
 if n is MeshInstance3D and n.mesh!=null:
  if not ("/Far/" in np or "LOD1" in np or "/Distant/" in np):mesh(n,np)
 for ch in n.get_children():visit(ch)
func _initialize():call_deferred("run")
func run():
 var args=OS.get_cmdline_user_args();destination=args[0]
 var ob=load("res://PF_Mere_ActualPlasterCorner_BedsideSet.tscn").instantiate();get_root().add_child(ob)
 for j in range(2):await process_frame
 visit(ob.get_node("Corner"))
 var out=FileAccess.open(destination+"/native-actual-receiver-export.json",FileAccess.WRITE);out.store_string(JSON.stringify({"scope":"Actual runtime Near architecture vertices and native materials only. Source is existing A-CORNER-002 and two A-INT-003 shells. Original hardware and furniture assets in separate source resources. No floor in receiving kit.","rows":rows},"  ")+"\n");out.close()
 print("EXPORTED_EXISTING_NATIVE_RECEIVER_PARTS ",rows.size());ob.free();quit(0 if rows.size()>6 else 3)
