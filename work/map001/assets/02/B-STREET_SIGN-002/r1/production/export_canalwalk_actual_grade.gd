extends SceneTree
func _initialize()->void:call_deferred("run")
func run()->void:
    var path=OS.get_environment("CANAL_SIDEWALK_SCRIPT")
    var dest=OS.get_environment("CANAL_GRADE_EXPORT")
    if path.is_empty()or dest.is_empty()or FileAccess.get_sha256(path)!="11b4c314fb86facb0194fff6a2405384a61e13ece4aafbafcf2ea8e0f7c38aa8":quit(1);return
    var gd:=GDScript.new();gd.source_code=FileAccess.get_file_as_string(path)
    if gd.reload()!=OK:quit(1);return
    var n:=Node3D.new();n.set_script(gd)
    n.set("concrete",StandardMaterial3D.new());n.set("limestone",StandardMaterial3D.new());n.set("bed",StandardMaterial3D.new())
    root.add_child(n)
    await process_frame
    var m:ArrayMesh=n.get_node("Near").mesh
    var f=FileAccess.open(dest,FileAccess.WRITE)
    f.store_string("# Diagnostic actual original native D-SIDEWALK-003 generated Near surface OBJ, metres Y up. No original donor mesh file copied.\n")
    var offset=0;var count=0;var roles=["Concrete","Limestone","Bed"]
    for s in range(m.get_surface_count()):
        var a=m.surface_get_arrays(s)
        var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
        var normal:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
        var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
        var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
        f.store_string("o Prior_Threshold_"+roles[s]+"\n")
        for p in v:f.store_string("v %.9f %.9f %.9f\n"%[p.x,p.y,p.z])
        for p in uv:f.store_string("vt %.9f %.9f\n"%[p.x,p.y])
        for p in normal:f.store_string("vn %.9f %.9f %.9f\n"%[p.x,p.y,p.z])
        for i in range(0,idx.size(),3):
            # Native Godot clockwise, reverse OBJ face orientation to actual outward stored normals.
            var q=[idx[i]+offset+1,idx[i+2]+offset+1,idx[i+1]+offset+1]
            f.store_string("f %s/%s/%s %s/%s/%s %s/%s/%s\n"%[q[0],q[0],q[0],q[1],q[1],q[1],q[2],q[2],q[2]])
            count+=1
        offset+=v.size()
    f.close()
    print("CANALWALK_ACTUAL_GRADE_EXPORT ",count," triangles ",m.get_surface_count()," surfaces")
    quit(0 if count==4700 else 1)
