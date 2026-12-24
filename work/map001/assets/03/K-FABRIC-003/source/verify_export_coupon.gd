extends SceneTree
func _initialize() -> void:call_deferred("run")
func fail(s:String)->void:push_error(s);quit(1)
func run() -> void:
	var packed:=load("res://source/ScreenCoupon.tscn") as PackedScene
	if packed==null: fail("coupon scene failed to load");return
	var node:=packed.instantiate() as MeshInstance3D;root.add_child(node)
	var m:=node.mesh as ArrayMesh
	if m==null or m.get_surface_count()!=1: fail("missing actual indexed native GEOMETRY");return
	var ar=m.surface_get_arrays(0)
	var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var t:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var idx:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
	if v.size()!=12896 or idx.size()!=74880 or t.size()!=v.size() or n.size()!=v.size(): fail("unexpected topology counts");return
	var bad:=0;var min_dot:=1.0
	for k in range(0,idx.size(),3):
		var a:=idx[k];var b:=idx[k+1];var c:=idx[k+2]
		var face:Vector3=-(v[b]-v[a]).cross(v[c]-v[a]).normalized()
		var dotn:=face.dot((n[a]+n[b]+n[c]).normalized());min_dot=minf(min_dot,dotn)
		if dotn<.93: bad+=1
	if bad:fail("flipped or degenerate triangles: "+str(bad));return
	var crossing_bad:=0;var worst_gap:=0.0;var worst_xy:=0.0
	for i in 8:
		for j in 8:
			var wc:=Vector3.ZERO;var fc:=Vector3.ZERO
			for ring_v in 12:
				wc+=v[i*806+(j*8+4)*12+ring_v]
				fc+=v[(8+j)*806+(i*8+4)*12+ring_v]
			wc/=12.0;fc/=12.0
			var correct_delta:float=0.000275 if (i+j)%2==0 else -0.000275
			var delta:=wc.z-fc.z
			var dxy:=Vector2(wc.x-fc.x,wc.y-fc.y).length()
			worst_xy=maxf(worst_xy,dxy);worst_gap=maxf(worst_gap,absf(absf(delta)-0.000275))
			if absf(delta-correct_delta)>0.00000001 or dxy>0.00000001:crossing_bad+=1
	if crossing_bad: fail("interlace/contact failed on "+str(crossing_bad)+" real crossings");return
	var output:=FileAccess.open("user://K-FABRIC-003-native-coupon.obj",FileAccess.WRITE)
	output.store_line("# Exact generated Godot inspection mesh; XYZ in metres. Corrected clockwise Godot indices to CCW for OBJ.")
	for p in v:output.store_line("v %.9f %.9f %.9f"%[p.x,p.y,p.z])
	for q in t:output.store_line("vt %.7f %.7f"%[q.x,q.y])
	for j in n:output.store_line("vn %.7f %.7f %.7f"%[j.x,j.y,j.z])
	for k in range(0,idx.size(),3):
		var a:=idx[k]+1;var b:=idx[k+2]+1;var c:=idx[k+1]+1;output.store_line("f %d/%d/%d %d/%d/%d %d/%d/%d"%[a,a,a,b,b,b,c,c,c])
	output=null
	var aabb:=m.get_aabb()
	print("K_FABRIC_003_COUPON "+JSON.stringify({"pass":true,"vertices":v.size(),"triangles":idx.size()/3,"draw_surfaces":1,"strands":16,"crossings":64,"actual_crossing_failures":crossing_bad,"worst_centerline_contact_gap_m":worst_gap,"worst_crossing_xy_deviation_m":worst_xy,"min_clockwise_face_vs_vertex_normal_dot":min_dot,"aabb_metres":[aabb.size.x,aabb.size.y,aabb.size.z],"source":"actual scene-generated native ArrayMesh","diagnostic_only":true,"world_position_units":"metres"}));quit(0)
