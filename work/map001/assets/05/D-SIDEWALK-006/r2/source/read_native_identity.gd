extends SceneTree
# Independent readback from ResourceLoader, not a comparison against a receipt or a picture.
func _initialize()->void:call_deferred("run")
func run()->void:
    var a:=OS.get_cmdline_user_args();var intended=JSON.parse_string(FileAccess.get_file_as_string(a[0]));var mesh=ResourceLoader.load(a[1],"ArrayMesh",ResourceLoader.CACHE_MODE_IGNORE) as ArrayMesh
    if mesh==null or intended==null:quit(2);return
    var ar:=mesh.surface_get_arrays(0);var pos:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var lm:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV2];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    var pmax:=0.;var nmax:=0.;var umax:=0.;var lmax:=0.;var iwrong:=0
    if pos.size()!=intended.v.size() or ix.size()!=intended.i.size():quit(3);return
    for j in range(pos.size()):
        var v:Array=intended.v[j];pmax=maxf(pmax,pos[j].distance_to(Vector3(v[0],v[1],v[2])));nmax=maxf(nmax,norm[j].distance_to(Vector3(v[3],v[4],v[5])));umax=maxf(umax,uv[j].distance_to(Vector2(v[6],v[7])));lmax=maxf(lmax,lm[j].distance_to(Vector2(v[8],v[9])))
    for j in range(ix.size()):if ix[j]!=int(intended.i[j]):iwrong+=1
    var good=pmax<.000003 and nmax<.00035 and umax<.0001 and lmax<.0001 and iwrong==0
    var data={"good":good,"scope":"Fresh resource load of native stored ArrayMesh versus every registered editable-source position, normal, primary UV, author UV2 and index. No texture sampling or raster.","source_rows":pos.size(),"triangles":ix.size()/3,"changed_indices":iwrong,"max_position_error_m":pmax,"max_normal_vector_error":nmax,"max_primary_uv_error":umax,"max_lightmap_uv_error":lmax,"engine":Engine.get_version_info().string}
    var f=FileAccess.open(a[2],FileAccess.WRITE);f.store_string(JSON.stringify(data));f.close();print("GEOMETRY IDENTITY ",a[1].get_file()," ",data);quit(int(not good))
