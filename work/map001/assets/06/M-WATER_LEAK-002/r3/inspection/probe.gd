extends SceneTree
var errs=[];var checks=0
func ck(b:bool,name:String):
	checks+=1
	if not b:errs.append(name)
func _init():call_deferred("run")
func run():
	var p=load(OS.get_environment("LENS_PREFAB")) as PackedScene
	if not p:push_error("no scene");quit(1);return
	var fx=p.instantiate();var b=p.instantiate();root.add_child(fx);root.add_child(b);await process_frame
	var lens=fx.get_node("PinLens");var skin=fx.get_node("SillContact");var lm:ShaderMaterial=lens.material_override;var rm:ShaderMaterial=skin.material_override;var m:ArrayMesh=lens.mesh;var source=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LENS_SRC")))
	var a=m.surface_get_arrays(0);var pts:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var data:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2];var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	ck(m.get_surface_count()==1,"one native lens surface");ck(source.faces.size()==ids.size()/3 and pts.size()==source.base_rows.size(),"true registered mesh arrays");ck(lens.position==skin.position and lens.position==Vector3(1.6,1.35,.25),"identical receiver pivot")
	var hh=0.;var pe=0.;var ne=0.;var ue=0.;var he=0.;var edge={};var vv=0.;var finite_n=0
	for k in pts.size():
		var row=source.base_rows[k];var z=source.peak_normals[k];var nn=Vector3(row[3],row[4],row[5]);var peak=Vector3(row[0],row[1],row[2])+nn*float(row[10])
		pe=maxf(pe,pts[k].distance_to(peak));ne=maxf(ne,n[k].distance_to(Vector3(z[0],z[1],z[2])));ue=maxf(ue,uv[k].distance_to(Vector2(row[6],row[7])));he=maxf(he,absf(data[k].x-row[10]));hh=maxf(hh,data[k].x)
		if n[k].is_finite() and absf(n[k].length()-1.)<.0001:finite_n+=1
	for k in range(0,ids.size(),3):
		var ii=ids[k];var jj=ids[k+1];var kk=ids[k+2];vv-=pts[ii].dot(pts[jj].cross(pts[kk]))/6.
		for pair in [[ii,jj],[jj,kk],[kk,ii]]:
			var k0=Vector2i(mini(pair[0],pair[1]),maxi(pair[0],pair[1]));edge[k0]=edge.get(k0,0)+1
	var bad=0
	for v in edge.values():
		if v!=2:bad+=1
	ck(bad==0 and edge.size()>4000,"all actual edges closed exactly twice");ck(finite_n==pts.size(),"every peak normal finite");ck(ne<.00016,"native-baked surface normals");ck(pe<1.e-7,"actual closed envelope positions");ck(he<2.e-8 and hh>.002 and hh<.0023,"real positive curvature");ck(ue<.000002,"registered original UV0");ck(vv>.000000085 and vv<.000000105,"closed fluid volume");ck(lm!=b.get_node("PinLens").material_override and rm!=b.get_node("SillContact").material_override,"no per-instance cross contamination")
	var us=[]
	for u in lm.shader.get_shader_uniform_list():us.append(str(u.name))
	for k in ["cycle_s","phase_bias","hold_phase","intensity"]:ck(us.has(k),"new optical control "+k)
	ck("hint_screen_texture" in lm.shader.code and "refract(" in lm.shader.code and "ALBEDO=vec3(0.)" in lm.shader.code,"already-lit substrate and dielectric shader loads");ck(lens.visibility_range_end<2.4 and skin.visibility_range_end<=5.6,"separate range bounds")
	fx.freeze_at(.68);ck(absf(float(lm.get_shader_parameter("hold_phase"))-.68)<.00001 and absf(float(rm.get_shader_parameter("hold_phase"))-.68)<.00001,"body and bead can be held synchronously")
	fx.cycle_seconds=5.6;ck(absf(float(lm.get_shader_parameter("cycle_s"))-5.6)<.00001 and absf(float(rm.get_shader_parameter("cycle_s"))-5.6)<.00001,"same cycle")
	fx.intensity=0;ck(not lens.visible and not skin.visible and b.get_node("PinLens").visible,"zero independent of neighbor")
	fx.intensity=1;fx.lifetime_seconds=.1;fx.play();ck(lens.visible and skin.visible and fx.get_node("Lifetime").time_left>0,"play synchronously")
	for i in range(11):await process_frame
	ck(not lens.visible and not skin.visible,"life completed in both");fx.lifetime_seconds=0;fx.play();ck(lens.visible and skin.visible,"restart");fx.stop();ck(not lens.visible and not skin.visible,"off");ck(not fx.is_processing(),"no per-frame GDScript");ck(fx.find_children("*","CollisionObject3D",true,false).is_empty(),"no gameplay collision")
	var ld=m.get("_surfaces")[0].get("lods",[]);var expected=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LENS_LOD_SOURCE")));var verified=[]
	ck(ld.size()==4,"two real serialized index LODs read from the actual referenced mesh")
	if ld.size()==4:
		for i in 2:
			var src=expected[["mid","far"][i]];var data0:PackedByteArray=ld[2*i+1];var off=0;var mismatches=0
			for face in src:
				for id in face:
					if data0.decode_u16(off)!=int(id):mismatches+=1
					off+=2
			ck(off==data0.size() and mismatches==0,"full LOD index stream "+str(i));verified.append(src.size())
	var out={"reopened_lower_lod_triangles":verified,"asset":"M-WATER_LEAK-002 R3 preserved lens and separated transmission","engine":Engine.get_version_info().string,"renderer":"Godot headless; not a GPU image","checks":checks,"failed":errs,"vertices":pts.size(),"triangles":ids.size()/3,"closed_edges":edge.size(),"nonmanifold_edges":bad,"reopened_mesh_volume_ml":vv*1000000.,"max_positions_error_m":pe,"max_peak_height_m":hh,"max_peak_norm_error":ne,"UV0_error":ue,"source_freeze_controls":true,"GPU_color_depth_and_screen_transfer_not_measured":true}
	var ff=FileAccess.open(OS.get_environment("LENS_OUT"),FileAccess.WRITE);ff.store_string(JSON.stringify(out,"  ")+"\n");ff.close();print(JSON.stringify(out));quit(0 if errs.is_empty() else 2)
