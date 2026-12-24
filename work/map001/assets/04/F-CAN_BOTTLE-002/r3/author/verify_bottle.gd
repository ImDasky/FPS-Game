extends SceneTree
var rows:Array=[]
var bad=0
func test(key:String,ok:bool,measured=null):
	rows.append({"check":key,"pass":ok,"value":measured})
	if not ok:bad+=1
func _initialize():call_deferred("go")
func top_at(fa:PackedVector3Array,x:float,z:float)->float:
	var best=-INF
	for i in range(0,fa.size(),3):
		var a=fa[i];var b=fa[i+1];var c=fa[i+2]
		var x1=b.x-a.x;var z1=b.z-a.z;var x2=c.x-a.x;var z2=c.z-a.z;var det=x1*z2-x2*z1
		if absf(det)<1.0e-13:continue
		var u=((x-a.x)*z2-(z-a.z)*x2)/det;var v=(x1*(z-a.z)-z1*(x-a.x))/det
		if minf(u,v)>=-.00001 and u+v<=1.00001:best=maxf(best,a.y+u*(b.y-a.y)+v*(c.y-a.y))
	return best
func go():
	var a=OS.get_cmdline_user_args();var path=a[0];var s=load(path+"/F-CAN_BOTTLE-002.tscn").instantiate();get_root().add_child(s);var near=s.get_node("Near");var far=s.get_node("Far")
	test("Portable prefab loads at the actual host mount",s is Node3D and near is MeshInstance3D and far is MeshInstance3D,path)
	test("Assigned nonoverlap LOD ranges",near.visibility_range_begin==0 and near.visibility_range_end==2.5 and far.visibility_range_begin==2.5 and far.visibility_range_end==22.0)
	test("Light litter excludes collision intentionally",s.find_children("*","CollisionObject3D",true,false).is_empty() and s.find_children("*","CollisionShape3D",true,false).is_empty())
	var m=near.material_override;test("Both tiers share one actual opaque nonmetal material",m is StandardMaterial3D and m==far.material_override and m.metallic==0 and m.normal_enabled and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
	var mem=0
	for pair in [[m.albedo_texture,"BaseColor"],[m.roughness_texture,"Roughness"],[m.normal_texture,"NormalGL"]]:
		var t=pair[0];test("Resolved correct "+pair[1]+" source",t!=null and t.resource_path.ends_with(pair[1]+".png"),t.resource_path)
		var im:Image=t.get_image();test("Actual 512² mipmapped "+pair[1],im.get_width()==512 and im.get_height()==512 and im.has_mipmaps(),[im.get_width(),im.get_mipmap_count(),im.get_data_size()]);mem+=im.get_data_size()
	for pair in [[near,"near",10552],[far,"far",2096]]:
		var mesh=pair[0].mesh;var tier=pair[1];test(tier+" native ArrayMesh/single surface",mesh is ArrayMesh and mesh.get_surface_count()==1)
		var arr=mesh.surface_get_arrays(0);var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX];var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=arr[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var ta:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT];var box=mesh.get_aabb();var low=0;var movedlow=0;var nerr=0;var terr=0;var invalid=0;var zeroarea=0;var uv_area=0;var winderr=0
		for j in v.size():
			if v[j].y<.0004:low+=1
			if v[j].y+.004<.0004:movedlow+=1
			if not v[j].is_finite() or not uv[j].is_finite() or uv[j].x<0 or uv[j].x>1 or uv[j].y<0 or uv[j].y>1:invalid+=1
			if not n[j].is_finite() or absf(n[j].length()-1.0)>.002:nerr+=1
			if ta.size()==v.size()*4:
				if not is_finite(ta[j*4]) or not is_finite(ta[j*4+1]) or not is_finite(ta[j*4+2]) or absf(absf(ta[j*4+3])-1)>.005:terr+=1
		for j in range(0,idx.size(),3):
			var ia=idx[j];var ib=idx[j+1];var ic=idx[j+2];var cross=(v[ib]-v[ia]).cross(v[ic]-v[ia]);var un=(n[ia]+n[ib]+n[ic]).normalized()
			if cross.length()<1.0e-13:zeroarea+=1
			if cross.normalized().dot(un)>-.249:winderr+=1
			if absf((uv[ib]-uv[ia]).cross(uv[ic]-uv[ia]))<.000000001:uv_area+=1
		test(tier+" exact base tris and valid uploaded arrays",idx.size()/3==pair[2] and v.size()==n.size() and v.size()==uv.size() and ta.size()==v.size()*4,[idx.size()/3,v.size()])
		test(tier+" native SI scale and grounded origin",box.size.x>.193 and box.size.x<.197 and box.size.z>.085 and box.size.z<.088 and box.size.y>.047 and box.size.y<.050 and absf(box.position.y)<.00001 and low>3,[box.size.x,box.size.y,box.size.z,low])
		test(tier+" all authored normals tangents and UV coordinates finite",invalid+nerr+terr==0,[invalid,nerr,terr])
		test(tier+" exterior winding/normal agreement",winderr==0,winderr);test(tier+" no collapsed triangles",zeroarea==0,zeroarea);test(tier+" no zero-area UV triangles",uv_area==0,uv_area)
		test(tier+" identical floated 4mm fails contact gate",movedlow==0,movedlow)
	var faces=near.mesh.get_faces();var cf=load("res://qa/UndentedControl.obj").get_faces();var relief=[]
	for probe in [Vector2(-.065,-.023),Vector2(-.055,-.012),Vector2(-.050,.001),Vector2(-.043,.012),Vector2(-.038,.026)]:
		var pos=top_at(faces,probe.x,probe.y);var control=top_at(cf,probe.x,probe.y);var mm=(control-pos)*1000;relief.append(mm)
		test("Geometric pressure dent at "+str(probe),is_finite(pos) and is_finite(control) and mm>4.0,mm)
	for probe in [Vector2(.014,-.004),Vector2(.021,.010)]:
		var delta=1000*absf(top_at(faces,probe.x,probe.y)-top_at(cf,probe.x,probe.y));test("Undamaged panel preserved at "+str(probe),delta<.13,delta)
	test("Far tier triangle reduction exceeds 65%",far.mesh.get_faces().size()<near.mesh.get_faces().size()*.35)
	var rpt={"asset":"F-CAN_BOTTLE-002","kind":"cold relocated Godot 4.8 native resource + actual imported geometry. Not a game screenshot/physics/target GPU.","engine":Engine.get_version_info().get("string"),"mount":path,"passed":rows.size()-bad,"total":rows.size(),"failed":bad,"actual_decoded_atlas_payload_with_mips_bytes":mem,"checks":rows}
	var file=FileAccess.open(a[1],FileAccess.WRITE);file.store_string(JSON.stringify(rpt,"\t")+"\n");file.close();print(rows.size()-bad,"/",rows.size()," native bottle probes passed.");s.queue_free();quit(1 if bad else 0)
