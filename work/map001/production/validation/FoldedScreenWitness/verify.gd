extends SceneTree
## Headless actual native scene and extraction. Does not assert target GPU rendering.
const BASE="res://work/map001/production/validation/FoldedScreenWitness/ReceivingWitness.tscn"
var fail:Array[String]=[]
func ck(b:bool,label:String)->void:
	if not b:fail.append(label)
func _init()->void:call_deferred("verify")
func save_obj(a:Array,xf:Transform3D,path:String)->void:
	var f:=FileAccess.open(path,FileAccess.WRITE)
	var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	for vv in v:
		var p:Vector3=xf*vv;f.store_line("v %.9f %.9f %.9f"%[p.x,p.y,p.z])
	for u in uv:f.store_line("vt %.9f %.9f"%[u.x,u.y])
	for nn in n:
		var p:Vector3=(xf.basis*nn).normalized();f.store_line("vn %.9f %.9f %.9f"%[p.x,p.y,p.z])
	for i in range(0,ix.size(),3):
		var ids:=[ix[i]+1,ix[i+2]+1,ix[i+1]+1];f.store_line("f %d/%d/%d %d/%d/%d %d/%d/%d"%[ids[0],ids[0],ids[0],ids[1],ids[1],ids[1],ids[2],ids[2],ids[2]])
	f.close()
func hits(a:Array,x:float,y:float)->Array[float]:
	var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var zs:Array[float]=[]
	for i in range(0,ix.size(),3):
		var hit=Geometry3D.segment_intersects_triangle(Vector3(x,y,.07),Vector3(x,y,-.06),v[ix[i]],v[ix[i+1]],v[ix[i+2]])
		if hit!=null:
			var found:=false
			for z in zs:
				if absf(z-hit.z)<.0000003:found=true
			if not found:zs.append(hit.z)
	zs.sort();return zs
func geom(a:Array)->Dictionary:
	var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var deg:=0;var wrong:=0;var udeg:=0;var norm_error:=0.;var bb:=AABB(v[0],Vector3.ZERO)
	for p in v:bb=bb.expand(p)
	for nn in n:norm_error=maxf(norm_error,absf(nn.length()-1.))
	for i in range(0,ix.size(),3):
		var j:int=ix[i];var k:int=ix[i+1];var l:int=ix[i+2];var cr:Vector3=(v[k]-v[j]).cross(v[l]-v[j])
		if cr.length()<1e-14:deg+=1
		if absf((uv[k]-uv[j]).cross(uv[l]-uv[j]))<1e-12:udeg+=1
		if cr.dot(n[j]+n[k]+n[l])>1e-13:wrong+=1
	ck(deg==0,"degenerate triangles");ck(udeg==0,"degenerate UV triangles");ck(wrong==0,"winding vs authored normals");ck(norm_error<.00002,"non-unit normals");ck(uv.size()==v.size(),"uv missing")
	return {"vertices":v.size(),"triangles":ix.size()/3,"near_zero_area":deg,"degenerate_uv":udeg,"inverted_faces":wrong,"normal_length_error":norm_error,"bounds_m":[[bb.position.x,bb.position.y,bb.position.z],[bb.end.x,bb.end.y,bb.end.z]]}
func compare_mikk(a:Array)->Dictionary:
	var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var nr:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX];var ta:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
	ck(ta.size()==4*v.size(),"missing tangent array");var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for id in ids:
		st.set_normal(nr[id]);st.set_uv(uv[id]);st.add_vertex(v[id])
	st.generate_tangents()
	var mt:PackedFloat32Array=st.commit_to_arrays()[Mesh.ARRAY_TANGENT]
	var wrong_dir:=0;var wrong_sign:=0;var minimum:=1.
	for j in ids.size():
		var off:=ids[j]*4;var ref:=j*4;var aa:=Vector3(ta[off],ta[off+1],ta[off+2]);var bb:=Vector3(mt[ref],mt[ref+1],mt[ref+2]);var dp:=aa.dot(bb)
		minimum=minf(minimum,dp)
		if dp<.965:wrong_dir+=1
		if signf(ta[off+3])!=signf(mt[ref+3]):wrong_sign+=1
	ck(wrong_dir==0 and wrong_sign==0,"actual basis fails native Mikk reconstruction")
	return {"corners":ids.size(),"wrong_direction_beyond_15deg":wrong_dir,"wrong_handedness":wrong_sign,"minimum_direction_dot":minimum}
