extends SceneTree
func _init():
	var q=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LENS_SRC")));var rows=q.base_rows;var nn=q.peak_normals
	var p=PackedVector3Array();var n=PackedVector3Array();var uv=PackedVector2Array();var up=PackedVector2Array();var co=PackedColorArray();var ind=PackedInt32Array()
	for i in rows.size():
		var v=rows[i];var bas=Vector3(v[3],v[4],v[5]);var no=Vector3(nn[i][0],nn[i][1],nn[i][2]);var h=float(v[10])
		p.append(Vector3(v[0],v[1],v[2])+bas*h);n.append(no);uv.append(Vector2(v[6],v[7]));up.append(Vector2(h, v[8]))
		co.append(Color(bas.x*.5+.5,bas.y*.5+.5,bas.z*.5+.5,(v[9]+1)*.5))
	for f in q.faces:ind.append_array(PackedInt32Array(f))
	var a=[];a.resize(Mesh.ARRAY_MAX);a[Mesh.ARRAY_VERTEX]=p;a[Mesh.ARRAY_NORMAL]=n;a[Mesh.ARRAY_TEX_UV]=uv;a[Mesh.ARRAY_TEX_UV2]=up;a[Mesh.ARRAY_COLOR]=co;a[Mesh.ARRAY_INDEX]=ind
	var m=ArrayMesh.new();m.resource_name="Rillwell R2 / joined retained sill lens / full";m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	if ResourceSaver.save(m,OS.get_environment("LENS_RES"))!=OK:quit(1);return
	var check=load(OS.get_environment("LENS_RES"))
	print(check.surface_get_array_len(0)," nodes / ",check.surface_get_array_index_len(0)/3," facets ")
	quit()
