extends SceneTree
var errors=[];var count=0
func ck(ok:bool,s:String):
 count+=1
 if not ok:errors.append(s);printerr("Authoring: "+s)
func signature(m:Mesh):
 var ar=m.surface_get_arrays(0)
 var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256)
 for i in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:ctx.update(var_to_bytes(ar[i]))
 return ctx.finish().hex_encode()
func _initialize():call_deferred("run")
func run():
 var base=OS.get_environment("VARRIS_HOME");var p=load(base+"/editor/PF_URB_VarrisIndex04_EditorReady_002.tscn")as PackedScene;var first=p.instantiate();var next=p.instantiate();var reference=load(base+"/PF_URB_VarrisIndex04_002.tscn").instantiate()
 ck(first.get_child_count()==3 and not first.is_inside_tree() and reference.get_child_count()==0,"editor geometry actually present before callbacks; not PNG art")
 var signatures=[]
 for v in first.get_children():
  var mesh=v.mesh as ArrayMesh;ck(mesh!=null and mesh.resource_local_to_scene==false and mesh.get_surface_count()==1,"shared editable native resource "+v.name)
  signatures.append(signature(mesh));ck(mesh.get_aabb().size.z>0 and (mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX]).size()==864,"actual early native arrays "+v.name)
 root.add_child(first);root.add_child(next);root.add_child(reference);await process_frame
 for n in first.get_children():
  var p0=reference.get_node(NodePath(str(n.name)));ck(signature(n.mesh)==signature(p0.mesh),"all five engine mesh channels match original 288-tri shell "+n.name)
  ck(n.cast_shadow==p0.cast_shadow,"same per-part shadow policy "+n.name)
 ck(first.get_node("OpalBackprint").material_override!=next.get_node("OpalBackprint").material_override,"instance-local authoring material")
 first.level=0.;ck(is_equal_approx(next.get_node("OpalBackprint").material_override.get_shader_parameter("illumination"),.8) and first.get_node("OpalBackprint").material_override.get_shader_parameter("illumination")==0.,"one editor-ready instance does not mute another")
 first.level=1.;ck(first.get_node("OpalBackprint").material_override.get_shader_parameter("illumination")==1.,"new value reaches actual material")
 var old=reference.get_node("ProtectiveCover").material_override;var new=first.get_node("ProtectiveCover").material_override
 ck(new.albedo_color.is_equal_approx(old.albedo_color) and is_equal_approx(new.clearcoat,old.clearcoat) and is_equal_approx(new.clearcoat_roughness,old.clearcoat_roughness) and is_equal_approx(new.roughness,old.roughness),"same transparent lens optics on static and dynamic forms")
 ck(not first.is_processing() and first.get_child_count()==3,"no runtime duplicate construction or ticks")
 var f=FileAccess.open(OS.get_environment("VARRIS_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify({"checks":count,"failures":errors,"actual_five_channel_geometry_sha256":signatures,"scope":"Authoring scene loaded inside actual Godot and three actual meshes available before any viewport or ready callback; additional isolated headless editor launch performed. No visible graphical desktop or GPU framebuffer claim."},"",false,true));f.close();quit(0 if errors.size()==0 else 1)
