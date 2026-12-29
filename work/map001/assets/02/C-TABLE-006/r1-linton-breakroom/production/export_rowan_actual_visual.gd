extends SceneTree
func _initialize()->void:
    var mesh:ArrayMesh=load("res://assets/map001/architecture/A-FLOOR-001/SM_URB_RowanBakedFingers_Near_001.res")
    var f=FileAccess.open("res://rowan_actual_visual_receiver.obj",FileAccess.WRITE)
    f.store_line("# Direct actual previously registered Godot baked ArrayMesh surface arrays; metric Y up, actual UV v converted to OBJ convention, 7 decimals.")
    var vi=0
    var total=0
    var rows:Array[Dictionary]=[]
    for k:int in range(mesh.get_surface_count()):
        var a:Array=mesh.surface_get_arrays(k);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ind:PackedInt32Array=a[Mesh.ARRAY_INDEX]
        f.store_line("o RowanActualSurface_"+str(k))
        for q:Vector3 in v:f.store_line("v %.7f %.7f %.7f"%[q.x,q.y,q.z])
        for q:Vector3 in n:f.store_line("vn %.7f %.7f %.7f"%[q.x,q.y,q.z])
        for q:Vector2 in uv:f.store_line("vt %.7f %.7f"%[q.x,1.-q.y])
        if ind.is_empty():
            ind.resize(v.size())
            for j:int in range(v.size()):ind[j]=j
        assert(v.size()==n.size() and v.size()==uv.size() and ind.size()%3==0)
        for j:int in range(0,ind.size(),3):
            var p:PackedStringArray=[]
            # Godot mesh uses clockwise front face; preserve actual vertex positions/triangles, translate winding to OBJ CCW convention.
            for i:int in [0,2,1]:
                var idx=vi+ind[j+i]+1;p.append("%d/%d/%d"%[idx,idx,idx])
            f.store_line("f "+' '.join(p))
        vi+=v.size();total+=ind.size()/3
        rows.append({"surface":k,"vertices":v.size(),"normals":n.size(),"UVs":uv.size(),"triangles":ind.size()/3})
    f.close()
    var q=FileAccess.open("res://rowan_actual_visual_export.json",FileAccess.WRITE);q.store_string(JSON.stringify({"scope":"Direct prior exact native ArrayMesh arrays; original geometry exported to OBJ with 7 decimal positional precision, clockwise winding converted to OBJ and UV V convention flipped; no new floor geometry.","surfaces":rows,"total_triangles":total}, "  "));print("ROWAN_ACTUAL_SOURCE_EXPORT ",total);quit()
