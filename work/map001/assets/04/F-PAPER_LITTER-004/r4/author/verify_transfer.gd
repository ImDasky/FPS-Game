extends SceneTree
var checks: Array = []
var info = {}
var fail: int = 0
func record(key: String, ok: bool, measured = null):
	checks.append({"check":key,"ok":ok,"value":measured})
	if not ok: fail += 1
func profile(vs: PackedVector3Array, tx: Transform3D) -> Dictionary:
	var mn=INF;var mx=-INF;var ct=0;var elevated=0
	for v in vs:
		var pos=tx*v;mn=minf(mn,pos.y);mx=maxf(mx,pos.y)
		if pos.y<.00015: ct+=1
		if pos.y>.002: elevated+=1
	return {"min_y_mm":mn*1000,"max_y_mm":mx*1000,"height_mm":(mx-mn)*1000,"contact_vertices":ct,"above_2mm":elevated,"acceptable":mn>-.00001 and mn<.00001 and mx-mn>.0158 and mx-mn<.0162 and ct>35 and elevated>25}
func _initialize():
	call_deferred("verify")
func verify():
	var args = OS.get_cmdline_user_args()
	if args.size() < 2:
		printerr("usage -- prefix output_json") 
		quit(2)
		return
	var p = args[0]
	if not p.ends_with("/"): p += "/"
	var scene = ResourceLoader.load(p+"F-PAPER_LITTER-004.tscn")
	record("PackedScene import resolves at supplied mount", scene is PackedScene, p)
	if not scene is PackedScene: quit(2);return
	var inst = scene.instantiate()
	get_root().add_child(inst)
	var near = inst.get_node("Near")
	var far = inst.get_node("Far")
	record("Near/Far meter thresholds meet at one breakpoint", is_equal_approx(near.visibility_range_end,1.8) and is_equal_approx(far.visibility_range_begin,1.8) and far.visibility_range_end==14.0)
	record("Nonblocking decorative asset", inst.find_children("*","CollisionObject3D",true,false).is_empty() and inst.find_children("*","CollisionShape3D",true,false).is_empty())
	record("Shared paper material condition", near.material_override == far.material_override and near.material_override is StandardMaterial3D)
	var mat=near.material_override
	if mat:
		record("Physical nonmetallic material; roughness + registered NormalGL bound",mat.metallic==0.0 and mat.normal_enabled and is_equal_approx(mat.normal_scale,1.0) and is_equal_approx(mat.metallic_specular,0.24))
		for pair in [[mat.albedo_texture,"_BaseColor.png"],[mat.roughness_texture,"_Roughness.png"],[mat.normal_texture,"_NormalGL.png"]]:
			var tex=pair[0]
			record("Exact texture resolved "+pair[1], tex is Texture2D and tex.resource_path.ends_with(pair[1]), tex.resource_path if tex is Texture2D else null)
			if tex:
				var im=tex.get_image()
				record("Actual mipmapped 1024 atlas "+pair[1],im != null and im.get_width()==1024 and im.get_height()==1024 and im.has_mipmaps(),im.get_mipmap_count() if im else null)
	for item in [[near,"Near",2808],[far,"Far",596]]:
		var node=item[0]
		var idtext:String=item[1]
		var count:int=item[2]
		var m=node.mesh
		record(idtext+": native ArrayMesh with exactly one surface",m is ArrayMesh and m.get_surface_count()==1)
		if not m is ArrayMesh or m.get_surface_count()!=1: continue
		var arr = m.surface_get_arrays(0)
		var vs:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
		var ns:PackedVector3Array=arr[Mesh.ARRAY_NORMAL]
		var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV]
		var tan:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT]
		var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
		var bb=m.get_aabb()
		var low:int=0
		var high:int=0
		var bad:int=0
		var bad_tri:int=0
		var bad_uv_area:int=0
		var min_double_area=2.0
		var exp_norm:int=0
		for i in vs.size():
			if vs[i].y < .00015: low+=1
			if vs[i].y > .002: high+=1
			if not vs[i].is_finite() or not ns[i].is_finite() or absf(ns[i].length()-1.0)>.002 or not uv[i].is_finite() or uv[i].x<0.0 or uv[i].x>1.0 or uv[i].y<0.0 or uv[i].y>1.0: bad+=1
			if tan.size()==vs.size()*4:
				if not is_finite(tan[4*i]) or not is_finite(tan[4*i+1]) or not is_finite(tan[4*i+2]) or absf(absf(tan[4*i+3])-1)>.005:bad+=1
		for i in range(0,ix.size(),3):
			var ia=ix[i];var ib=ix[i+1];var ic=ix[i+2]
			if mini(ia,mini(ib,ic))<0 or maxi(ia,maxi(ib,ic))>=vs.size():bad_tri+=1;continue
			var crossv=(vs[ib]-vs[ia]).cross(vs[ic]-vs[ia])
			var area=crossv.length()
			min_double_area=minf(min_double_area,area)
			if area<1.0e-13: bad_tri+=1
			if absf((uv[ib]-uv[ia]).cross(uv[ic]-uv[ia]))<1.0e-10:bad_uv_area+=1
			# Godot-native CW surface winding: exterior points against geometric cross.
			if crossv.normalized().dot((ns[ia]+ns[ib]+ns[ic]).normalized()) < -.40:exp_norm+=1
		record(idtext+": exact base triangle count",ix.size()==count*3,ix.size()/3)
		record(idtext+": all native triangle faces have geometric area",bad_tri==0,{"failed":bad_tri,"minimum_double_area_m2":min_double_area})
		record(idtext+": all texture triangles have finite nonzero area",bad_uv_area==0,bad_uv_area)
		record(idtext+": CW + outward normals consistent on all faces",exp_norm==count,exp_norm)
		record(idtext+": native UV, normal, tangent arrays and bounds",vs.size()>0 and vs.size()==ns.size() and vs.size()==uv.size() and tan.size()==vs.size()*4 and bad==0,{"uploaded_split_vertices":vs.size(),"bad":bad})
		record(idtext+": true 3D curl survives import; grounded patch + raised corner",bb.position.y>=-.00001 and bb.position.y<.00001 and bb.size.y>.0158 and bb.size.y<.0162 and low>35 and high>25,{"height_mm":bb.size.y*1000.0,"grounded_less_0.15mm":low,"above_2mm":high})
		record(idtext+": physical lateral extent in m",bb.size.x>.075 and bb.size.x<.076 and bb.size.z>.0399 and bb.size.z<.0402,[bb.size.x,bb.size.z])
		var cfg=ConfigFile.new()
		var err=cfg.load(m.resource_path+".import")
		record(idtext+": authored OBJ import disables quantized vertex compression and auto-generated LODs",err==OK and cfg.get_value("params","force_disable_mesh_compression",false)==true and cfg.get_value("params","generate_lods",true)==false)
	var baseverts:PackedVector3Array=near.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var baseprofile=profile(baseverts,near.global_transform)
	record("World-space physical grounding and curl",baseprofile.acceptable,baseprofile)
	var moved=near.global_transform;moved.origin.y+=.003
	var floatprofile=profile(baseverts,moved)
	record("Negative: identical mesh hovering 3mm is rejected",not floatprofile.acceptable and floatprofile.contact_vertices==0,floatprofile)
	var flatverts=baseverts.duplicate()
	for j in flatverts.size(): flatverts[j].y=.00001+.00015*flatverts[j].y/.01602
	var flatprofile=profile(flatverts,near.global_transform)
	record("Negative: same footprint with height collapsed is rejected",not flatprofile.acceptable and flatprofile.height_mm<.151,flatprofile)
	record("Distinct detail resources; far reduces triangles by more than 75%",near.mesh!=far.mesh and far.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()<near.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/4)
	var rpt={"asset":"F-PAPER_LITTER-004","engine":Engine.get_version_info().get("string"),"kind":"real headless Godot resource/geometry readback, not rendered pixels","mount":p,"checked":checks.size(),"passed":checks.size()-fail,"failed":fail,"checks":checks}
	var outf=FileAccess.open(args[1],FileAccess.WRITE);outf.store_string(JSON.stringify(rpt,"\t")+"\n");outf.close()
	print("Native:",checks.size()-fail,"/",checks.size()," at ",p)
	inst.queue_free();quit(1 if fail>0 else 0)
