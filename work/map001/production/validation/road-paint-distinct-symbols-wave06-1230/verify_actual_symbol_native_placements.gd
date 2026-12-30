extends SceneTree
const P="res://work/map001/assets/03/"
const STOCK="res://work/map001/assets/03/K-ASPHALT-004/r1/production/"
var checks:Array=[]
var stats:Array=[]
func gate(name:String,ok:bool,fact:Variant=null):
	checks.append({"check":name,"pass":ok,"observed":fact})
func _initialize():
	call_deferred("_run")
func projected(mat:ShaderMaterial,world:Vector3)->Vector2:
	var origin:Vector3=mat.get_shader_parameter("receiver_origin_world_m")
	var x:Vector3=mat.get_shader_parameter("receiver_world_to_local_row_x")
	var z:Vector3=mat.get_shader_parameter("receiver_world_to_local_row_z")
	var d:=world-origin
	return Vector2(x.dot(d),z.dot(d))
func rect_signed(p:Vector2,h:Vector2)->float:
	var d=p.abs()-h
	return maxf(d.x,d.y)
func capsule_signed(p:Vector2,a:Vector2,b:Vector2,r:float)->float:
	var ab=b-a
	return (p-a-ab*clampf((p-a).dot(ab)/ab.length_squared(),0.0,1.0)).length()-r
func shape(p:Vector2,kind:int)->float:
	var sd:=10.0
	if kind==2:
		var v=Vector2(absf(p.x),p.y)
		sd=minf(rect_signed(v-Vector2(.95,-.605),Vector2(.045,.245)),rect_signed(v-Vector2(.805,-.805),Vector2(.19,.045)))
	elif kind==3:
		var outer=rect_signed(p,Vector2(.92,.66))
		var frame=maxf(outer,-rect_signed(p,Vector2(.84,.58)))
		var d=10.0
		for c in [-.9,-.45,0.0,.45,.9]:d=minf(d,absf(p.x-p.y-c))
		sd=minf(frame,maxf(outer,d/sqrt(2.0)-.035))
	elif kind==4:
		var v=[Vector2(-.48,-.18),Vector2(-.02,-.18),Vector2(-.18,.23),Vector2(.29,.21),Vector2(.48,-.18),Vector2(.24,.39),Vector2(.38,.39),Vector2(-.27,.27),Vector2(-.09,.27),Vector2(-.18,.27)]
		sd=minf(absf(p.distance_to(v[0])-.24),absf(p.distance_to(v[4])-.24))-.032
		for e in [[0,1],[0,2],[2,1],[2,3],[1,3],[3,4],[3,5],[5,6],[7,8],[2,9]]:
			sd=minf(sd,capsule_signed(p,v[e[0]],v[e[1]],.024))
	return 1.0-smoothstep(-.002,.002,sd)
func local_mask(mat:ShaderMaterial,world:Vector3,kind:int)->float:
	var center:Vector2=mat.get_shader_parameter("mark_center_local_m")
	var p=projected(mat,world)-center
	return shape(p.rotated(-float(mat.get_shader_parameter("rotation_rad"))),kind)
func fixed_old_mask(world:Vector3,kind:int)->float:
	return shape(Vector2(world.x,world.z)-Vector2(1.25,1.25),kind)
