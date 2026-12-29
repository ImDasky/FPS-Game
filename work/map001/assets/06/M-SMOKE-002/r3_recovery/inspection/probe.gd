extends SceneTree
var failures:Array=[]
var checks:int=0
var observed:Dictionary={}
func ck(v:bool,m:String)->void:
	checks+=1
	if not v:failures.append(m)
func _initialize()->void:
	call_deferred("run")
func run()->void:
	var base=OS.get_environment("NATIVE_ROOT")
	var scene=load(base+"/production/PF_URB_RookwellDrift_002_R3_Recovery.tscn") as PackedScene
	ck(scene!=null,"real scene load")
	if scene==null:quit(1);return
	var a=scene.instantiate();root.add_child(a)
	var b=scene.instantiate();root.add_child(b)
	await process_frame
	var m=a.get_node("DensityEnvelope") as MeshInstance3D
	var n=b.get_node("DensityEnvelope") as MeshInstance3D
	var mat=m.material_override as ShaderMaterial
	ck(m.mesh is BoxMesh and m.mesh.get_faces().size()/3==12,"12 physical proxy triangles")
	ck(m.mesh.size.is_equal_approx(Vector3(2.18,3.44,1.52)),"continuous support corrected size")
	ck(m.position.is_equal_approx(Vector3(.48,1.18,-.12)),"preserved registered centre")
	ck(not m.visible and not n.visible and not a.effect_enabled,"both default off")
	ck(mat!=n.material_override and mat.shader!=null,"separate real instance materials")
	ck(m.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,"no proxy shadows")
	ck(m.gi_mode==GeometryInstance3D.GI_MODE_DISABLED,"no GI contribution")
	var j=JSON.parse_string(FileAccess.get_file_as_string("res://measure.json"))
	var knots:Array=[]
	for i in range(5):
		var v0=j.nodes[i].linear_incident_rgb
		var expected=Vector3(v0[0],v0[1],v0[2])
		var v=mat.get_shader_parameter("roof"+str(i))
		ck(v is Vector3 and v.distance_to(expected)<.000002,"actual material knot "+str(i))
		knots.append([v.x,v.y,v.z])
	observed["knots"]=knots
	ck(absf(float(mat.get_shader_parameter("scatter_fraction"))-.44)<.000002,"default decorative fraction")
	a.play()
	ck(m.visible and not n.visible,"local play")
	a.effect_enabled=false
	ck(not m.visible,"disable")
	a.effect_enabled=true
	a.reduce_motion=true
	ck(not m.visible,"reduce motion")
	a.reduce_motion=false
	ck(m.visible,"resume")
	a.visual_density=-1.
	ck(not m.visible and a.visual_density==0.,"density clamp")
	a.visual_density=.9
	a.opacity_cap=2.
	ck(abs(a.opacity_cap-.4)<.00001 and m.visible,"opacity clamp")
	a.opacity_cap=0.
	ck(not m.visible,"zero density")
	a.opacity_cap=.30
	for i in range(6):
		a.cycle=i
		var period=float(mat.get_shader_parameter("period_s"))
		ck(absf(period-[5.,6.,7.5,8.,10.,12.][i])<.00001 and fposmod(3600.,period)<.00001,"rollover safe "+str(i))
	for k in [-1.0,.30,.44,.68,3.0]:
		a.scatter_fraction=k
		ck(absf(float(mat.get_shader_parameter("scatter_fraction"))-clampf(k,.30,.68))<.000002,"fraction actual setter")
		ck(absf(float(n.material_override.get_shader_parameter("scatter_fraction"))-.44)<.000002,"sibling unaffected")
	a.scatter_fraction=.44
	a.fixed_cycle_phase=.25
	ck(absf(float(mat.get_shader_parameter("manual_phase"))-.25)<.00001,"fixed phase")
	a.fade_distances_m=Vector2(1.,0.)
	ck(a.fade_distances_m.is_equal_approx(Vector2(2,3)) and absf(m.visibility_range_end-4)<.00001,"nonzero fade")
	a.fade_distances_m=Vector2(18,34)
	ck(m.visibility_range_end==35.0,"correct cull")
	var nodes:Array=[a]
	for child in a.get_children():nodes.append(child)
	for child in nodes:
		ck(not child is CollisionObject3D and not child is Light3D and not child is AudioStreamPlayer3D,"no gameplay/light/audio node")
	a.lifetime_s=.06
	a.play()
	await create_timer(.15).timeout
	ck(not m.visible and not a.effect_enabled,"bounded deadline")
	var f=FileAccess.open(OS.get_environment("NATIVE_OUT"),FileAccess.WRITE)
	var out={"engine":Engine.get_version_info().string,"renderer":RenderingServer.get_current_rendering_method(),"driver":DisplayServer.get_name(),"checks":checks,"failures":failures,"native_readback":observed,"scope":"Cold instance/material/API readback only. Not an actual GPU image or performance result."}
	f.store_string(JSON.stringify(out,"  "))
	f.close()
	print("native checks:",checks," failures:",failures)
	a.queue_free();b.queue_free()
	await process_frame
	quit(0 if failures.is_empty() else 1)
