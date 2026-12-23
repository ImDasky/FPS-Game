extends Node
## Private G99 integration guard. No art is present in the normal staged arm.
const STOCK_WINDOW_PATH:="StockArchitecture/StockFacade/Facade_007"
const BURIED_RENDER_SLAB_PATH:="StockArchitecture/StockShell/Shell_001"
const G14_EXPECTED_VISUAL_FLOORS:=[&"Floor",&"InnerSlab"]
var _overlay:=OS.get_environment("G99_APPLY_EXISTING_VISUALS")=="1"
var _begun:=false

func _process(_delta:float) -> void:
	if _begun:return
	var world:=get_tree().current_scene
	if world==null or world.get_node_or_null("RelaySlice")==null:return
	_begun=true
	_run.call_deferred(world)

func _run(world:Node) -> void:
	var r:Node3D=world.get_node("RelaySlice")
	await get_tree().physics_frame
	await get_tree().physics_frame
	var physics_before:=_physics(r)
	var routes_before:=_authored_queries(r)
	var before_play:=_game_before_ready(world)
	if physics_before.static_objects.size()!=2 or physics_before.shapes.size()!=23 or physics_before.anchors.size()!=6 or 		not physics_before.navigation.is_empty() or not _route_shape_expected(routes_before) or r.has_node("StockArchitecture") or 		before_play.bodies!=0 or before_play.replicas!=0 or before_play.active_view:
		_fail("not the proven unmodified G63 collision/Ready baseline");return
	var art:Dictionary={}
	if _overlay:
		art=_existing_window(r)
		if art.is_empty():return
	elif ResourceLoader.exists("res://visual/relay_nested_window.glb") or ResourceLoader.exists("res://visual/relay_stock_architecture.glb"):
		_fail("normal staged arm unexpectedly contains optional art");return
	var after_play:=_game_before_ready(world)
	var physics_after:=_physics(r)
	var routes_after:=_authored_queries(r)
	if before_play!=after_play or physics_before!=physics_after or routes_before!=routes_after:
		_fail("art stage altered the app's pre-Ready state or actual collision/routes/markers");return
	var row:Dictionary={"event":"native_opt_in_guard","role":world._role,"optional_enabled":_overlay,
		"physics":physics_before,"stock_pose_route_queries":routes_before,"exact_physics_and_probe_equality":true,
		"game_state_before_and_after":before_play,"exact_game_state_equality":true,"art":art}
	print("G99 "+JSON.stringify(row))

