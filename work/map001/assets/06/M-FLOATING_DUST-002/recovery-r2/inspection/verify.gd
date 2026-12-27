extends SceneTree
var n=0;var bad=[]
func ck(q:bool,s:String):
	n+=1
	if not q:bad.append(s);printerr("FAIL: ",s)
func v3(v:Vector3):return [v.x,v.y,v.z]
func seen(fx):return fx.arrays[0].visible_instance_count+fx.arrays[1].visible_instance_count+fx.arrays[2].visible_instance_count
func hit(a,b,faces):
	for i in range(0,faces.size(),3):
		if Geometry3D.segment_intersects_triangle(a,b,faces[i],faces[i+1],faces[i+2])!=null:return true
	return false
func pack_t(tf:Transform3D):
	return [v3(tf.basis.x),v3(tf.basis.y),v3(tf.basis.z),v3(tf.origin)]
func _initialize():call_deferred("go")
func go():
	var src=OS.get_environment("VENN_HOME")
	var scene=load(src+"/PF_URB_Venn_FixedWindowDrift_002.tscn")
	var fx=scene.instantiate();fx.follow_viewport_camera=false;root.add_child(fx)
	await process_frame
	ck(not fx.live and seen(fx)==0 and not fx.is_processing(),"inactive by default and no process callback")
	ck(fx.arrays.size()==3 and fx.get_child_count()==3 and fx.get_class()=="Node3D","3 instanced surface families, no light, collision, audio or network object")
	var rawmesh=[];var counts=[];var alt=[];var surface_positive=0
	for k in 3:
		var mm:MultiMesh=fx.arrays[k];var mesh=mm.mesh;var arrays=mesh.surface_get_arrays(0)
		var vs=arrays[Mesh.ARRAY_VERTEX];var ix=arrays[Mesh.ARRAY_INDEX];var normals=arrays[Mesh.ARRAY_NORMAL]
		var faces=mesh.get_faces();var total=0.;var edge={}
		var keys=[]
		for i in range(0,faces.size(),3):
			var a=faces[i];var b=faces[i+1];var c=faces[i+2];total+=a.dot(b.cross(c))/6.
			for pair in [[a,b],[b,c],[c,a]]:
				var ka=var_to_str(pair[0]);var kb=var_to_str(pair[1]);var id=(ka+"|"+kb if ka<kb else kb+"|"+ka);edge[id]=int(edge.get(id,0))+1
		var paired=true;for e in edge.values():if e!=2:paired=false
		ck(vs.size()>50 and faces.size()/3>=24 and absf(total)>.11 and paired,"closed physical triangles in form "+str(k))
		var mat=mesh.surface_get_material(0);ck(mat.vertex_color_use_as_albedo and mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and mat.billboard_mode==BaseMaterial3D.BILLBOARD_DISABLED,"subdued non-billboard material "+str(k))
		ck(mm.transform_format==MultiMesh.TRANSFORM_3D and mm.use_colors and mm.instance_count==4 and mm.custom_aabb==fx.Bounds,"instancing and known culling extent "+str(k))
		var nodes=[];for v in faces:nodes.append(v3(v))
		rawmesh.append(nodes);counts.append(faces.size()/3)
	fx.set_enabled_effect(true);fx.set_process(false);fx.observe_manual(Vector3(2.,1.6,-1.),true)
	ck(seen(fx)==12,"12 near, not one generic emitter volume")
	var q=fx.evaluate(0,0.);ck(fx.authored_states[0][0].is_equal_approx(q[0]),"renderer submissions linked to authored transform at t=0")
	var active_digest=[];var gpu_transform_match=[];var total_samples=0;var minz=100.;var maxz=-100.;var minY=99.;var minSize=.1;var maxSize=0.;var minAlpha=1.;var maxAlpha=0.;var bad_bounds=0;var max_jump=0.;var last=[];var study=[]
	for i in 12:last.append(null)
	for step in 361:
		if step:fx.advance(1./30.)
		var frame=[]
		for i in 12:
			var k=i%3;var j=i/3;var state=fx.authored_states[i];var tf:Transform3D=state[0];var col:Color=state[1]
			minz=minf(minz,tf.origin.z);maxz=maxf(maxz,tf.origin.z);minY=minf(minY,tf.origin.y)
			minAlpha=minf(minAlpha,col.a);maxAlpha=maxf(maxAlpha,col.a);minSize=minf(minSize,tf.basis.get_scale().length());maxSize=maxf(maxSize,tf.basis.get_scale().length())
			if last[i]!=null:max_jump=maxf(max_jump,tf.origin.distance_to(last[i]))
			if not fx.Bounds.has_point(tf.origin):bad_bounds+=1
			last[i]=tf.origin;total_samples+=1
			if step==180:gpu_transform_match.append(fx.arrays[k].get_instance_transform(j).is_equal_approx(tf))
			if step%6==0:frame.append([pack_t(tf),[col.r,col.g,col.b,col.a]])
		if step%6==0:study.append({"time":fx.clock_time,"instances":frame})
	ck(total_samples==4332 and bad_bounds==0 and maxz<-.15 and minY>.49,"all states behind glass and above floor in declared bounds")
	ck(max_jump>0 and max_jump<.0022 and minAlpha>.11 and maxAlpha<=.241 and minSize>.0005 and maxSize<.0025,"slow bounded submillimetre-to-millimetre movement, not a flickering screen/turbulent plume")
	fx.observe_manual(Vector3(2.,1.6,-6.0),true);ck(seen(fx)==6,"middle distance half count")
	fx.observe_manual(Vector3(2.,1.6,-9.),true);var prev=fx.clock_time;fx.advance(1.);ck(seen(fx)==0 and fx.clock_time==prev,"distance culled with frozen simulation clock")
	fx.observe_manual(Vector3(2.,1.6,-1.),false);fx.advance(2.);ck(seen(fx)==0 and fx.clock_time==prev,"offscreen stays idle")
	fx.observe_manual(Vector3(2.,1.6,-1.),true);fx.set_reduced_motion(true);var still=fx.authored_states[0][0];fx.advance(4.);ck(seen(fx)==3 and fx.authored_states[0][0]==still and fx.clock_time==prev,"reduced-motion three stills held")
	fx.set_reduced_motion(false);fx.observe_camera(null);ck(seen(fx)==0,"missing camera suppresses auto mode")
	var cam=Camera3D.new();cam.fov=56;cam.near=.015;root.add_child(cam);cam.global_position=Vector3(2,1.5,-3.2);cam.look_at(Vector3(2.27,1.45,-1.2),Vector3.UP);cam.make_current();await process_frame
	fx.observe_camera(cam);ck(seen(fx)==12,"real camera sees the aperture volume")
	cam.position=Vector3(2,1.5,-4.4);cam.look_at(Vector3(2,1.5,-8.),Vector3.UP);fx.observe_camera(cam);ck(seen(fx)==0,"camera turned away is excluded")
	fx.set_enabled_effect(false);ck(not fx.is_processing() and seen(fx)==0,"disable removes renderable instances and callbacks")
	var geometry=OS.get_environment("VENN_RECEIVER")
	var meshfiles={"pane":"SM_URB_RibbonGlass_Wide_006.obj","mullionNear":"SM_URB_HollowRibbonFrames_006.obj","mullionFar":"SM_URB_HollowRibbonFrames_LOD1_006.obj","shellNear":"SM_URB_ThroughRibbonWall_006.obj","shellFar":"SM_URB_ThroughRibbonWall_LOD1_006.obj"}
	var imported={};for id in meshfiles:imported[id]=load(geometry+"/"+meshfiles[id]).get_faces()
	var paneBounds=AABB(imported.pane[0],Vector3.ZERO);for p in imported.pane:paneBounds=paneBounds.expand(p)
	ck(absf(paneBounds.size.z-.007)<.00004 and absf(paneBounds.position.z-.128)<.00004,"real original closed 7mm fixed pane, not an imaginary hole")
	var rgood=0;var unobstructed=0
	for j in [0,40,185,290,360]:
		for i in 12:
			var a=fx.evaluate(i,j/30.);var o=a[0].origin;var end=o+Vector3(-fx.Slope.x,-fx.Slope.y,1)*(0.34-o.z)
			if hit(o,end,imported.pane):rgood+=1
			if not hit(o,end,imported.mullionNear) and not hit(o,end,imported.shellNear) and not hit(o,end,imported.mullionFar) and not hit(o,end,imported.shellFar):unobstructed+=1
	ck(rgood==60 and unobstructed==60,"60 ray paths intersect actual closed glass and miss all near/far solid frame/masonry")
	var m1=hit(Vector3(1.128,1.97,-.55),Vector3(1.128,1.97,.36),imported.mullionNear)
	var m2=hit(Vector3(3.83,3.10,-.55),Vector3(3.83,3.10,.36),imported.shellNear)
	ck(m1 and m2 and not hit(Vector3(1.128,1.97,-.55),Vector3(1.128,1.97,.36),imported.pane),"misregistered mullion and masonry negative controls hit opaque geometry")
	var sx=OS.get_environment("VENN_STUDY")
	if sx!="":
		var fout=FileAccess.open(sx,FileAccess.WRITE);fout.store_string(JSON.stringify({"families_flat_triangles":rawmesh,"frames":study,"native_multimesh_readback_available":gpu_transform_match,"note":"CPU setter state; inspect raw native MultiMesh transform readback separately; no rendered pixels"}));fout.close()
	var result={"asset":"M-FLOATING_DUST-002 recovery R2","checks":n,"failures":bad,"driver":DisplayServer.get_name(),"engine":Engine.get_version_info().string,"triangles_per_family":counts,"states":total_samples,"actual_PaneBounds":[v3(paneBounds.position),v3(paneBounds.size)],"through_real_sheet":rgood,"clear_of_real_near_far_opaque_frame":unobstructed,"far_negative_controls":[m1,m2],"Z_range":[minz,maxz],"lowest_Y":minY,"maximum_per_30Hz_step_m":max_jump,"min_max_basis_length":[minSize,maxSize],"alpha":[minAlpha,maxAlpha],"raw_MultiMesh_transform_matches_per_instance":gpu_transform_match,"capture":"Native CPU Godot submissions and array geometry, not a native framebuffer."}
	var f=FileAccess.open(OS.get_environment("VENN_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print(JSON.stringify(result));cam.queue_free();fx.queue_free();quit(0 if bad.is_empty() else 2)
