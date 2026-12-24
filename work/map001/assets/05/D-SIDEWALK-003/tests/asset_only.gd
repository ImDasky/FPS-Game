extends SceneTree
func _initialize()->void:call_deferred("run")
func run()->void:
    var p=load("res://work/map001/assets/05/D-SIDEWALK-003/source/D-SIDEWALK-003.tscn");var a=p.instantiate();root.add_child(a);var b=p.instantiate();root.add_child(b)
    var failures=[];var tris=[];var files=[]
    var names=["res://MAT_URB_Sidewalk_ConcreteShared.tres","res://MAT_URB_Curb_Limestone.tres","res://MAT_URB_Sidewalk_Joint.tres"]
    for k in ["Near","Far"]:
        var m=a.get_node(k).mesh
        if m!=b.get_node(k).mesh:failures.append("not cached")
        var tri=0
        for j in m.get_surface_count():
            var t=m.surface_get_arrays(j);tri+=t[Mesh.ARRAY_INDEX].size()/3
            var mat:StandardMaterial3D=m.surface_get_material(j)
            if mat!=load(names[j]):failures.append("incorrect original material identity")
            if k=="Near":
                for tex:Texture2D in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture]:
                    if tex==null or tex.get_image()==null or tex.get_image().is_empty():failures.append("missing real source image")
                    else:files.append([tex.resource_path,tex.get_width(),tex.get_height()])
        tris.append(tri)
    var p0:=PackedScene.new();p0.pack(a);ResourceSaver.save(p0,"res://runtime/reopened.tscn")
    var source:=FileAccess.get_file_as_string("res://runtime/reopened.tscn");var again=load("res://runtime/reopened.tscn").instantiate();root.add_child(again)
    if source.length()>2000 or source.contains("ArrayMesh") or again.get_node("Near").mesh!=a.get_node("Near").mesh:failures.append("wrong regenerated cache")
    var donor=[]
    for glb in ["D-ROAD-001-Near.glb","D-CURB-001-Near.glb","D-SIDEWALK-001-Near.glb"]:
        if FileAccess.file_exists("res://"+glb):donor.append(glb)
    if not donor.is_empty():failures.append("unexpected original donor mesh")
    var q={"asset":"D-SIDEWALK-003 R2","engine":Engine.get_version_info().string,"source_only":true,"materials":names,"decoded_material_roles":files,"triangle_totals":tris,"source_only_repack_bytes":source.length(),"original_glb_files_in_asset_only_host":donor,"fails":failures}
    var o=FileAccess.open("res://evidence/native-only.json",FileAccess.WRITE);o.store_string(JSON.stringify(q,"  ")+"\n");o.close();print(JSON.stringify(q));quit(0 if failures.is_empty() else 1)
