extends SceneTree
var rows:Array=[]
var fails:Array=[]
func ck(n:String,p:bool,e=null):
	rows.append({"id":n,"pass":p,"observed":e})
	if not p:fails.append(n)
func ray(a:Vector3,b:Vector3,mask:int=1)->Dictionary:
	return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask))
func _init():call_deferred("run")
func run():
	var pp='res://Map001/Props/B-TRAFFIC_LIGHT-001/PF_BriarCourt_'
	var lit=load(pp+'SteadyRed.tscn').instantiate();var dark=load(pp+'Unlit.tscn').instantiate()
	root.add_child(lit);root.add_child(dark);dark.position.x=2.1
	for inst in [lit,dark]:
		ck(inst.name+"_id",inst.get_meta("asset_id","")=="B-TRAFFIC_LIGHT-001")
		var light_nodes=inst.find_children("*","Light3D",true,false);ck(inst.name+"_inert_no_lights_scripts",light_nodes.size()==0 and inst.get_script()==null)
		var sum={}
		for tier in ['Near','Far']:
			var ct=0
			for role in ['case','zinc','seal','red','amber','green']:
				var m:MeshInstance3D=inst.get_node(tier+"_"+role)
				var mat:StandardMaterial3D=m.material_override
				var ok=true;var uvs=true;var channels=true;var cur=0
				for sid in m.mesh.get_surface_count():
					var ar=m.mesh.surface_get_arrays(sid);var ps=ar[Mesh.ARRAY_VERTEX];uvs=uvs and ar[Mesh.ARRAY_TEX_UV]!=null and ar[Mesh.ARRAY_TEX_UV].size()==ps.size();ok=ok and ar[Mesh.ARRAY_NORMAL]!=null and ar[Mesh.ARRAY_NORMAL].size()==ps.size();cur+=int(ar[Mesh.ARRAY_INDEX].size()/3)if ar[Mesh.ARRAY_INDEX]!=null else int(ps.size()/3)
				ct+=cur
				ck(str(inst.name)+tier+role+"_actual_imported_uv_normals",ok and uvs and cur>0,cur)
				ck(str(inst.name)+tier+role+"_native_pbr_and_window",mat is StandardMaterial3D and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null and m.visibility_range_begin==(0.0 if tier=="Near"else 8.0) and m.visibility_range_end==(8.0 if tier=="Near"else 75.0))
				var e=(inst==lit and role=='red')
				ck(str(inst.name)+tier+role+"_steady_reference",mat.emission_enabled==e and (not e or mat.emission_texture!=null))
			sum[tier]=ct
		ck(str(inst.name)+"_load_triangles",sum.Near==22436 and sum.Far==7720,sum)
		ck(str(inst.name)+"_static_colliders_present",inst.get_node("StaticCollision").get_child_count()==13)
	for role in ['case','zinc','seal','red','amber','green']:
		for tier in ['Near','Far']:
			ck("both_appearances_share_actual_mesh_"+tier+role,lit.get_node(tier+"_"+role).mesh==dark.get_node(tier+"_"+role).mesh)
	await physics_frame;await physics_frame
	for i in range(3):
		var cy=[2.104,2.381,2.658][i];var hit=ray(Vector3(0,cy,.3),Vector3(0,cy,0))
		ck("convex_covered_optic_"+str(i),not hit.is_empty()and abs(hit.position.z-.0802)<.002,hit.get("position"))
		var crown=ray(Vector3(0,cy+.15,.14),Vector3(0,cy+.055,.14))
		ck("actual_open_visor_crown_"+str(i),not crown.is_empty()and crown.position.y>cy+.10,crown.get("position"))
		ck("visor_below_lens_is_open_"+str(i),ray(Vector3(0,cy-.072,.145),Vector3(0,cy-.072,.089)).is_empty())
	var pole=ray(Vector3(-.1,1.34,-.115),Vector3(-.30,1.34,-.115));ck("real_post_contact",not pole.is_empty() and pole.position.x<-.220 and pole.position.x>-.24,pole.get("position"))
	for x in [-.345,-.205]:
		for z in [-.178,-.052]:
			var pl=ray(Vector3(x,-.055,z),Vector3(x,.015,z));ck('true_plinth_grade_'+str(x)+str(z),not pl.is_empty()and abs(pl.position.y)<.001,pl.get("position"))
	var gap=ray(Vector3(0,1.2,.10),Vector3(0,1.2,-.14));ck("passage_below_head_open",gap.is_empty())
	var ng=StaticBody3D.new();ng.collision_layer=2;root.add_child(ng);var sh=CollisionShape3D.new();var bx=BoxShape3D.new();bx.size=Vector3(.54,3.02,.49);sh.shape=bx;sh.position=Vector3(-.12,1.5,0);ng.add_child(sh)
	await physics_frame;await physics_frame
	var ctl=ray(Vector3(0,1.20,.40),Vector3(0,1.2,-.21),2);ck("reject_whole_fixture_box",not ctl.is_empty()and gap.is_empty())
	var f=FileAccess.open("res://briar-native-result.json",FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"B-TRAFFIC_LIGHT-001","engine":Engine.get_version_info().string,"scope":"Passive Map001 decorative game dressing. Assembles both static appearances in native Godot only. No route/control logic, interactive signal, full map or GPU claim.","passed":rows.size()-fails.size(),"count":rows.size(),"failed":fails,"rows":rows},"  "));f.close()
	print('BRIAR_NATIVE ',rows.size()-fails.size(),'/',rows.size(),' ',fails);quit(0 if fails.is_empty()else 1)
