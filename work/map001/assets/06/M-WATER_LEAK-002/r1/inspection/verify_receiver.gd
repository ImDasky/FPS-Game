extends SceneTree
# Different proof than the author's chart: cast native TriangleMesh segments against Godot's cold OBJ import.
func _init():call_deferred("run")
func run():
	var backing=load(OS.get_environment("RILL_OBJ")) as Mesh
	var mesh=load("res://actual_effect.res") as ArrayMesh
	var src=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("RILL_JSON")))
	var tri=backing.generate_triangle_mesh();var faces=tri.get_faces();var arr=backing.surface_get_arrays(0)
	var ids:PackedInt32Array=arr[Mesh.ARRAY_INDEX];var orig_uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV]
	var r=mesh.surface_get_arrays(0);var faces_fx:PackedInt32Array=r[Mesh.ARRAY_INDEX];var rest:PackedVector3Array=r[Mesh.ARRAY_VERTEX];var effect_uv:PackedVector2Array=r[Mesh.ARRAY_TEX_UV]
	var o=Vector3(1.6,1.35,.25);var hits=0;var misses=0;var bad_uv=0;var conflict=0;var wrong=0;var n_backfaces=0;var below_false=0
	var max_err=0.;var max_ue=0.;var min_gap=1.;var max_gap=0.;var rejected=0;var eps=0.007;var actual_faces:Dictionary={};var source_faces=PackedVector3Array();var drawn:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
	for idx in ids:source_faces.append(drawn[idx])
	for k in range(0,faces_fx.size(),3):
		var bp=Vector3.ZERO;var ep=Vector3.ZERO;var en=Vector3.ZERO;var eu=Vector2.ZERO
		for j in 3:
			var ii=faces_fx[k+j];var jj=src.verts[ii]
			bp+=(Vector3(jj[0],jj[1],jj[2])+o)/3.;en+=Vector3(jj[3],jj[4],jj[5])/3.;ep+=(rest[ii]+o)/3.;eu+=effect_uv[ii]/3.
		en=en.normalized()
		var rr=tri.intersect_ray(bp+en*eps,-en)
		if rr.is_empty() or rr.position.distance_to(bp+en*eps)>2*eps:misses+=1;continue
		var hp:Vector3=rr.position;var hn:Vector3=rr.normal;var fi:int=rr.face_index
		if hn.dot(en)<-.15:n_backfaces+=1
		if fi<0 or fi*3+2>=source_faces.size():wrong+=1;continue
		var a=source_faces[3*fi];var b=source_faces[3*fi+1];var c=source_faces[3*fi+2]
		var bu=Geometry3D.get_triangle_barycentric_coords(hp,a,b,c)
		if not bu.is_finite():wrong+=1;continue
		var u0=orig_uv[ids[fi*3]]*bu.x+orig_uv[ids[fi*3+1]]*bu.y+orig_uv[ids[fi*3+2]]*bu.z
		var err_uv=u0.distance_to(eu);max_ue=maxf(max_ue,err_uv)
		if err_uv>.0001:bad_uv+=1
		var err=hp.distance_to(bp);max_err=maxf(max_err,err)
		if err>.000006:conflict+=1
		var gap=(ep-hp).dot(en);min_gap=minf(min_gap,gap);max_gap=maxf(max_gap,gap)
		if gap+.002>.00050:rejected+=1
		if gap-.002<0.:below_false+=1
		hits+=1;actual_faces[fi]=true
	# Native TriangleMesh is a collision/picking BVH. Report its actual quantization; exact visual-surface UV is checked separately against native render arrays.
	var pocket=[]
	for i in range(0,source_faces.size(),3):
		var mi=source_faces[i].min(source_faces[i+1]).min(source_faces[i+2]);var mx=source_faces[i].max(source_faces[i+1]).max(source_faces[i+2])
		if mx.x<1.575 or mi.x>1.63 or mx.y<1.29 or mx.z<.132:continue
		var row=[int(i/3)]
		for j in 3:
			var v=source_faces[i+j];var u=orig_uv[ids[i+j]];row.append([v.x,v.y,v.z,u.x,u.y])
		pocket.append(row)
	var tmp=FileAccess.open(OS.get_environment("RILL_ARRAYS"),FileAccess.WRITE);tmp.store_string(JSON.stringify(pocket));tmp.close()
	var ok=(hits==faces_fx.size()/3 and misses==0 and wrong==0 and hits==rejected and hits==below_false and min_gap>0. and max_gap<.00050 and max_err<.00006 and n_backfaces==0)
	var info={"engine":Engine.get_version_info().string,"asset":"M-WATER_LEAK-002 Rillwell, R1 independent physical receiver check","purpose":"Independent Godot native TriangleMesh rays against original imported Ashcombe near sill triangles; not a GPU render or art score.","effect_triangles":faces_fx.size()/3,"receiver_triangles":backing.get_faces().size()/3,"receiver_faces_intersected":actual_faces.size(),"actual_raycast_contacts":hits,"misses":misses,"unresolved_face_indices":wrong,"facing_errors":n_backfaces,"over_6micron_receiver_error":conflict,"max_native_receiver_fit_error_metres":max_err,"native_centroid_film_gap_m":[min_gap,max_gap],"max_uv0_distance":max_ue,"uv_over_0.0001":bad_uv,"native_BVH_caveat":"Tested canonical original import parameters; displayed array independent from the picking helper, see exact-receiver-render-array.json.","all_native_2mm_false_seats_rejected":rejected,"all_native_recessed_2mm_false_seats_rejected":below_false,"gate_pass":ok}
	print(JSON.stringify(info));var out=FileAccess.open(OS.get_environment("RILL_OUT"),FileAccess.WRITE);out.store_string(JSON.stringify(info,"  ")+"\n");out.close();quit(0 if ok else 2)
