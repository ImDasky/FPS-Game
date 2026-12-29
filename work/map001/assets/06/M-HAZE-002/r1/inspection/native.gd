extends SceneTree

var failures:Array=[]
var count:=0
var receiver:Node3D
var original_meshes:=0
var native_faces:=0
var optical_probes:=0
var original_hits:Array=[]
var assetroot:=OS.get_environment("MARSH_ASSET")
var medium
var mathref
var regs
var roles:Dictionary={}
var max_source_probe_mm:=0.0
var max_alpha_error:=0.0
var peak_ground_alpha:=0.0
func check(gate:bool,what:String):
	count+=1
	if not gate:failures.append(what)
func v(x:Array)->Vector3:return Vector3(x[0],x[1],x[2])
func b_to_g(x:Array)->Vector3:return Vector3(x[0],x[2],-x[1])
func _initialize():call_deferred("go")
func bind_mesh(part:Node3D,mi:MeshInstance3D,who:String,isglass:bool):
	var sh:=mi.mesh.create_trimesh_shape()
	check(sh!=null,who+" physical native surface")
	if not sh:return
	sh.backface_collision=true
	var body:=StaticBody3D.new();body.name="RayFixture";body.collision_layer=2 if isglass else 1;body.collision_mask=0;body.set_meta("source",who)
	var cs:=CollisionShape3D.new();cs.shape=sh;body.add_child(cs)
	mi.add_child(body);original_meshes+=1
	native_faces+=int(sh.get_faces().size()/3)
func stage():
	var cache={}
	for q in DirAccess.get_files_at("res://donor-geometry"):
		if q.ends_with(".obj"):cache[q]=load("res://donor-geometry/"+q)
	for row in regs.rows:
		var part:=Node3D.new();receiver.add_child(part);part.position=Vector3(row.x,row.y,row.z);part.rotation_degrees.y=row.yaw
		if row.key=="frontage":
			for name in cache:
				var mi:=MeshInstance3D.new();mi.mesh=cache[name];part.add_child(mi);bind_mesh(part,mi,name,"RibbonGlass" in name)
		else:
			var id:String={"road":"D-ROAD-001","curb":"D-CURB-001","walk":"D-SIDEWALK-001"}[row.key]
			var p=load("res://donor-geometry/"+id+"-Near.glb").instantiate();part.add_child(p)
			var nodes:Array=p.find_children("*","MeshInstance3D",true,false)
			if p is MeshInstance3D:nodes.append(p)
			for m in nodes:bind_mesh(part,m,id,false)
		roles[row.key]=int(roles.get(row.key,0))+1
func cast(o:Vector3,d:Vector3,mask:int=3)->Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(o,o+45.0*d.normalized(),mask);q.hit_back_faces=true
	return receiver.get_world_3d().direct_space_state.intersect_ray(q)
func probe(o:Vector3,d:Vector3,len_m:float,fine:int=0)->float:
	return mathref.optical(o,d,len_m,medium.get_node("Envelope").global_transform,medium.extinction_per_m,medium.maximum_opacity,medium.distance_fade_m,fine)
