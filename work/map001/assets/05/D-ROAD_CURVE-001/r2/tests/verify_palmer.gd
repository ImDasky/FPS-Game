extends SceneTree
const TH:float=2.*atan(.5/4.)
const R:float=16.25
var good:Array=[];var bad:Array=[];var raw={"mesh":{}}
func _initialize():call_deferred("run")
func check(x:bool,s:String)->void:
    if x:good.append(s)
    else:bad.append(s);push_error(s)
func refpt(x:float, t:float)->Vector3:
    if t<0.:return Vector3(x,0.,-t)
    if t>4.:return Vector3(4.5,0.,-4.)+Basis(Vector3.UP,-TH)*Vector3(x-4.,0.,-(t-4.))
    var a=TH*t/4.;var uu=x-4.;return Vector3(4.+R*(1.-cos(a))+uu*cos(a),0.,-(R-uu)*sin(a))
func yy(s:PhysicsDirectSpaceState3D,p:Vector3)->float:
    var h=s.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.48,p+Vector3.DOWN*.27,1))
    return -9. if h.is_empty()else float(h.position.y)
func walk(h:Node3D,x:float,t0:float,t1:float,n:int)->Dictionary:
    var b=CharacterBody3D.new();b.floor_snap_length=.065;b.collision_layer=0;b.collision_mask=1
    var cs=CollisionShape3D.new();var ss=CapsuleShape3D.new();ss.radius=.22;ss.height=1.62;cs.shape=ss;cs.position.y=.81;b.add_child(cs);h.add_child(b)
    var grade=.1 if x<0. or x>8. else 0.;b.position=refpt(x,t0)+Vector3.UP*(grade+.0011)
    for i in range(5):
        await physics_frame;b.velocity=Vector3.DOWN*.75;b.move_and_slide()
    var floor_n=0;var wall_n=0;var xerr=0.;var yerr=0.
    for i in n:
        await physics_frame
        var at=refpt(x,lerpf(t0,t1,float(i)/n));var next=refpt(x,lerpf(t0,t1,float(i+1)/n));b.velocity=(next-at)*60.+Vector3.DOWN*.42;b.move_and_slide()
        floor_n+=int(b.is_on_floor());wall_n+=int(b.is_on_wall());xerr=maxf(xerr,Vector2(b.position.x-next.x,b.position.z-next.z).length());yerr=maxf(yerr,absf(b.position.y-grade))
    var row={"lateral_entry_x":x,"requested_station":[t0,t1],"floor":floor_n,"wall":wall_n,"ticks":n,"max_horizontal_follow_error_m":xerr,"max_physical_grade_error_m":yerr,"final_position":b.position};b.free();return row
