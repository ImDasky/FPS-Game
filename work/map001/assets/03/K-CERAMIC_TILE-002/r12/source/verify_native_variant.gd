extends SceneTree
func _initialize(): call_deferred("run")
var checks=[]
func gate(s,p,d=""):checks.append({"name":s,"pass":bool(p),"detail":str(d)})
func run():
	var base=OS.get_cmdline_user_args()[0];var aroot=base+"/r1/production/";var p=base+"/r12/production/"
	var b=load(aroot+"PF_Bramridge_OpticalTierFloorPeriod.tscn").instantiate()
	var c=load(p+"PF_Bramridge_AlternateCleanTilePeriod.tscn").instantiate()
	gate("unchanged node counts",b.get_child_count()==32 and c.get_child_count()==32)
	var changes=0
	for src in b.get_children():
		var n=c.get_node(NodePath(String(src.name)));var old=src.material_override;var new=n.material_override
		gate("actual identical mesh and transform and tier interval "+n.name,n.mesh==src.mesh and n.transform==src.transform and n.visibility_range_begin==src.visibility_range_begin and n.visibility_range_end==src.visibility_range_end)
		if String(n.name) in ["Tile31Near","Tile31Far","Tile32Near","Tile32Far"]:
			changes+=1
			gate("only existing stock material links with local corrected color and roughness crop "+n.name,new is ShaderMaterial and new.get_shader_parameter("color_scan")==old.albedo_texture and new.get_shader_parameter("normal_scan")==old.normal_texture and new.get_shader_parameter("arm_scan")==old.roughness_texture and old.roughness_texture==old.ao_texture)
			var uniforms=[]
			for u in new.shader.get_shader_uniform_list():uniforms.append(str(u.name))
			gate("engine reads named shader uniforms "+n.name,"color_scan" in uniforms and "normal_scan" in uniforms and "arm_scan" in uniforms and "corrected_color_crop" in uniforms and "corrected_roughness_crop" in uniforms,uniforms)
		else:gate("untouched material id "+n.name,new==old)
	gate("four bounded sections only changed",changes==4)
	var fixture=load(p+"PF_Bramridge_ActualFourPeriodVariantFixture.tscn").instantiate()
	gate("one original three real corrected periods",fixture.get_child_count()==4)
	for z in range(2):
		for x in range(2):
			var q=fixture.get_node("Period%d%d"%[x,z])
			gate("exact repeat transform %d%d"%[x,z],q.position.distance_to(Vector3(x*2.26,0,z*2.26))<0.00001 and q.get_child_count()==32)
			var q31=q.get_node("Tile31Near")
			gate("period variant correct %d%d"%[x,z],q31.material_override==((b if x==0 and z==0 else c).get_node("Tile31Near").material_override))
	var pm1=load(p+"TEX_Bramridge_ActualScan_OpticalStainRepairCrop_RGBA.png").get_image();var pm2=load(p+"TEX_Bramridge_ActualScan_RoughnessRepairCrop.png").get_image()
	gate("real 160x172 mip mapped crops",pm1.get_size()==Vector2i(160,172) and pm2.get_size()==pm1.get_size() and pm1.has_mipmaps() and pm2.has_mipmaps())
	var nonzero=0;var borders=0
	for y in range(172):
		for x in range(160):
			var alpha=pm1.get_pixel(x,y).a
			if alpha>0:nonzero+=1
			if (x==0 or x==159 or y==0 or y==171) and abs(alpha)>0.0001:borders+=1
	gate("actual imported exact alpha mask, zero boundary",nonzero==14247 and borders==0,[nonzero,borders])
	var count=0
	for ch in checks:
		if ch.pass:count+=1
		else:print("FAIL ",ch)
	var report={"passed":count,"total":checks.size(),"engine":Engine.get_version_info().string,"scope":"Headless Godot native source resource and shader uniform readback; does not establish GPU compilation/render parity.","checks":checks}
	var f=FileAccess.open("res://variant-result.json",FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));print(count,"/",checks.size());fixture.free();b.free();c.free();quit(0 if count==checks.size() else 1)