func _run():
	var defs=[
		["L-ROAD_MARKING-003","ParkingBayCorners",2,"003",[Vector2(.95,-.55),Vector2(.70,-.805),Vector2(-.95,-.55),Vector2(-.70,-.805)],[Vector2.ZERO,Vector2(.95,.55),Vector2(.50,-.805)]],
		["L-ROAD_MARKING-004","LoadingZoneHatch",3,"004",[Vector2.ZERO,Vector2(.9,0),Vector2(.45,0),Vector2(-.45,0)],[Vector2(.225,0),Vector2(1.04,0),Vector2(0,1.0)]],
		["L-ROAD_MARKING-005","CycleWaymark",4,"005",[Vector2(-.48,.06),Vector2(.48,-.42),Vector2(-.02,-.18),Vector2(-.18,.27),Vector2(.30,.39)],[Vector2(-.48,-.31),Vector2(.48,-.31),Vector2(0,.65)]]
	]
	var mat_stock=load(STOCK+"MAT_Halewick_Physical.tres")
	for d in defs:
		var slot:String=d[0]
		var name:String=d[1]
		var kind:int=d[2]
		var old_dir=P+"L-ROAD_MARKING-001/draft02-local-receiver/native/"
		var new_dir=P+slot+"/draft01-symbol-family/native/"
		var mname="MAT_URB_"+name+"_"+d[3]+".tres"
		var fname="PF_URB_"+name+"_DraftFixture.tscn"
		var old_mat=load(old_dir+"MAT_URB_PedestrianCrossingBars_001.tres")
		var new_template=load(new_dir+mname)
		var old_fixture=load(old_dir+"PF_URB_PedestrianCrossingBars_DraftFixture.tscn")
		var new_fixture=load(new_dir+fname)
		gate(slot+" prior and new exact native template/fixture resources",old_mat is ShaderMaterial and new_template is ShaderMaterial and old_fixture is PackedScene and new_fixture is PackedScene)
		if not old_mat is ShaderMaterial or not new_template is ShaderMaterial or not old_fixture is PackedScene or not new_fixture is PackedScene:continue
		var param_ok=true
		for p in ["base_color","base_normal","base_roughness","base_ao","rotation_rad","coverage","paint_roughness","edge_feather_m"]:
			param_ok=param_ok and old_mat.get_shader_parameter(p)==new_template.get_shader_parameter(p)
		param_ok=param_ok and old_mat.get_shader_parameter("mark_center_local_m")==new_template.get_shader_parameter("mark_center_local_m") and new_template.get_shader_parameter("marking_kind")==kind
		gate(slot+" all original source maps and shared coating/anchor parameters exact; intended new marking kind",param_ok)
		var texture_ok=0
		var texfacts=[]
		for texname in ["base_color","base_normal","base_roughness","base_ao"]:
			var texture:Texture2D=new_template.get_shader_parameter(texname)
			if texture==null:continue
			var imp:Image=texture.get_image().duplicate() as Image
			var direct=Image.load_from_file(texture.resource_path)
			if imp==null or direct==null or imp.is_empty() or direct.is_empty():continue
			var mips=imp.get_mipmap_count()
			imp.clear_mipmaps();imp.convert(Image.FORMAT_RGB8);direct.convert(Image.FORMAT_RGB8)
			var exact=imp.get_data()==direct.get_data()
			if exact and mips==10 and imp.get_size()==Vector2i(1024,1024):texture_ok+=1
			texfacts.append([texname,str(imp.get_size()),mips,exact,imp.get_data().size()])
		gate(slot+" actual native four imported stock texture decodes exact with ten lower mips",texture_ok==4,texfacts)
		var control=old_fixture.instantiate();root.add_child(control)
		var cmap:Dictionary={}
		for n in control.find_children("*","MeshInstance3D",true,false):
			cmap[str(control.get_path_to(n))]=n
		gate(slot+" actual original 32 mesh fixture",cmap.size()==32,cmap.size())
		var transforms=[Transform3D.IDENTITY,Transform3D(Basis.IDENTITY,Vector3(8,0,0))]
		# Quarter-turn around painted local center so old center still matches but off-center orientation is genuinely wrong.
		var basis=Basis(Vector3.UP,PI/2)
		var center=Vector3(1.25,0,1.25)
		transforms.append(Transform3D(basis,center-basis*center))
		var placements:Array=[]
		var materials:Array=[]
		var old_cases:Array=[]
		for ix in range(transforms.size()):
			var f=new_fixture.instantiate()
			f.transform=transforms[ix]
			root.add_child(f)
			placements.append(f)
			var bm=f.bound_material
			materials.append(bm)
			gate(slot+" placement %d valid rigid actual bound material instance"%ix,f.binding_valid and bm is ShaderMaterial and bm!=new_template and bm.shader==new_template.shader)
			if not bm is ShaderMaterial:continue
			var material_same=true
			for p in ["base_color","base_normal","base_roughness","base_ao","marking_kind","rotation_rad","paint_color","coverage","paint_roughness","edge_feather_m","mark_center_local_m"]:
				material_same=material_same and bm.get_shader_parameter(p)==new_template.get_shader_parameter(p)
			gate(slot+" placement %d all original source texture/paint parameters shared"%ix,material_same)
			var found=f.find_children("*","MeshInstance3D",true,false)
			var exact=0;var bound=0;var vertices=0;var max_coord_error=0.0
			for n in found:
				var original=cmap.get(str(f.get_path_to(n)))
				if original==null:continue
				var ref_pose=control.global_transform.affine_inverse()*original.global_transform
				var cand_pose=f.global_transform.affine_inverse()*n.global_transform
				if n.mesh==original.mesh and ref_pose.is_equal_approx(cand_pose) and is_equal_approx(n.visibility_range_begin,original.visibility_range_begin) and is_equal_approx(n.visibility_range_end,original.visibility_range_end):exact+=1
				if n.material_override==bm:bound+=1
				for surface in n.mesh.get_surface_count():
					var arr=n.mesh.surface_get_arrays(surface)
					var va:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
					for v in va:
						var expect:Vector3=ref_pose*v
						var actual=projected(bm,n.global_transform*v)
						max_coord_error=maxf(max_coord_error,actual.distance_to(Vector2(expect.x,expect.z)))
						vertices+=1
			gate(slot+" placement %d all native original meshes relative transform/LOD and native material binds exact"%ix,exact==32 and bound==32 and found.size()==32,[exact,bound,found.size()])
			gate(slot+" placement %d actual all vertex local coordinate world reconstruction <=10um"%ix,max_coord_error<=.00001 and vertices>0,[vertices,max_coord_error])
			gate(slot+" placement %d no collision introduced"%ix,f.find_children("*","CollisionObject3D",true,false).is_empty())
			var samples=d[4]+d[5]
			var sample_error=0.0;var observed:Array=[]
			for p in samples:
				var local=Vector3(p.x+1.25,0,p.y+1.25)
				var world=f.global_transform*local
				var expect=shape(p,kind)
				var actual=local_mask(bm,world,kind)
				var old=fixed_old_mask(world,kind)
				sample_error=maxf(sample_error,absf(expect-actual))
				observed.append({"local_offset":[p.x,p.y],"expected":expect,"draft02":actual,"old_world_fixed":old})
			old_cases.append(observed)
			gate(slot+" placement %d transformed actual native param mask samples invariant"%ix,sample_error<=.00001,sample_error)
			var correct=true
			for j in range(observed.size()):
				correct=correct and ((j<d[4].size() and observed[j]["draft02"]>.99999) or (j>=d[4].size() and observed[j]["draft02"]<.00001))
			gate(slot+" placement %d all predeclared positive and negative physical role samples"%ix,correct,observed)
			stats.append({"slot":slot,"placement":ix,"native_transformed_vertex_count":vertices,"native_max_meter_coordinate_error":max_coord_error,"actual_inverse_uniform_origin":str(bm.get_shader_parameter("receiver_origin_world_m")),"actual_inverse_uniform_x":str(bm.get_shader_parameter("receiver_world_to_local_row_x")),"actual_inverse_uniform_z":str(bm.get_shader_parameter("receiver_world_to_local_row_z")),"sample_readback":observed})
		gate(slot+" actual 3 unique per-placement materials sharing original template shader",materials.size()==3 and materials[0]!=materials[1] and materials[0]!=materials[2] and materials[1]!=materials[2])
		gate(slot+" prior fixed world-anchor translation negative reproduced exactly",old_cases.size()==3 and old_cases[0][0]["old_world_fixed"]>.99999 and old_cases[1][0]["old_world_fixed"]<.00001 and old_cases[1][0]["draft02"]>.99999,old_cases[1][0] if old_cases.size()>1 else null)
		var rotated_negative=0
		for sample in old_cases[2]:
			if absf(sample["expected"]-sample["old_world_fixed"])>.99:rotated_negative+=1
		gate(slot+" quarter-turn fixed world anchor fails at asymmetric role probe",rotated_negative>0,rotated_negative)
		# Live transform of previously bound original placement: notification must update only its instance.
		var f0=placements[0]
		var unaffected=materials[1].get_shader_parameter("receiver_origin_world_m")
		f0.position=Vector3(-3,0,4)
		f0.rotation=Vector3(0,PI/6,0)
		await process_frame
		var mat0:ShaderMaterial=materials[0]
		var live=projected(mat0,f0.global_transform*Vector3(1.55,0,1.47))
		gate(slot+" dynamic actual transform notification updates existing material only",live.distance_to(Vector2(1.55,1.47))<=.00001 and mat0.get_shader_parameter("receiver_origin_world_m")==f0.global_transform.origin and materials[1].get_shader_parameter("receiver_origin_world_m")==unaffected,[str(live),str(mat0.get_shader_parameter("receiver_origin_world_m"))])
		gate(slot+" template parameter origin remains unchanged after independent placements",new_template.get_shader_parameter("receiver_origin_world_m")==Vector3.ZERO)
		# Explicit unsupported scaling negative; originals restored, then same exact material on rigid restore.
		f0.scale=Vector3(1.2,1,1)
		await process_frame
		var original_count=0
		for n in f0.find_children("*","MeshInstance3D",true,false):
			if n.material_override==mat_stock:original_count+=1
		gate(slot+" nonrigid scaled-root deliberately rejected restores actual source material",not f0.binding_valid and original_count==32,original_count)
		f0.scale=Vector3.ONE
		await process_frame
		var rebound=0
		for n in f0.find_children("*","MeshInstance3D",true,false):
			if n.material_override==mat0:rebound+=1
		gate(slot+" restored rigid placement rebinds all native source nodes",f0.binding_valid and rebound==32,rebound)
		var first=f0.find_children("*","MeshInstance3D",true,false)[0]
		first.material_override=mat_stock
		var count=0
		for n in f0.find_children("*","MeshInstance3D",true,false):
			if n.material_override==mat0:count+=1
		first.material_override=mat0
		gate(slot+" deliberate bad one missing material bind detected/restored",count==31 and first.material_override==mat0,count)
		for f in placements:f.free()
		control.free()
	_finish()
func _finish():
	var passed=0
	for row in checks:
		if row["pass"]:passed+=1
	var report={"scope":"Actual Godot original native meshes, texture decode/mip data, local-transform shader parameters and fixture material instance readback; numeric source mask evaluation from observed transforms; no actual GPU or optics","engine":Engine.get_version_info(),"pass_count":passed,"count":checks.size(),"checks":checks,"actual_placements":stats}
	var args=OS.get_cmdline_user_args()
	if args.size()>0:
		var f=FileAccess.open(args[0],FileAccess.WRITE)
		if f!=null:f.store_string(JSON.stringify(report,"\t"))
	print("ACTUAL DISTINCT ROAD SYMBOL NATIVE PLACEMENTS ",passed,"/",checks.size())
	quit(0 if passed==checks.size() else 1)
