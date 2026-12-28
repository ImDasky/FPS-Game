extends SceneTree
func _initialize():go.call_deferred()
func go():
 var packed=load("res://assets/map001/architecture/A-WALL-005/PF_URB_Sablewick_Formed_Corner_Facade_005.tscn");var scene=packed.instantiate();var results={};var ok=true;var total=0
 for tier in ["Near","Far"]:
  for n in scene.get_node(tier).get_children():
   var m=n.mesh as Mesh;var hw=m.lightmap_size_hint;var nt=(m.surface_get_arrays(0)[Mesh.ARRAY_INDEX] as PackedInt32Array).size()/3;var works=hw.x>0 and hw.y>0 and hw.x<=2048 and hw.y<=2048;ok=ok and works;total+=hw.x*hw.y
   results[tier+"/"+str(n.name)]={"size":[hw.x,hw.y],"hint_pixels":hw.x*hw.y,"source_faces_in_loaded_actual_mesh":nt,"at_or_below_2K_each_axis":works}
 var o={"size_hints":results,"sum_of_hints_pixels_not_allocated_lightmap_memory":total,"all_at_or_below_2K":ok,"scope":"Actual Godot native resource hints, not a lighting bake, GPU frame timing or map performance proof."}
 var f=FileAccess.open(OS.get_environment("SABLE_HINTS"),FileAccess.WRITE);f.store_string(JSON.stringify(o,"  ")+"\n");f.close();print("SABLE real native lightmap budget ",ok," ",total);scene.free();quit(0 if ok else 4)