func _existing_window(r:Node3D) -> Dictionary:
	var shell:StaticBody3D=r.get_node("Shell")
	var original_meshes:Dictionary={}
	var render_to_replace:Array[String]=[]
	for child in shell.get_children():
		if child is MeshInstance3D:
			if child.get_script()!=null or child.get_child_count()!=0 or not child.visible:
				_fail("G14 suppression candidate is not a proven render-only unaltered shell child");return {}
			original_meshes[String(child.name)]=[child.get_instance_id(),child.mesh.get_instance_id(),_frame(child.global_transform)]
			if child.name not in G14_EXPECTED_VISUAL_FLOORS:render_to_replace.append(String(child.name))
	render_to_replace.sort()
	if original_meshes.size()!=71 or render_to_replace.size()!=69:
		_fail("G14 receiver's original shell proxy names do not match");return {}
	var architecture=load("res://visual/optional_architecture.gd")
	var retrofit=load("res://visual/optional_nested_window.gd")
	if architecture==null or retrofit==null or retrofit.install(r)!=null:
		_fail("optional window must not install without the exact G14 receiver");return {}
	var overlay:Node3D=architecture.install(r)
	if overlay==null or overlay.global_transform!=Transform3D.IDENTITY or architecture.install(r)!=null or not _render_subtree_only(overlay):
		_fail("unmapped G14 visual hierarchy or duplicate mount");return {}
	var hidden:Array[String]=[]
	var visible:Array[String]=[]
	for child in shell.get_children():
		if child is MeshInstance3D:
			var key:=String(child.name)
			if original_meshes[key]!=[child.get_instance_id(),child.mesh.get_instance_id(),_frame(child.global_transform)]:
				_fail("G14 replaced or moved an original shell render child");return {}
			if child.visible:visible.append(key)
			else:hidden.append(key)
	hidden.sort();visible.sort()
	if hidden!=render_to_replace or visible!=["Floor","InnerSlab"]:
		_fail("G14 stacked shell meshes instead of exactly suppressing their render proxies");return {}
	var target:MeshInstance3D=r.get_node_or_null(STOCK_WINDOW_PATH)
	if target==null:
		_fail("exact existing G14 window batch not found");return {}
	var node_id:=target.get_instance_id()
	var mesh_id:=target.mesh.get_instance_id()
	var before_arrays:Array=retrofit.read_arrays(target.mesh)
	if before_arrays.is_empty():
		_fail("G14 original receiver was not native indexed geometry");return {}
	var triangles_before:int=before_arrays[Mesh.ARRAY_INDEX].size()/3
	var reference_neighbors:=_overlay_neighbors(r,overlay)
	var stock_material:Material=target.mesh.surface_get_material(0)
	var swap=retrofit.install(r)
	if swap==null or retrofit.install(r)!=null:
		_fail("G84 did not fit the exact stock relay batch once");return {}
	var after_arrays:Array=retrofit.read_arrays(target.mesh)
	if after_arrays.is_empty():
		_fail("G84 did not leave the actual native replacement geometry");return {}
	var triangles_after:int=after_arrays[Mesh.ARRAY_INDEX].size()/3
	var neighbor_after:=_overlay_neighbors(r,overlay)
	if target.get_instance_id()!=node_id or target.mesh.get_instance_id()==mesh_id or triangles_before!=864 or triangles_after!=1020 or 		target.mesh.surface_get_material(0)!=stock_material or reference_neighbors.size()!=51 or reference_neighbors!=neighbor_after:
		_fail("G84 didn't replace the old segment in place or changed another mesh");return {}
	# G14 notes its lower slab is masked by the preserved G03 floor. Suppress
	# only that proven render-only slab to avoid carrying both surfaces in G99.
	var buried:=r.get_node_or_null(BURIED_RENDER_SLAB_PATH) as MeshInstance3D
	var floor_mesh:=shell.get_node("Floor") as MeshInstance3D
	if buried==null or buried.get_child_count()!=0 or buried.get_script()!=null or buried.mesh==null or 			not buried.visible or buried.global_transform!=Transform3D.IDENTITY or buried.mesh.get_surface_count()!=1:
		_fail("buried render slab is not the exact detachable G14 leaf");return {}
	var over: AABB=floor_mesh.global_transform*floor_mesh.get_aabb()
	var below: AABB=buried.global_transform*buried.get_aabb()
	var floor_hi:=over.end
	var slab_hi:=below.end
	if absf(slab_hi.y - (-.012))>.0001 or floor_hi.y-slab_hi.y<.010 or below.position.x<over.position.x or 		below.position.z<over.position.z or slab_hi.x>floor_hi.x or slab_hi.z>floor_hi.z:
		_fail("lower mesh cannot be safely suppressed as proven under the preserved proxy floor");return {}
	buried.hide()
	var visible_arch:=0
	var art_count:=0
	for leaf in overlay.find_children("*","MeshInstance3D",true,false):
		art_count+=1
		if leaf.is_visible_in_tree():visible_arch+=1
	if art_count!=52 or visible_arch!=51 or buried.is_visible_in_tree() or not target.is_visible_in_tree():
		_fail("optional art/node visibility count or duplicate suppression not exact");return {}
	return {"target_path":STOCK_WINDOW_PATH,"native_window_triangles_before_after":[triangles_before,triangles_after],
		"same_receiver_and_graphite":true,"other_native_overlay_mesh_resources_unchanged_at_swap":51,
		"source_overlay_node_count":art_count,"render_overlay_visible":visible_arch,
		"g14_shell_proxy_meshes_suppressed":hidden,"original_render_floor_kept":visible,
		"only_additional_suppression_path":BURIED_RENDER_SLAB_PATH,
		"under_floor_m":floor_hi.y-slab_hi.y,"buried_slab_native_aabb":[_vec(below.position),_vec(slab_hi)],"proxy_floor_aabb":[_vec(over.position),_vec(floor_hi)],
		"added_collision_nodes":0,"added_navigation_nodes":0,"duplicate_overlay_and_window_mounts_rejected":true,
		"standalone_kit_not_instanced":true}

func _render_subtree_only(node:Node) -> bool:
	if node.get_script()!=null or node.get_class() not in ["Node3D","MeshInstance3D"]:
		return false
	for child in node.get_children():
		if not _render_subtree_only(child):return false
	return true

