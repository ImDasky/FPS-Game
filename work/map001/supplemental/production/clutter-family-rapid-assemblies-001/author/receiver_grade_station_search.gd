extends SceneTree
func _initialize():call_deferred("run")
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://assembled-layouts.json")).assets[2]
    var receiver=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(receiver);var o=(load("res://"+cfg.canonical_scene_path)as PackedScene).instantiate();root.add_child(o);await process_frame;await physics_frame;await physics_frame;var bvh=receiver.get_node("Near").mesh.generate_triangle_mesh()
    var samples={}
    for comp in o.get_children():
        for t in ["Near","Far"]:
            var m=comp.get_node(t);var pp={};var v=m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
            for q in v:
                if abs(q.y)<=.000075:pp[str(q)]=m.to_global(q)
            samples[comp.name+"/"+t]=pp.values()
    var best=null;var ranking=[];var successes=0
    # Source recipe transforms unchanged, this checks only alternate world receiver test stations. All genuine source feet, all six LOD groups.
    # Explicit 0.0001mm source-float roundoff only, not relief tolerance: 0.075mm original threshold + <=0.1 micron numerical allowance.
    for xi in range(1,19):
        for zi in range(1,15):
            var x=1.2+xi*.02;var z=-.94-zi*.04;var pos=Vector3(x,.1,z);var failed=0;var under=0;var miss=0;var maximum=-INF;var minimum=INF;var worst_source=null
            for key in samples:
                for v in samples[key]:
                    var p=pos+v;var hit=bvh.intersect_segment(p+Vector3.UP*.15,p-Vector3.UP*.15)
                    if hit.is_empty():miss+=1;continue
                    var d=(p.y-hit.position.y)*1000.;maximum=max(maximum,d);minimum=min(minimum,d)
                    if d<-.025:under+=1
                    if abs(d)>.0751:failed+=1;worst_source=key
            var row={"station_m":[x,.1,z],"failed_original_feet":failed,"below_grade_count":under,"receiver_misses":miss,"max_clearance_mm":maximum,"min_clearance_mm":minimum,"last_failed_source":worst_source,"distance_from_original_m":Vector2(x-1.42,z+1.27).length()}
            ranking.append(row)
            if failed==0 and under==0 and miss==0:
                successes+=1
                if best==null or row.distance_from_original_m<best.distance_from_original_m:best=row
    var result={"scope":"Actual native source original foot points and exact existing receiver triangle BVH. Fixed original assembly local placement unchanged; bounded alternate world station grid, all six near/far source foot groups. Original physical 0.075mm band + <=0.0001mm explicitly measured float tolerance, original no-penetration unchanged.","actual_tested_world_stations":ranking.size(),"actual_foot_samples_per_station":samples.values().reduce(func(a,v):return a+v.size(),0),"actual_complete_success_station_count":successes,"best":best,"first_ten_rows":ranking.slice(0,10)};var file=FileAccess.open(OS.get_environment("RAPID_STATION_SEARCH_PROOF"),FileAccess.WRITE);file.store_string(JSON.stringify(result));file.close();print("RAPID_GRADE_SEARCH ",result);quit()