func verify()->void:
	var packed=load(BASE);if not packed:quit(2);return
	var w=packed.instantiate();root.add_child(w)
	var shell:MeshInstance3D=w.get_node("FoldedEnamelShell");var hd:MeshInstance3D=w.get_node("FourPaintedCapturedHeads");var sc:MeshInstance3D=w.get_node("InsetScreen")
	var sa:Array=shell.mesh.surface_get_arrays(0);var ha:Array=hd.mesh.surface_get_arrays(0);var qa:Array=sc.mesh.get_mesh_arrays();var verts:PackedVector3Array=sa[Mesh.ARRAY_VERTEX]
	var result:Dictionary={"native_mikk":{"shell":compare_mikk(sa),"heads":compare_mikk(ha),"original_screen":compare_mikk(qa)},"engine":Engine.get_version_info().string,"scope":"native cold host actual vertex geometry, physical dimensions and dependency reuse; not rendered Godot pixels or gameplay","shell":geom(sa),"heads":geom(ha),"screen":geom(qa)}
	ck(shell.mesh.surface_get_material(0)==hd.mesh.surface_get_material(0),"finish not shared");var mat:ShaderMaterial=shell.mesh.surface_get_material(0);ck(mat.resource_path.ends_with("K-PAINTED_SURFACE-003/production/MAT_URB_ServiceEnamel_Rolled_003.tres"),"wrong paint")
	var sm:ShaderMaterial=sc.mesh.material;ck(sm.shader.resource_path.ends_with("K-FABRIC-003/production/MAT_URB_InsectScreen_PlainWeave_003.gdshader"),"wrong screen");ck((sm.get_shader_parameter("metres_per_uv") as Vector2).is_equal_approx(Vector2(.240,.132)), "wrong screen UV metric")
	ck((sc.mesh.size as Vector2).is_equal_approx(Vector2(.240,.132)),"wrong pane");ck(is_equal_approx(sc.position.z,-.011),"wrong inset")
	var maxerr:=0.;var pairct:=0
	for st in w.stations:
		for j in w.COUNT:
			maxerr=maxf(maxerr,absf(verts[st.outer_first+j].distance_to(verts[st.inner_first+j])-w.THICK));pairct+=1
	ck(maxerr<.000001,"fold lost through thickness")
	var cut0=w.stations[0];var cut_last=w.stations[-1];var tang_end=w.stations[-2];var cn:=hits(sa,0.,0.);var left:=hits(sa,-.155,.017);var right:=hits(sa,.155,.017)
	ck(cn.is_empty(),"aperture obstructed by steel");ck(left.size()==2 and right.size()==2,"should have two real sheet faces");ck(absf(cut_last.z-tang_end.z-.0065)<1e-6,"missing hem return");ck(absf(cut0.z+.009)<1e-6,"missing interior lip")
	result["checks"]={"sheet_pair_count":pairct,"sheet_nominal_m":w.THICK,"largest_thickness_error_m":maxerr,"real_opening_center_shell_z_hits":cn,"left_shell_z_hits_m":left,"right_shell_z_hits_m":right,"skirt_centerline_depth_m":w.DEPTH,"outer_bend_radius_m":w.OUTER_BEND,"rolled_return_radius_m":w.HEM,"return_tangent_run_m":cut_last.z-tang_end.z,"inset_screen_center_z_m":sc.position.z,"lip_center_z_m":cut0.z,"edge_capture_each_side_m":.002,"paint_shared_between_shell_and_four_heads":true,"paint_shader":mat.shader.resource_path,"screen_shader":sm.shader.resource_path}
	var ets:=[]
	for entry in [[sa,shell,"native-shell"],[ha,hd,"native-heads"],[qa,sc,"native-pane"]]:
		var path:String="user://"+entry[2]+".obj";save_obj(entry[0],entry[1].transform,path);ets.append({"obj":entry[2]+".obj","sha256":FileAccess.get_sha256(path)})
	result["native_mesh_transfer"]=ets;result["errors"]=fail;result["pass"]=fail.is_empty()
	var f:=FileAccess.open("user://native-witness.json",FileAccess.WRITE);f.store_line(JSON.stringify(result,"  "));f.close();print("FOLDED_RECEIVER ",JSON.stringify(result));w.free();quit(0 if fail.is_empty() else 1)