func _overlay_neighbors(r:Node3D,overlay:Node3D) -> Dictionary:
	var found:Dictionary={}
	for v in overlay.find_children("*","MeshInstance3D",true,false):
		var leaf:=v as MeshInstance3D
		var key:=String(r.get_path_to(leaf))
		if key!=STOCK_WINDOW_PATH:
			found[key]=[leaf.get_instance_id(),leaf.mesh.get_instance_id(),_frame(leaf.global_transform),leaf.visible,leaf.cast_shadow,leaf.layers]
	return found

func _physics(r:Node3D) -> Dictionary:
	var native:Dictionary={}
	var polys:Dictionary={}
	var markers:Dictionary={}
	var nav:Array[String]=[]
	for n in r.find_children("*","CollisionObject3D",true,false):
		var x:=n as CollisionObject3D
		native[String(r.get_path_to(x))]=[x.get_class(),_frame(x.global_transform),x.collision_layer,x.collision_mask]
	for n in r.find_children("*","CollisionShape3D",true,false):
		var x:=n as CollisionShape3D
		if not (x.shape is BoxShape3D):
			_fail("outside pinned rigid collision inventory")
			return {"static_objects":native,"shapes":{},"anchors":{},"navigation":nav}
		polys[String(r.get_path_to(x))]=[_frame(x.global_transform),x.disabled,x.shape.get_class(),_vec(x.shape.size)]
	for n in r.find_children("*","Marker3D",true,false):
		markers[String(r.get_path_to(n))]=_frame(n.global_transform)
	for kind in ["NavigationRegion3D","NavigationLink3D","NavigationObstacle3D","NavigationAgent3D"]:
		for n in r.find_children("*",kind,true,false):
			nav.append(String(r.get_path_to(n)))
	return {"static_objects":native,"shapes":polys,"anchors":markers,"navigation":nav}

func _authored_queries(r:Node3D) -> Dictionary:
	var result:Dictionary={}
	var space:=r.get_world_3d().direct_space_state
	var screen:StaticBody3D=r.get_node("LowScreen")
	if absf(screen.position.x-1.47)>.0001:
		return {}
	for x in [-.60,0.0,.60]:
		for radius in [.18,.30]:
			for forward:bool in [true,false]:
				var start_z:=9.0 if forward else -3.1
				var end_z:=-3.1 if forward else 9.0
				var shape:=CapsuleShape3D.new()
				shape.height=1.70;shape.radius=radius
				var q:=PhysicsShapeQueryParameters3D.new()
				q.shape=shape;q.transform=Transform3D(Basis.IDENTITY,Vector3(x,.885,start_z))
				q.motion=Vector3(0,0,end_z-start_z);q.collision_mask=1;q.margin=0.0
				result["%.2f|%.2f|%s"%[x,radius,forward]]=Array(space.cast_motion(q))
	for marker:Marker3D in r.get_node("Markers").get_children():
		var p:=marker.global_position
		var ray:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.04,p-Vector3.UP*.04,1)
		var hit:=space.intersect_ray(ray)
		result[String(marker.name)]=not hit.is_empty() and absf(hit.position.y)<.001
	return result

func _route_shape_expected(cases:Dictionary) -> bool:
	if cases.size()!=18:return false
	for k in cases:
		if cases[k] is bool:
			if not cases[k]:return false
		else:
			if cases[k].size()!=2:return false
			var clearance:bool=not k.begins_with("0.60|0.30")
			if (cases[k][0]==1.0)!=clearance:return false
	return true

func _game_before_ready(world:Node) -> Dictionary:
	var session:Dictionary={}
	if world._lobby!=null:session=world._lobby.snapshot()
	return {"round_id":world._round_id,"declared_round":world._declared_round,"phase":world._phase,"lobby":session,
		"bodies":world._bodies.size(),"replicas":world._replicas.size(),"active_view":is_instance_valid(world._view),
		"expected_result":world._expected_result,"goal_frame":world._goal_frame,"score_receipts":world._result_receipts.duplicate(),
		"checkpoint_queued":world._checkpoint_queued}

func _vec(v:Vector3) -> Array:
	return [v.x,v.y,v.z]

func _frame(t:Transform3D) -> Array:
	return [_vec(t.basis.x),_vec(t.basis.y),_vec(t.basis.z),_vec(t.origin)]

func _fail(reason:String) -> void:
	print("G99 "+JSON.stringify({"event":"failure","why":reason}))
	get_tree().quit(5)
