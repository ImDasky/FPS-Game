extends SceneTree
# Cold bake. JSON is the editable measured source; gameplay loads the prebuilt ArrayMesh only.
func _init():
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("RILL_JSON")))
	var pos=PackedVector3Array();var normals=PackedVector3Array();var tan=PackedFloat32Array()
	var uv=PackedVector2Array();var param=PackedVector2Array();var colors=PackedColorArray()
	for e in data.verts:
		var p=Vector3(e[0],e[1],e[2]);var n=Vector3(e[3],e[4],e[5]).normalized()
		var f:float=e[8];var q:float=e[9];var w:float=e[10]
		var mid=.13*sin(f*5.3-.4);var wide=.21+.09*exp(-pow((f-.60)/.12,2.0))
		var cap=pow(maxf(0.0,1-pow((q-mid)/wide,2.0)),1.55)
		var h=.00008+.00011*pow(1-q*q,2.0)+.00021*cap
		pos.append(p+n*h);normals.append(n);uv.append(Vector2(e[6],e[7]))
		param.append(Vector2(f,(q+1)*.5));colors.append(Color(clampf(w/.025,0,1),0,0,1))
		# True original donor basis for its dominant-axis planar UVs with import V reversed.
		var t:Vector3
		if abs(n.y)>=maxf(abs(n.x),abs(n.z)):t=Vector3(1.0,-n.x/n.y,0).normalized()
		elif abs(n.x)>=abs(n.z):t=Vector3(-n.z/n.x,0,1).normalized()*(-1 if n.x>0 else 1)
		else:t=Vector3(1,0,-n.x/n.z).normalized()*(1 if n.z>0 else -1)
		tan.append_array(PackedFloat32Array([t.x,t.y,t.z,-1.]))
	var arr=[];arr.resize(Mesh.ARRAY_MAX);arr[Mesh.ARRAY_VERTEX]=pos;arr[Mesh.ARRAY_NORMAL]=normals;arr[Mesh.ARRAY_TANGENT]=tan
	arr[Mesh.ARRAY_TEX_UV]=uv;arr[Mesh.ARRAY_TEX_UV2]=param;arr[Mesh.ARRAY_COLOR]=colors;arr[Mesh.ARRAY_INDEX]=PackedInt32Array(data.indices)
	var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
	mesh.resource_name="Rillwell / measured Ashcombe sill surface"
	var output=OS.get_environment("RILL_MESH")
	if ResourceSaver.save(mesh,output)!=OK:quit(1);return
	var reopened=load(output)
	if reopened==null or reopened.surface_get_array_index_len(0)!=data.indices.size():quit(2);return
	print(mesh.surface_get_array_len(0), " vertices; ",mesh.surface_get_array_index_len(0)/3," faces reopened")
	quit()
