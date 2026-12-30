extends SceneTree
func _initialize():call_deferred("run")
func run():
    var o=(load("res://work/map001/assets/04/F-LOOSE_CABLE-004/r1-flat-jacket-draft/production/F-LOOSE_CABLE-004.tscn")as PackedScene).instantiate();var result={}
    for tier in ["Near","Far"]:
        var mesh=o.get_node(tier).mesh as ArrayMesh;var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var normal=a[Mesh.ARRAY_NORMAL];var bad=0;var vertices=[];var face=[];var vol=0.;var scalar=0.
        for q in v:vertices.append([q.x,q.y,q.z])
        for q in normal:
            if not q.is_finite()or abs(q.length()-1.)>.002:bad+=1
        for i in range(0,ix.size(),3):
            var u=v[ix[i]];var b=v[ix[i+1]];var c=v[ix[i+2]];face.append([ix[i],ix[i+1],ix[i+2]]);vol+=u.dot(b.cross(c))/6.
            scalar+=(u.x*(b.y*c.z-b.z*c.y)+u.y*(b.z*c.x-b.x*c.z)+u.z*(b.x*c.y-b.y*c.x))/6.
        result[tier]={"native_v":vertices,"native_tri":face,"native_single_vector_ops_volume":vol,"native_scalar_double_volume":scalar,"invalid_normals":bad}
    var f=FileAccess.open(OS.get_environment("MEREWICK_DIAGNOSTIC_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify(result));f.close();o.free();quit()
