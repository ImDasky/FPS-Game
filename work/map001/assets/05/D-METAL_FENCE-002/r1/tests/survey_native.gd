extends SceneTree
func _initialize()->void:call_deferred("go")
func go()->void:
    var n=load("res://lydford/PF_Map001_Lydford_ThreeBay_Garden.tscn").instantiate();root.add_child(n);await physics_frame
    var ret={"native_paving":{},"instances":[],"native_clockwise_faces":true,"native_v_axis":"Godot image top at UV v=0. Convert once to Blender."};var groups=[]
    for tag in ["Near","Far"]:
        var recv=n.get_node("OriginalThreshold0/"+tag).mesh;var parts=[]
        for i in recv.get_surface_count():
            var d=recv.surface_get_arrays(i);var rec={"p":Marshalls.raw_to_base64(d[Mesh.ARRAY_VERTEX].to_byte_array()),"n":Marshalls.raw_to_base64(d[Mesh.ARRAY_NORMAL].to_byte_array()),"uv":Marshalls.raw_to_base64(d[Mesh.ARRAY_TEX_UV].to_byte_array()),"i":Marshalls.raw_to_base64(d[Mesh.ARRAY_INDEX].to_byte_array()),"mat":recv.surface_get_material(i).resource_path};parts.append(rec)
        ret.native_paving[tag]=parts
    for node in ["Lydford0","Lydford1","Lydford2","Terminal"]:
        var sec=n.get_node(node)
        for m in sec.descendants(sec.get_node("Near")):
            if not m.is_visible_in_tree():continue
            var x:Transform3D=m.global_transform
            ret.instances.append({"node":node,"mesh":m.name,"native_material":m.material_override.resource_path,"transform":[[x.basis.x.x,x.basis.x.y,x.basis.x.z],[x.basis.y.x,x.basis.y.y,x.basis.y.z],[x.basis.z.x,x.basis.z.y,x.basis.z.z],[x.origin.x,x.origin.y,x.origin.z]]})
    var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(ret));f.close();print("ACTUAL_RECEIVER_AND_INSTANCE_DATA ",ret.instances.size());n.free();quit()