func go():
	regs=JSON.parse_string(FileAccess.get_file_as_string("res://receiver-register.json"))
	mathref=load(assetroot+"/MarshOptics.gd")
	var pf=load(assetroot+"/production/PF_URB_MarshbankCourtInversion_002.tscn")
	check(pf is PackedScene,"native packed resource")
	if pf==null:quit(2);return
	receiver=Node3D.new();root.add_child(receiver)
	stage()
	check(roles=={"road":3,"curb":6,"walk":6,"frontage":9},"authentic 24 native registrations")
	check(native_faces>20000,"source receiver triangle population")
	medium=pf.instantiate();receiver.add_child(medium);medium.position=Vector3(.45,0,-7.65)
	var other=pf.instantiate();receiver.add_child(other);other.position=Vector3(15,0,-3)
	var shell:MeshInstance3D=medium.get_node("Envelope")
	check(shell.mesh is BoxMesh and shell.mesh.get_faces().size()==36,"actual 12-triangle proxy")
	check(shell.global_position.distance_to(Vector3(.45,.52,-7.65))<.00001,"actual registered inversion base and center")
	check(shell.scale.distance_to(Vector3(5.33,.55,3.45))<.00001,"real finite dimensions")
	check(shell.cast_shadow==0 and shell.gi_mode==0,"no false shadow or indirect blocker")
	check(medium.find_children("*","CollisionObject3D",true,false).is_empty(),"actual prefab adds no collision")
	check(medium.find_children("*","WorldEnvironment",true,false).is_empty(),"no global environment")
	check(medium.find_children("*","Light3D",true,false).is_empty(),"no fake light")
	check(not medium.is_processing() and not medium.is_physics_processing(),"no per-frame scripted work")
	check(medium.get_node("Deadline").is_stopped(),"static-lifetime timer stays stopped")
	var mat=shell.material_override
	check(mat is ShaderMaterial,"local medium shader resource")
	check(mat!=other.get_node("Envelope").material_override,"instance optical materials isolated")
	check(mat.shader.code.contains("hint_depth_texture") and mat.shader.code.contains("RENDERER_COMPATIBILITY"),"actual renderer-depth branches")
	check(absf(mat.get_shader_parameter("extinction_per_m")-.052)<.000001,"authored extinction applied")
	other.extinction_per_m=0.0;check(not other.get_node("Envelope").visible and shell.visible,"zero extinction stops only selected pool")
	other.extinction_per_m=.04;other.maximum_opacity=0.0;check(not other.get_node("Envelope").visible,"zero cap clears selected pool")
	other.maximum_opacity=.16;other.effect_enabled=false;check(not other.get_node("Envelope").visible,"explicit disable clears the medium")
	other.distance_fade_m=Vector2(24,9);check(other.distance_fade_m==Vector2(24,25) and other.get_node("Envelope").visibility_range_end==26,"ordered finite culling")
	other.effect_enabled=true;other.lifetime_s=.02;check(not other.get_node("Deadline").is_stopped(),"finite deadline armed")
	await create_timer(.10).timeout; check(not other.effect_enabled and not other.get_node("Envelope").visible,"finite instance actually expires")
	check(shell.visibility_range_end==33.0,"native distance cutoff")
	check(probe(Vector3(-5,.28,-7.3),Vector3.RIGHT,12)>.12,"dense grade line actually visible")
	check(probe(Vector3(-5,1.55,-7.3),Vector3.RIGHT,12)==0.0,"eye-height horizontal line above cold pool")
	check(probe(Vector3(.4,.28,-2),Vector3.FORWARD,1.9)==0.0,"nearer occluder before pool")
	check(probe(Vector3(.4,.28,-2),Vector3.FORWARD,5.5)<probe(Vector3(.4,.28,-2),Vector3.FORWARD,15),"real occluders inside the pool attenuate only the visible segment")
	check(probe(Vector3(.45,.27,35),Vector3.FORWARD,70)==0.0,"haze does not become distant sky wash")
	for x in [-3.8,-1.1,1.4,3.6,5.2]:
		for z in [-4.5,-6.3,-8.2,-10.5]:
			for y in [.12,.29,.51,.78,1.05]:
				var o:=Vector3(-.8,1.62,-.7);var target:=Vector3(x,y,z);var d:=target-o
				var n:=probe(o,d,d.length());var h:=probe(o,d,d.length(),768);var err:=absf(n-h)
				max_alpha_error=maxf(max_alpha_error,err)
				check(err<.0031,"independent 768-step comparison "+str(target)+"="+str(err))
				check(n>=0 and n<=medium.maximum_opacity+.00001,"physical attenuation cap "+str(target))
	await physics_frame;await physics_frame
	var refs=JSON.parse_string(FileAccess.get_file_as_string("res://original-source-ray-probes.json"))
	for name in refs:
		var r=refs[name];var o:=v(r.camera.eye);var d:Vector3=(v(r.camera.target)-o).normalized()
		var right:=d.cross(Vector3.UP).normalized();var up:=right.cross(d).normalized()
		for key in r.probes:
			var m=r.probes[key];var xy=m.pixel_xy
			var ray=(d+right*(float(xy[0])/656.0-.5)*36.0/float(r.camera.lens_mm)+up*(.5-float(xy[1])/410.0)*36.0*410.0/656.0/float(r.camera.lens_mm)).normalized()
			var hit:=cast(o,ray);check(not hit.is_empty(),"original measured ray hit in native mesh "+name+"/"+key)
			if not hit.is_empty():
				var mm:float=hit.position.distance_to(b_to_g(m.world_point_B))*1000.0
				max_source_probe_mm=maxf(max_source_probe_mm,mm)
				check(mm<.24,"published original geometry registration "+name+"/"+key+"="+str(mm)+"mm")
				original_hits.append({"view":name,"probe":key,"matched_delta_mm":mm,"near_source_part":hit.collider.get_meta("source")})
		for iy in [115,160,195,235,262,285,310,340,367]:
			for ix in [60,122,207,294,368,438,503,594]:
				var ray=(d+right*(float(ix)/656-.5)*36.0/float(r.camera.lens_mm)+up*(.5-float(iy)/410)*36.*410/656/float(r.camera.lens_mm)).normalized()
				var hit=cast(o,ray,1);var dist=45. if hit.is_empty() else o.distance_to(hit.position)
				var a:=probe(o,ray,dist);var b:=probe(o,ray,dist,1024);var err:=absf(a-b)
				max_alpha_error=maxf(max_alpha_error,err);peak_ground_alpha=maxf(a,peak_ground_alpha)
				check(err<.0031,"native received actual depth integral "+name+"/"+str(ix)+"/"+str(iy));optical_probes+=1
				if name=="sill":check(a==0,"near sill stays clear "+str(ix)+"/"+str(iy))
	check(peak_ground_alpha>.055,"effect is measurable at first-person in original courtyard")
	var f:=FileAccess.open(OS.get_environment("MARSH_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify({"asset_id":"M-HAZE-002","engine":Engine.get_version_info().string,"host":assetroot,"checks":count,"failures":failures,"original_receiver_groups":roles,"mesh_instances":original_meshes,"faces_across_registered_fixture":native_faces,"source_probe_reprojection":original_hits,"max_original_point_registration_mm":max_source_probe_mm,"optical_probes":optical_probes,"max_analytic_alpha_error":max_alpha_error,"peak_sampled_receiver_alpha":peak_ground_alpha,"scope":"Headless native mesh, timing, opt-in controls and exact physical camera ray hits; not native shaded pixels, GPU performance or approval."},"  ")+"\n")
	print("MARSHBANK ",count," checks; failures ",failures)
	quit(0 if failures.is_empty() else 1)
