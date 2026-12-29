extends SceneTree
var failures=[]
var checks=0
func ck(v:bool,label:String):
	checks+=1
	if not v:failures.append(label)
func _initialize():run.call_deferred()
func run():
	var base=OS.get_environment("CALDER_ROOT")
	var s=load(base+"/production/PF_URB_CalderDampTrail_003_R2.tscn") as PackedScene
	if not s:quit(1);return
	var a=s.instantiate();root.add_child(a)
	var b=s.instantiate();root.add_child(b)
	await process_frame
	var wall=a.get_node("WallSkin");var ground=a.get_node("PavingSkin")
	ck(not wall.visible and not ground.visible,"default disabled")
	ck(wall.mesh.get_faces().size()/3==4,"exact wall triangles")
	ck(ground.mesh.get_faces().size()/3==589,"589 physical pavement triangles")
	var max_wall_error=0.0
	for v in wall.mesh.get_faces():max_wall_error=maxf(max_wall_error,absf(v.x+.00035))
	ck(max_wall_error<.000051,"observed native 50-micron quantization of authored 0.35mm wall offset; remains on front")
	ck(abs(ground.mesh.get_aabb().position.x+.75)<.000002,"actual ground bounded footprint")
	ck(ground.mesh.get_aabb().size.y>.001,"physical unequal original pavement relief")
	ck(wall.material_override!=b.get_node("WallSkin").material_override,"local material ownership")
	ck(wall.material_override.get_shader_parameter("pavement")==false and ground.material_override.get_shader_parameter("pavement")==true,"actual region distinction")
	ck(a.find_children("*","CollisionObject3D",true,false).size()==0,"no collision")
	a.effect_enabled=true
	ck(wall.visible and ground.visible and not b.get_node("WallSkin").visible,"local toggle")
	a.strength=-1;ck(not wall.visible and not ground.visible,"zero strength")
	a.strength=2;ck(wall.visible and ground.visible and a.strength==1.0,"bounded strength")
	ck(abs(wall.material_override.get_shader_parameter("strength")-1.)<.00001,"actual uniform value")
	ck(abs(b.get_node("WallSkin").material_override.get_shader_parameter("strength")-.65)<.00001,"sibling unchanged")
	a.fade_distances_m=Vector2(0,0);ck(wall.visibility_range_end==3.0 and ground.visibility_range_end==3.0,"range safe")
	ck(wall.cast_shadow==0 and ground.cast_shadow==0 and wall.gi_mode==0 and ground.gi_mode==0,"no proxy GI/shadows")
	a.effect_enabled=false;ck(not wall.visible and not ground.visible,"dry control")
	var f=FileAccess.open(OS.get_environment("CALDER_OUT"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks":checks,"failures":failures,"max_wall_vertex_plane_error_m":max_wall_error,"wall_bounds":str(wall.mesh.get_aabb()),"ground_bounds":str(ground.mesh.get_aabb()),"scope":"Actual clean editable native mesh and state readback; no native renderer appearance."},"  "));f.close()
	quit(0 if failures.is_empty() else 1)
