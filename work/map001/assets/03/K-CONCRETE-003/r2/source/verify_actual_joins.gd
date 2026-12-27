extends SceneTree
# Real native prefabs meeting along +X and +Y. Native returned geometry, never source masks.
const P="res://Map001/Materials/K-CONCRETE-003/PF_URB_Serrin_BoardCast_003.tscn"
func _initialize():call_deferred("run")
func edge(inst:MeshInstance3D,axis:int,high:bool,off:float)->Array:
	var mesh=inst.mesh as ArrayMesh;var a=mesh.surface_get_arrays(0);var pts:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var r=[]
	var target=(.768 if axis==0 else .512) if high else 0.
	for p in pts:
		var v=inst.global_transform*p
		if absf((p.x if axis==0 else p.y)-target)<.000002:
			r.append(Vector3((v.y if axis==0 else v.x)*1000.,v.z*1000.,((v.x if axis==0 else v.y)-off)*1000.))
	r.sort_custom(func(a,b):return a.x<b.x)
	return r
func interp(e:Array,t:float)->Vector2:
	var l:=0;var h:=e.size()-1
	while h-l>1:
		var i=int((l+h)/2)
		if e[i].x<=t:l=i
		else:h=i
	var a:Vector3=e[l];var b:Vector3=e[h];var s=clampf((t-a.x)/maxf(.000001,b.x-a.x),0.,1.)
	return Vector2(lerpf(a.y,b.y,s),lerpf(a.z,b.z,s))
func run():
	var packed=load(P);var rows=[];var failures=[];var ok:=0
	for axis in [0,1]:
		for ta in ["Near","Far"]:
			for tb in ["Near","Far"]:
				var a=packed.instantiate();var b=packed.instantiate();root.add_child(a);root.add_child(b)
				var diff=.768 if axis==0 else .512;b.position=Vector3(diff,0,0) if axis==0 else Vector3(0,diff,0)
				var ea=edge(a.get_node(ta),axis,true,diff);var eb=edge(b.get_node(tb),axis,false,diff);b.position.z+=.001
				var wrong=edge(b.get_node(tb),axis,false,diff);var max_h:=0.;var max_xy:=0.;var reject_sum:=0;var per=[]
				for i in 2049:
					var t=float(i)/2048.*(512. if axis==0 else 768.);var p=interp(ea,t);var q=interp(eb,t);var wc=interp(wrong,t)
					max_h=maxf(max_h,absf(p.x-q.x));max_xy=maxf(max_xy,absf(p.y-q.y));per.append(absf(p.x-q.x))
					if absf(p.x-wc.x)>.03:reject_sum+=1
				per.sort();var passed=max_h<.02 and max_xy<.008 and reject_sum==2049
				if not passed:failures.append(str(axis)+":"+ta+"→"+tb)
				else:ok+=1
				rows.append({"axis":"+X" if axis==0 else "+Y","from":ta,"to":tb,"native_edge_vertices":[ea.size(),eb.size()],"native_samples":2049,"height_gap_mm_p50_p95_max":[per[1024],per[1946],max_h],"abutting_in_plane_error_mm":max_xy,"actual_one_mm_world_offset_rejected":reject_sum,"passed":passed});a.free();b.free()
	var report={"scope":"Instantiated real native prefabs side-by-side; front edge interpolation, real 1mm out-of-plane rejection. Not GPU/lightmap nor an entire game placement. No map edit.","per_pair":rows,"groups_passing":ok,"failures":failures}
	var f=FileAccess.open("res://actual-native-joins.json",FileAccess.WRITE);f.store_string(JSON.stringify(report,"\t")+"\n");f.close();print("Actual LOD seam cohorts ",ok,"/8 ",failures);quit()

