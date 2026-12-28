extends SceneTree
# Native geometry is read from imported ArrayMesh, not JSON receipts or source vertex lists.
var checks: Dictionary = {}
var measurements: Dictionary = {}
var fail: Array[String] = []
func yes(label: String, ok: bool) -> void:
	checks[label] = ok
	if not ok: fail.append(label)
func visual_triangles(mesh: ArrayMesh) -> PackedVector3Array:
	var surf=mesh.surface_get_arrays(0);var verts:PackedVector3Array=surf[Mesh.ARRAY_VERTEX];var ids:PackedInt32Array=surf[Mesh.ARRAY_INDEX];var out:=PackedVector3Array()
	if ids.is_empty():return verts
	out.resize(ids.size())
	for i in ids.size():out[i]=verts[ids[i]]
	return out
func zhit(faces: PackedVector3Array, xy: Vector2) -> float:
	var closest := -999999.0
	# In millimetres to avoid near-zero determinants on sub-mm geometry.
	var x := xy.x*1000.0
	var y := xy.y*1000.0
	for j in range(0,faces.size(),3):
		var a:=faces[j]*1000.; var b:=faces[j+1]*1000.; var c:=faces[j+2]*1000.
		if x < minf(a.x,minf(b.x,c.x))-.00001 or x>maxf(a.x,maxf(b.x,c.x))+.00001 or y<minf(a.y,minf(b.y,c.y))-.00001 or y>maxf(a.y,maxf(b.y,c.y))+.00001: continue
		var den:=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
		if abs(den)<.00000001: continue
		var u:=((x-a.x)*(c.y-a.y)-(y-a.y)*(c.x-a.x))/den
		var v:=((b.x-a.x)*(y-a.y)-(b.y-a.y)*(x-a.x))/den
		if u >= -0.00001 and v >= -0.00001 and u+v <=1.00001:
			closest=maxf(closest,a.z+u*(b.z-a.z)+v*(c.z-a.z))
	return closest
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var args:=OS.get_cmdline_user_args()
	var prefix:String=args[0];var receipt:String=args[1]
	var packed:PackedScene=ResourceLoader.load(prefix+"/PF_URB_Beryl_FittedPushPlate.tscn")
	yes("prefab loads", packed!=null)
	if not packed: quit(2);return
	var a=packed.instantiate();root.add_child(a)
	var hs: StandardMaterial3D=a.get_node("FaceNear").material_override
	yes("mapped native material, no standalone gameplay collision", hs!=null and a.find_children("*","CollisionObject3D").is_empty())
	yes("AO/R/M map is same image in R/G/B", hs.ao_enabled and hs.metallic==1 and hs.ao_texture==hs.roughness_texture and hs.roughness_texture==hs.metallic_texture and hs.ao_texture_channel==0 and hs.roughness_texture_channel==1 and hs.metallic_texture_channel==2)
	yes("normal, finite UV and independent anisotropy settings", hs.normal_enabled and not hs.texture_repeat and hs.anisotropy_enabled and abs(hs.anisotropy-.24)<.001)
	for t in [hs.albedo_texture,hs.normal_texture,hs.roughness_texture]:
		yes(t.resource_path.get_file()+" real 776x2048",t.get_width()==776 and t.get_height()==2048)
	var optical:Dictionary={}
	for t in [hs.albedo_texture,hs.normal_texture,hs.roughness_texture]:
		var im:Image=t.get_image()
		if im.is_compressed():im.decompress()
		var l0:=im.get_region(Rect2i(0,0,im.get_width(),im.get_height()));l0.clear_mipmaps();l0.convert(Image.FORMAT_RGB8)
		var hc:=HashingContext.new();hc.start(HashingContext.HASH_SHA256);hc.update(l0.get_data());var digest:String=hc.finish().hex_encode()
		var expected_hashes={"Beryl_AlloyBase.png":"c7fc9d762cf0829a0cd356d5aab3d85db91cc755313abe47b0b05cbfbad5b5e9","Beryl_GLMicro.png":"c9b230c3bb871569071a0d66b5d120f4c4429205830a41aec5ed5a6bb09c1d14","Beryl_PackedORM.png":"bd03743114a40cfc5354bf4e7b6ab52ca101ed9af57b9676b3a52a432031bfbe"}
		var name:String=t.resource_path.get_file()
		yes(name+" all 11 lower mips and exact level-zero image bytes",im.get_mipmap_count()==11 and digest==expected_hashes[name])
		optical[name]={"mips_below_base":im.get_mipmap_count(),"raw_rgb8_level_zero_sha256":digest}
	measurements["actual_imported_optics"]=optical
	var counts:Dictionary={}
	for node in a.get_children():
		var mes:ArrayMesh=node.mesh
		var idx=mes.surface_get_arrays(0)
		yes(str(node.name)+" UVs/normals/nonempty mesh",mes.get_surface_count()==1 and idx[Mesh.ARRAY_VERTEX].size()>32 and idx[Mesh.ARRAY_VERTEX].size()==idx[Mesh.ARRAY_TEX_UV].size() and idx[Mesh.ARRAY_VERTEX].size()==idx[Mesh.ARRAY_NORMAL].size())
		counts[str(node.name)]=mes.get_faces().size()/3
		yes(str(node.name)+" bound material",node.material_override==hs)
	var expected={"FaceNear":2124,"HeadsNear":2112,"FaceFar":1132,"HeadsFar":1024,"FittedDistant":206}
	measurements["imported_triangles"]=counts
	yes("authored triangle counts survive native cold import",counts==expected)
	# Godot scene doesn't use GPU-dependent LOD generation or edit another prefab.
	yes("three explicit native LOD ranges with exact contiguous boundaries",a.get_node("FaceNear").visibility_range_end==1.5 and a.get_node("HeadsNear").visibility_range_end==1.5 and a.get_node("FaceFar").visibility_range_begin==1.5 and a.get_node("HeadsFar").visibility_range_end==6.5 and a.get_node("FittedDistant").visibility_range_begin==6.5 and a.get_node("FittedDistant").visibility_range_end==16.)
	for tier in ["Near","Far"]:
		var fm:ArrayMesh=a.get_node("Face"+tier).mesh;var hm:ArrayMesh=a.get_node("Heads"+tier).mesh
		var faces:=visual_triangles(fm);var crowns:=visual_triangles(hm)
		var dims:=fm.get_aabb()
		yes(tier+" metric body + zero rear mounting plane",dims.position.distance_to(Vector3(-.034,-.09,0))<.00005 and dims.size.distance_to(Vector3(.068,.18,.00248))<.00005)
		var crown_z:=[];var floor_z:=[];var missed:int=0;var adjacent:int=0
		for q in [[1,1,.28],[-1,1,-.51],[1,-1,-.18],[-1,-1,.70]]:
			var ctr:=Vector2(q[0]*.025,q[1]*.075);var dv=Vector2(-sin(q[2]),cos(q[2]))
			var aperture:=zhit(faces,ctr); var mid:=zhit(crowns,ctr);var high:=zhit(crowns,ctr+dv*.00125); var hollow:=zhit(faces,ctr+dv*.00225)
			yes(tier+str(q)+" head replaces an open through-well",aperture<-999000 and abs(mid-1.95)<.018)
			yes(tier+str(q)+" slot is actually recessed",high>2.402 and high-mid>.42 and high<2.48)
			yes(tier+str(q)+" conical bore walls and sound parent plate remain",hollow>1.13 and hollow<1.9 and abs(zhit(faces,ctr+dv*.004)-2.48)<.035)
			yes(tier+str(q)+" shifted head 8mm no longer closes the plate hole",zhit(crowns,ctr-Vector2(.008,0))<-999000)
			crown_z.append(high);floor_z.append(mid)
			missed+=1 if aperture<-999000 else 0
			adjacent+=1 if hollow>1.13 and hollow<1.9 else 0
		measurements["four_heads_"+tier]={"open_without_heads":missed,"well_side_hits":adjacent,"slot_floor_mm":floor_z,"high_crown_mm":crown_z}
		for x in [-.029,-.012,0.,.012,.029]:
			for y in [-.050,0.,.050]:yes(tier+" finite material face "+str(Vector2(x,y)),abs(zhit(faces,Vector2(x,y))-2.48)<.035)
		yes(tier+" deliberately outside plate misses",zhit(faces,Vector2(.035,.04))<-999000)
	# Receiver is NOT redistributed. Caller copies canonical source into independent local host.
	var leaf:ArrayMesh=load("res://fixture/SM_URB_FoldedServiceLeaf_005.obj")
	var cup:ArrayMesh=load("res://fixture/SM_URB_PressedPickupCup_005.obj")
	var backing:=visual_triangles(leaf);var cupgeo:=visual_triangles(cup);var loc:=Vector2(.9235,.900)
	var n:int=0;var neg:int=0;var maxerr:=0.0;var exclusion:int=0;var first_cup:=zhit(cupgeo,Vector2(.9235,.661))
	for i in range(9):
		for j in range(21):
			var xy:=loc+Vector2(-.033+.066*i/8.,-.089+.178*j/20.)
			var z:=zhit(backing,xy)
			if abs(z+9.2)<.015:n+=1
			if abs(z+9.2-1.0)>.98:neg+=1
			if zhit(cupgeo,xy)<-999000:exclusion+=1
			maxerr=maxf(maxerr,abs(z+9.2))
	yes("original service leaf at 189 actual back-face witnesses",n==189 and maxerr<.015)
	yes("189 deliberate 1mm floated receiver controls rejected",neg==189)
	yes("placed above existing recessed cup, all fixture samples clear",exclusion==189 and first_cup> -40. and first_cup< -25.)
	measurements["original_receiver"]={"id":"A-INT-005 canonical folded service leaf + cup","mount_translation_m":[.9235,.9,-.0092],"measured_contact_samples":n,"clear_of_existing_cup":exclusion,"max_plane_error_mm":maxerr,"deliberate_1mm_offset_failures":neg,"unobstructed_cup_center_depth_mm":first_cup}
	var disp={"engine":Engine.get_version_info().string,"renderer":"Headless real imported mesh/material/placement; no pixel claim. Original A-INT-005 unchanged.","checks":checks,"passed":checks.size()-fail.size(),"total":checks.size(),"failed":fail,"measurement":measurements}
	var out:=FileAccess.open(receipt,FileAccess.WRITE);out.store_string(JSON.stringify(disp,"  ")+"\n");out.close()
	print("BERYL_NATIVE ",disp.passed,"/",disp.total," fail=",fail)
	a.queue_free();quit(0 if fail.is_empty() else 2)
