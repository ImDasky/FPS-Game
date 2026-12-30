extends SceneTree
func a3(v:Vector3):return [v.x,v.y,v.z]
func v3(q):return Vector3(q[0],q[1],q[2])
func _initialize():call_deferred("run")
const CELL:float=.025
func add_tri(grid:Dictionary,p:Vector3,q:Vector3,r:Vector3):
    var lox=min(p.x,min(q.x,r.x));var hix=max(p.x,max(q.x,r.x));var loz=min(p.z,min(q.z,r.z));var hiz=max(p.z,max(q.z,r.z))
    if hix<.70 or lox>1.30 or hiz<.78 or loz>1.22:return
    var a={"p":p,"q":q,"r":r,"lx":lox,"hx":hix,"lz":loz,"hz":hiz}
    for i in range(floori(lox/CELL),floori(hix/CELL)+1):
        for j in range(floori(loz/CELL),floori(hiz/CELL)+1):
            var k=Vector2i(i,j);if not grid.has(k):grid[k]=[]
            grid[k].append(a)
func direct_floor(grid:Dictionary,x:float,z:float)->Dictionary:
    var id=Vector2i(floori(x/CELL),floori(z/CELL));var best=-INF;var hits=0
    for t in grid.get(id,[]):
        if x<t.lx-.00000001 or x>t.hx+.00000001 or z<t.lz-.00000001 or z>t.hz+.00000001:continue
        var p=t.p as Vector3;var q=t.q as Vector3;var r=t.r as Vector3;var ux=q.x-p.x;var uz=q.z-p.z;var vx=r.x-p.x;var vz=r.z-p.z;var det=ux*vz-vx*uz
        if abs(det)<1e-14:continue
        var u=((x-p.x)*vz-vx*(z-p.z))/det;var v=(ux*(z-p.z)-(x-p.x)*uz)/det
        if u>=-.0000001 and v>=-.0000001 and u+v<=1.0000001:best=max(best,p.y+(q.y-p.y)*u+(r.y-p.y)*v);hits+=1
    return {"y":best,"actual_triangle_hits":hits}
func direct_source_bottom(faces:PackedVector3Array,x:float,z:float)->Dictionary:
    var lo=INF;var hits=0
    for i in range(0,faces.size(),3):
        var p=faces[i];var q=faces[i+1];var r=faces[i+2]
        if x<min(p.x,min(q.x,r.x))-.00000001 or x>max(p.x,max(q.x,r.x))+.00000001 or z<min(p.z,min(q.z,r.z))-.00000001 or z>max(p.z,max(q.z,r.z))+.00000001:continue
        var ux=q.x-p.x;var uz=q.z-p.z;var vx=r.x-p.x;var vz=r.z-p.z;var det=ux*vz-vx*uz
        if abs(det)<1e-14:continue
        var u=((x-p.x)*vz-vx*(z-p.z))/det;var v=(ux*(z-p.z)-(x-p.x)*uz)/det
        if u>=-.0000001 and v>=-.0000001 and u+v<=1.0000001:lo=min(lo,p.y+(q.y-p.y)*u+(r.y-p.y)*v);hits+=1
    return {"y":lo,"actual_triangle_hits":hits}