func run()->void:
    var pkg=load("res://palmer/PF_Map001_Palmer_Matched_Terminals.tscn");check(pkg is PackedScene,"Actual two-straight/one-turn Godot receiving scene loaded");if not pkg:quit(1);return
    var root3=pkg.instantiate();root.add_child(root3)
    for j in 6:await physics_frame
    var bend=root3.get_node("Bend");var seg=root3.get_node("ExitNeighbor");var marker=bend.get_node("ExitSnap");check(marker.global_position.distance_to(Vector3(4.5,0,-4))<.000001 and marker.global_position.distance_to(seg.global_position)<.000001 and (-marker.global_basis.z).dot(-seg.global_basis.z)>.999999,"Exit (+0.5m,−4m) and 14.25° heading mate to actual original straight receiving frame");check(bend.get_node("EntrySnap").global_position.distance_to(Vector3(4,0,0))<.000001,"Entry terminal retains original 8m street center")
    var rep=JSON.parse_string(FileAccess.get_file_as_string("res://palmer/geometry-register.json"))
    var noms=["Road","InnerCurb","InnerWalk","OuterCurb","OuterWalk"]
    for layer in ["Near","Far"]:
        var box=bend.get_node(layer);var rows={}
        for role in noms:
            var m=box.find_child(role,true,false);var orig=rep.tiers[layer][role];var expect_count=0
            for s in orig.surfaces:expect_count+=int(s.triangles)
            if not m is MeshInstance3D:check(false,"Missing native mesh "+layer+role);continue
            var count=0;var all_t=true;var uv=true;var min_uv=5.;var min_length=2.
            for j in range(m.mesh.get_surface_count()):
                var ar=m.mesh.surface_get_arrays(j);var v=ar[Mesh.ARRAY_VERTEX];var uv2=ar[Mesh.ARRAY_TEX_UV2];var ix=ar[Mesh.ARRAY_INDEX];var mu=m.get_active_material(j);var tg=ar[Mesh.ARRAY_TANGENT]
                all_t=all_t and mu!=null and mu.resource_path.begins_with("res://MAT_URB_") and mu.roughness_texture!=null and mu.normal_texture!=null and tg!=null and tg.size()==v.size()*4
                uv=uv and uv2!=null and uv2.size()==v.size()
                count+=int(ix.size()/3)
                if uv:
                    for k in range(0,ix.size(),3):
                        var a:Vector2=uv2[ix[k]];var q:Vector2=uv2[ix[k+1]]-a;var w:Vector2=uv2[ix[k+2]]-a;min_uv=minf(min_uv,absf(q.cross(w)))
            check(m.gi_mode==GeometryInstance3D.GI_MODE_STATIC,layer+"/"+role+" is a GI-capable static receiver like the original street (not proof of a rendered bounce)")
            check(count==expect_count,layer+"/"+role+" preserves every actual source triangle through cold native import")
            check(all_t and uv and min_uv>0.,layer+"/"+role+" true scanned donor materials and nonzero, complete light-map UV2/tangent surfaces")
            check((m.visibility_range_end==20 and layer=="Near")or(m.visibility_range_begin==20 and layer=="Far"),layer+"/"+role+" explicitly supplied distance range, no generated decimation")
            rows[role]={"native_triangles":count,"expected":expect_count,"min_doubled_uv2_area":min_uv,"source_charts":orig.uv2.axis_connected_metric_charts}
        raw.mesh[layer]=rows
    var body=bend.get_node("StreetShell");check(body.get_child_count()==5,"Native static shell has only five shapes, one per actual curved role")
    var ncol=0
    for g in body.get_children():
        if g is CollisionShape3D and g.shape is ConcavePolygonShape3D and not g.shape.backface_collision:ncol+=1
    check(ncol==5,"Five single-sided, physical non-box collision sweeps")
    var state=root3.get_world_3d().direct_space_state;var hits=0;var grade_err=0.;var width_error=0.;var comp=0;var outside=0;var wrong_inner=0;var wrong_outer=0
    for k in range(32):
        var t=(float(k)+.5)*4./32.
        width_error=maxf(width_error,maxf(absf(refpt(8,t).distance_to(refpt(0,t))-8.),absf(refpt(10,t).distance_to(refpt(-2,t))-12.)))
        for x in [-1.993,-1.6,-.205,-.195,-.04,.012,.28,2.6,5.6,7.985,8.04,8.195,8.205,9.4,9.993]:
            var target=.1 if x<0. or x>8. else 0.;var err=absf(yy(state,refpt(x,t))-target);if err<.0005:hits+=1
            grade_err=maxf(grade_err,err)
        for x in [-2.005,10.005]:
            if yy(state,refpt(x,t))< -1.:outside+=1
    for k in range(13):
        var z=-(1.2+float(k)*.14)
        if yy(state,Vector3(-1.995,0,z)) < -1.:wrong_outer+=1
        if absf(yy(state,Vector3(10.018,0,z))-.1)<.001:wrong_inner+=1
    for t in [-.004,.004,3.996,4.004]:
        for x in [-1.95,-.45,-.19,-.06,.03,1.7,4.,7.96,8.06,8.19,8.21,9.97]:
            var g=.1 if x<0 or x>8 else 0.
            if absf(yy(state,refpt(x,t))-g)<.0005:comp+=1
    raw.geometry={"cross_section_samples":hits,"max_grade_error_m":grade_err,"terminal_samples":comp,"outside_actual_sweep_misses":outside,"straight_path_false_positive_rejections":wrong_outer,"straight_bounds_false_negative_rejections":wrong_inner,"max_analytical_street_width_error_m":width_error}
    check(hits==480 and grade_err<.0005 and width_error<.00001,"480 real-point samples across the turn preserve carriageway/curb/sidewalk grades and 8m/12m design widths")
    check(comp==48,"48 actual matched grades at both original adjoining modules, in both directions")
    check(outside==64,"64 samples just past both actual curved colliders fall clear")
    check(wrong_inner==13 and wrong_outer==13,"26 opposite-sign straight-box/chord errors rejected by actual curved physics")
    var paths=[]
    for x in [-1.08,4.,9.08]:
        for dir in [1,-1]:
            var w=await walk(root3,x,-.45 if dir==1 else 4.45,4.45 if dir==1 else -.45,202);paths.append(w)
            check(w.floor==w.ticks and w.wall==0 and w.max_horizontal_follow_error_m<.02,"Actual capsule crosses both terminals along lane "+str(x)+" direction "+str(dir))
    var three=load("res://palmer/PF_Map001_Palmer_Three_Turns.tscn").instantiate();three.position.x=40.;root3.add_child(three)
    for i in range(5):await physics_frame
    var term=0;var em=0.;var heading=1.
    for i in range(2):
        var aa=three.get_node("Turn"+str(i));var bb=three.get_node("Turn"+str(i+1));var ex=aa.get_node("ExitSnap");var en=bb.get_node("EntrySnap");em=maxf(em,ex.global_position.distance_to(en.global_position));heading=minf(heading,(-ex.global_basis.z).dot(-en.global_basis.z))
        for xx in [-1.98,-1.04,-.196,-.07,.045,1.29,3.91,7.95,8.07,8.196,8.51,9.98]:
            var gr=.1 if xx<0. or xx>8. else 0.
            for w in [[aa,3.997],[bb,.003]]:
                var point=w[0].to_global(refpt(xx,w[1]));if absf(yy(state,point)-gr)<.0005:term+=1
    var last=three.get_node("Turn2/ExitSnap");var target3=three.get_node("ExitOriginal");em=maxf(em,last.global_position.distance_to(target3.global_position));heading=minf(heading,(-last.global_basis.z).dot(-target3.global_basis.z));var sum_ang=rad_to_deg(Vector3.FORWARD.angle_to(-last.global_basis.z))
    check(em<.00001 and heading>.999999 and absf(sum_ang-rad_to_deg(3.*TH))<.001,"Three genuine turn instances and both original endpoints mate to 42.75° composed heading")
    check(term==48,"48 physical grade samples across both curve-to-curve joins (not just straight receiving tests)")
    raw.three_turn={"composed_heading_degrees":sum_ang,"max_marker_mismatch_m":em,"minimum_heading_dot":heading,"physical_heights_tested":term}
    raw.capsule_paths=paths;raw.success=good;raw.failures=bad;raw.engine=Engine.get_version_info().string;raw.scope="Isolated actual native import, static collision and visibility configuration in two real straight receivers. Not a target-GPU frame, human match, network or navigation result."
    var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(raw));f.close();print("PALMER_NATIVE ",good.size()," failing ",bad.size());root3.free();quit(int(not bad.is_empty()))
