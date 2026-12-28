extends SceneTree
var checks=0
var failed=[]
func ck(b:bool,n:String):
	checks+=1
	if not b:failed.append(n)
func _init():call_deferred("probe")
func probe():
	var a=OS.get_environment("RILL_HOME");var pf=load(a+"/production/PF_URB_RillwellSillTrickle_002.tscn") as PackedScene
	if pf==null:push_error("missing effect");quit(1);return
	var fx=pf.instantiate();var b=pf.instantiate();root.add_child(fx);root.add_child(b)
	await process_frame
	var meshnode=fx.get_node("SillContact") as MeshInstance3D;var m=meshnode.mesh as ArrayMesh;var mat=meshnode.material_override as ShaderMaterial
	var arr=m.surface_get_arrays(0);var pos:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var norms:PackedVector3Array=arr[Mesh.ARRAY_NORMAL]
	var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var param:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV2]
	var tangent:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT];var inds:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
	var src=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("RILL_JSON")))
	var normal_error=0.;var depth_error_m=0.;var uv_error=0.;var domain_error=0.;var hmin=1.;var hmax=0.;var behind=0
	var min_end=1.;var max_end=0.;var reverse=0;var tri_min=1.e10;var collapsed=0;var wrong=0
	ck(m.get_surface_count()==1,"one material surface");ck(pos.size()==src.verts.size() and pos.size()>2000,"actual indexed original source")
	ck(inds.size()==src.indices.size() and inds.size()==8352,"actual triangle count");ck(norms.size()==pos.size(),"normals")
	ck(tangent.size()==4*pos.size(),"tangents");ck(uv.size()==pos.size() and param.size()==pos.size(),"native UV0/UV2")
	ck(meshnode.transform.origin.is_equal_approx(Vector3(1.6,1.35,.25)),"original receiver pivot")
	for i in pos.size():
		var e=src.verts[i];var s=float(e[8]);var q=float(e[9]);var expected_n=Vector3(e[3],e[4],e[5]);var old=Vector3(e[0],e[1],e[2])
		normal_error=maxf(normal_error, (norms[i]-expected_n).length())
		uv_error=maxf(uv_error,(uv[i]-Vector2(e[6],e[7])).length());domain_error=maxf(domain_error,(param[i]-Vector2(s,.5*(q+1))).length())
		var h=(pos[i]-old).dot(expected_n);hmin=min(hmin,h);hmax=max(hmax,h)
		var w=.21+.09*exp(-pow((s-.60)/.12,2.0));var c=.13*sin(5.3*s-.4)
		var h0=.00008+.00011*pow(1-q*q,2.0)+.00021*pow(max(0.,1-pow((q-c)/w,2.0)),1.55)
		depth_error_m=maxf(depth_error_m,absf(h-h0))
		if h<=0.:behind+=1
		if abs(h-.002-h0)>.00199:wrong+=1
		min_end=min(min_end,param[i].x);max_end=max(max_end,param[i].x)
	for i in range(0,inds.size(),3):
		var a0=pos[inds[i]];var b0=pos[inds[i+1]];var c0=pos[inds[i+2]]
		var cross0=(b0-a0).cross(c0-a0);var area=cross0.length()*.5;tri_min=minf(tri_min,area)
		if area<3.e-15:collapsed+=1
		if cross0.dot(norms[inds[i]])>=0:reverse+=1
	ck(reverse==0,"all clockwise from front");ck(collapsed==0,"all fragments retain area");ck(normal_error<.00015,"native oct-encoded normal high precision");ck(uv_error<.00001,"exact donor UV0");ck(domain_error<.00001, "registered contact UV2")
	ck(depth_error_m<1.e-7,"measured meniscus rest separation");ck(hmin>.000079 and hmax>.000385 and hmax<=.000401,"true submillimetre base crown")
	ck(behind==0,"none behind receiver");ck(wrong==pos.size(),"negative 2 mm false seating rejected");ck(min_end==0 and max_end>.99999,"entire registered trail")
	ck(meshnode.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and meshnode.gi_mode==GeometryInstance3D.GI_MODE_DISABLED,"no GI/shadow cost pretending full hydration")
	ck(meshnode.visibility_range_end<=5.6 and meshnode.visibility_range_end>5.39,"distance cap");ck(not fx.is_processing(),"no per-frame callback")
	ck(fx.find_children("*","CollisionObject3D",true,false).is_empty(),"no collision");ck(fx.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"no additional audio")
	ck(mat!=b.get_node("SillContact").material_override,"independent material instance")
	var un=[]
	for row in mat.shader.get_shader_uniform_list():un.append(str(row.name))
	for n in ["mineral_color","mineral_roughness","mineral_normal","mineral_ao","cycle_s","intensity","hold_phase","phase_bias"]:ck(un.has(n),"uniform "+n)
	var imgs=[]
	for n in ["mineral_color","mineral_roughness","mineral_normal","mineral_ao"]:
		var t=mat.get_shader_parameter(n) as Texture2D
		ck(t!=null and t.get_width()==2048 and t.get_height()==2048,"retained original 2K map "+n)
		imgs.append(t.resource_path.get_file() if t else "")
	fx.freeze_at(.72);ck(absf(float(mat.get_shader_parameter("hold_phase"))-.72)<1.e-5,"frozen native phase");ck(absf(float(b.get_node("SillContact").material_override.get_shader_parameter("hold_phase"))+1.)<1.e-5,"no neighbor mutation")
	fx.intensity=0.;ck(not meshnode.visible,"zero output");fx.intensity=1.;fx.cycle_seconds=300;ck(fx.cycle_seconds==24.,"frequency cap")
	fx.lifetime_seconds=.12;fx.play();ck(meshnode.visible and fx.get_node("Lifetime").time_left>0,"one shot alive")
	for i in range(15):await process_frame
	ck(not meshnode.visible,"finite lifetime stops");fx.lifetime_seconds=0;fx.play();ck(meshnode.visible,"restart")
	fx.stop();ck(not meshnode.visible and b.get_node("SillContact").visible,"independent off")
	var info={"asset":"M-WATER_LEAK-002 Rillwell","engine":Engine.get_version_info().string,"renderer":"headless Dummy; no framebuffer or target GPU claim","checks":checks,"failures":failed,"vtx":pos.size(),"triangles":inds.size()/3,"actual_four_textures":imgs,"largest_source_normal_error":normal_error,"largest_source_uv0_error":uv_error,"largest_path_uv2_error":domain_error,"native_rest_height_m":[hmin,hmax],"max_source_rest_error_m":depth_error_m,"min_retained_face_area_m2":tri_min,"negative_002m_seat_rejected":wrong,"reversed":reverse,"collapsed":collapsed}
	var f=FileAccess.open(OS.get_environment("RILL_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify(info,"  ")+"\n");f.close();print(JSON.stringify(info))
	quit(0 if failed.is_empty() else 2)