func evaluate(pos:Vector3,grid:Dictionary,points:Dictionary,space,bvh,full:bool)->Dictionary:
    var result={};var bad=0;var actual_support=0;var total_miss=0;var actual_under=0;var proxyfail=0
    for key in points:
        var support=0;var miss=0;var under=0;var proxy=0;var min_y=INF;var max_y=-INF;var first=0;var last=0;var mismatches=[];var bh_miss=0;var bh_under=0
        for l in points[key]:
            var q=pos+v3(l);var h=direct_floor(grid,q.x,q.z)
            if h.actual_triangle_hits==0:miss+=1
            else:
                min_y=min(min_y,h.y);max_y=max(max_y,h.y)
                if h.y>.00025:under+=1
                if abs(h.y)<=.002:
                    support+=1;if l[2]<0:first+=1
                    if l[2]>0:last+=1
            if full:
                var bh=bvh.intersect_segment(q+Vector3.UP*.05,q-Vector3.UP*.03);var pr=space.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3.UP*.05,q-Vector3.UP*.03,2));if pr.is_empty()or abs(pr.position.y)>.00005:proxy+=1
                if bh.is_empty():bh_miss+=1
                elif bh.position.y>.00025:bh_under+=1
                if bh.is_empty()or h.actual_triangle_hits==0 or (not bh.is_empty()and abs(bh.position.y-h.y)>.0000001):
                    mismatches.append({"world_probe_m":a3(q),"actual_native_indexed_receiver_y_m":h.y if h.actual_triangle_hits>0 else null,"actual_BVH_receiver_y_m":null if bh.is_empty()else bh.position.y,"actual_native_triangle_hits":h.actual_triangle_hits})
        var ok=miss==0 and under==0 and proxy==0 and support>=51 and first>0 and last>0
        if not ok:bad+=1
        result[key]={"actual_static_proxy_failure":proxy,"actual_direct_indexed_visual_receiver_missing":miss,"actual_indexed_visual_receiver_positive_over_0p25mm":under,"actual_true_native_indexed_supported_samples":support,"actual_samples":points[key].size(),"actual_indexed_min_max_m":[min_y,max_y],"actual_front_and_back_support":[first,last],"actual_BVH_ray_misses_if_measured":bh_miss,"actual_BVH_above_0p25mm_if_measured":bh_under,"actual_native_indexed_vs_BVH_differences_if_measured":mismatches}
        actual_support+=support;total_miss+=miss;actual_under+=under;proxyfail+=proxy
    return {"valid":bad==0,"strict_failed_footprints":bad,"actual_support":actual_support,"actual_direct_misses":total_miss,"actual_under_at_same_limit":actual_under,"actual_proxy_failures":proxyfail,"runners":result}
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://crate-native-cfg.json"));var floor=(load("res://PF_ExactRowanReceiver.tscn")as PackedScene).instantiate();root.add_child(floor);var crate=(load("res://"+cfg.runtime_scene_path)as PackedScene).instantiate();root.add_child(crate);crate.position=v3(cfg.get("initial_native_reference_receiver_center_m",cfg.native_reference_receiver_center_m));await process_frame;await physics_frame;await physics_frame
    var recv=floor.get_node("ActualNearFloorVisual").mesh as ArrayMesh;var faces=recv.get_faces();var grid={}
    for i in range(0,faces.size(),3):add_tri(grid,faces[i],faces[i+1],faces[i+2])
    var points={};for x in [-.19,.19]:
        var a=[];for j in range(-3,4):
            for k in range(-4,5):a.append([x+j*.004+.00037,0.,k*.027-.00029])
        points[str(x)]=a
    var source={};for tier in ["Near","Far"]:
        var mesh=crate.get_node(tier+"_wood").mesh as ArrayMesh;var fs=mesh.get_faces();var bvh=mesh.generate_triangle_mesh();var result={}
        for key in points:
            var correct=0;var missed=0;var bvhbad=0;var maxerr=0.;var mismatches=[]
            for q in points[key]:
                var h=direct_source_bottom(fs,q[0],q[2]);var b=bvh.intersect_segment(Vector3(q[0],-.025,q[2]),Vector3(q[0],.034,q[2]))
                if h.actual_triangle_hits==0:missed+=1;continue
                maxerr=max(maxerr,abs(h.y)*1000.);if abs(h.y)<=.00005:correct+=1
                if b.is_empty()or abs(b.position.y)>.00005:
                    bvhbad+=1;mismatches.append({"local_probe_xz_m":[q[0],q[2]],"actual_native_indexed_source_bottom_m":h.y,"actual_BVH_source_bottom_m":null if b.is_empty()else b.position.y,"actual_indexed_triangle_hits":h.actual_triangle_hits})
            result[key]={"actual_source_samples":points[key].size(),"actual_indexed_source_grade_good":correct,"actual_indexed_miss":missed,"actual_BVH_source_wrong_or_missing":bvhbad,"max_actual_source_bottom_grade_error_mm":maxerr,"actual_BVH_vs_indexed_source_differences":mismatches}
        source[tier]=result
    var space=floor.get_world_3d().direct_space_state;var bvh=recv.generate_triangle_mesh();var original=evaluate(crate.position,grid,points,space,bvh,true);var opts=[]
    for i in range(-12,13):
        for j in range(-12,13):
            if i*i+j*j<=144 and not(i==0 and j==0):opts.append(Vector2i(i,j))
    opts.sort_custom(func(a,b):var da=a.length_squared();var db=b.length_squared();return a.x<b.x if da==db and a.y==b.y else (a.y<b.y if da==db else da<db))
    var chosen=null;var tried=0;var first_rows=[];var fail_miss=0;var fail_high=0;var fail_other=0
    for opt in opts:
        var d=opt*.005;var pos=crate.position+Vector3(d.x,0.,d.y);var q=evaluate(pos,grid,points,space,bvh,false);tried+=1
        if first_rows.size()<12:first_rows.append({"delta_xz_mm":[d.x*1000.,d.y*1000.],"actual_indexed_support":q.actual_support,"actual_misses":q.actual_direct_misses,"actual_over_original_positive_limit":q.actual_under_at_same_limit})
        if q.actual_direct_misses>0:fail_miss+=1
        if q.actual_under_at_same_limit>0:fail_high+=1
        if not q.valid:continue
        var full=evaluate(pos,grid,points,space,bvh,true);if not full.valid:fail_other+=1;continue
        chosen={"actual_fixture_world_position_m":a3(pos),"original_fixed_grade_y":pos.y,"delta_xz_m":[d.x,d.y],"actual_strict_native_indexed_receiver_checks":full};break
    var result={"scope":"Exact unchanged original candidate source and actual Rowan receiver native indexed surface diagnosis. Original fixture grade unchanged. Bounded alternative test-only receiver XZ station search, same original strict physical 0.25mm raised visual limit, zero direct indexed missing, >=51/63 support and positive/negative z support, actual nominal proxy contact. No source placement mutation. Original raw native BVH failures retained.","original_fixture_m":a3(crate.position),"actual_source_indexed_vs_BVH_runner_seats":source,"actual_receiver_native_triangles":faces.size()/3,"actual_source_original_receiver_indexed_grid_cells":grid.size(),"original_actual_strict_indexed_receiver":original,"bounded_radius_mm":60,"grid_step_mm":5,"candidate_possible":opts.size(),"actual_tested":tried,"actual_candidate_miss_count":fail_miss,"actual_candidate_over_positive_limit_count":fail_high,"actual_candidate_other_failure_count":fail_other,"first_twelve_actual_rows":first_rows,"chosen":chosen}
    var out=FileAccess.open(OS.get_environment("LYNDMERE_INDEXED_SEAT_OUT"),FileAccess.WRITE);out.store_string(JSON.stringify(result));out.close();print("LYNDMERE_INDEXED_SOURCE ",source," original indexed ",original.valid," tried ",tried," chosen ",chosen);quit()
