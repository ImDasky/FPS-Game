extends SceneTree
var gates:Array[Dictionary]=[]
var results:Dictionary={}
func _initialize()->void:call_deferred("run")
func gate(name:String,ok:bool,detail:Variant=null)->void:gates.append({"name":name,"pass":ok,"observed":detail})
func triangles(m:Mesh)->Array:
    var rows:Array=[]
    for si in range(m.get_surface_count()):
        var a=m.surface_get_arrays(si)
        var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
        var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
        var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
        var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
        var t:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
        var count=int(ix.size()/3) if not ix.is_empty() else int(v.size()/3)
        for i in range(count):
            var ids:Array=[ix[3*i],ix[3*i+1],ix[3*i+2]] if not ix.is_empty() else [3*i,3*i+1,3*i+2]
            var p:Array=[v[ids[0]],v[ids[1]],v[ids[2]]]
            var norms:Array=[n[ids[0]],n[ids[1]],n[ids[2]]]
            var tex:Array=[uv[ids[0]],uv[ids[1]],uv[ids[2]]]
            var area:float=abs((tex[1]-tex[0]).cross(tex[2]-tex[0]))
            var normal:Vector3=(p[1]-p[0]).cross(p[2]-p[0]).normalized()
            var centroid:Vector3=(p[0]+p[1]+p[2])/3.
            var tangent_bad=0
            if t.size()!=4*v.size():tangent_bad=3
            else:
                for j in ids:
                    var q=Vector3(t[4*j],t[4*j+1],t[4*j+2])
                    if not q.is_finite() or q.length()<.8:tangent_bad+=1
            rows.append({"p":p,"n":norms,"uv":tex,"centroid":centroid,"geometric_normal":normal,"side":abs(normal.z)<.000001,"zero":area<.00000000001,"invalid_tangent_count":tangent_bad})
    return rows
func vec3list(v:Vector3)->Array:return [v.x,v.y,v.z]
func compare(a:Mesh,b:Mesh,tier:String)->void:
    var orig=triangles(a)
    var rev=triangles(b)
    var target=160 if tier=="Near" else 80
    var expected=640 if tier=="Near" else 320
    var used:Dictionary={}
    var orig_zero=0
    var rev_zero=0
    var orig_sides=0
    var rev_sides=0
    var max_pos=0.
    var max_centroid=0.
    var max_non_side_uv=0.
    var max_norm=0.
    var max_winding=0.
    var min_delta=Vector3(INF,INF,INF)
    var max_delta=Vector3(-INF,-INF,-INF)
    var sum_delta=Vector3.ZERO
    var side_loop_change=0
    var min_r=1.
    var max_r=0.
    var bad_tangents=0
    var distances:Array=[]
    var strict_equal_triangles=0
    var zero_in_unmatched=0
    var side_classification_matches=0
    for oa in orig:
        orig_zero+=1 if oa.zero else 0
        orig_sides+=1 if oa.side else 0
        var best=-1
        var best_dist=INF
        for j in range(rev.size()):
            var d:float=oa.centroid.distance_squared_to(rev[j].centroid)
            if d<best_dist:
                best=j
                best_dist=d
        if best<0 or used.has(best):
            zero_in_unmatched+=1
            continue
        used[best]=true
        var cb=rev[best]
        rev_zero+=1 if cb.zero else 0
        rev_sides+=1 if cb.side else 0
        side_classification_matches+=1 if oa.side==cb.side else 0
        max_centroid=maxf(max_centroid,sqrt(best_dist))
        max_winding=maxf(max_winding,oa.geometric_normal.distance_to(cb.geometric_normal))
        var rotation=0
        var minscore=INF
        for s in range(3):
            var cost=0.
            for i in range(3):cost+=oa.p[i].distance_squared_to(cb.p[(i+s)%3])
            if cost<minscore:
                minscore=cost
                rotation=s
        var same=true
        for i in range(3):
            var j=(i+rotation)%3
            var delta:Vector3=cb.p[j]-oa.p[i]
            var dis:float=delta.length()
            distances.append(dis)
            same=same and dis==0.
            max_pos=maxf(max_pos,dis)
            min_delta=min_delta.min(delta)
            max_delta=max_delta.max(delta)
            sum_delta+=delta
            max_norm=maxf(max_norm,oa.n[i].distance_to(cb.n[j]))
            if oa.side:
                if oa.uv[i].distance_to(cb.uv[j])>.000001:side_loop_change+=1
                var r:float=cb.uv[j].distance_to(Vector2(.5,.5))
                min_r=minf(min_r,r);max_r=maxf(max_r,r)
            else:max_non_side_uv=maxf(max_non_side_uv,oa.uv[i].distance_to(cb.uv[j]))
        if same:strict_equal_triangles+=1
        if cb.side:bad_tangents+=cb.invalid_tangent_count
    distances.sort()
    var mean=sum_delta/float(maxi(1,distances.size()))
    var qa={"original_triangles":orig.size(),"candidate_triangles":rev.size(),"one_to_one_centroid_matches":used.size(),"unmatched_or_collision":zero_in_unmatched,"strict_native_exact_position_triangles":strict_equal_triangles,"original_zero_uv":orig_zero,"candidate_zero_uv":rev_zero,"original_barrel_side_count":orig_sides,"candidate_barrel_side_count":rev_sides,"side_classification_matches":side_classification_matches,"max_correspondence_vertex_displacement_m":max_pos,"p95_vertex_displacement_m":distances[mini(distances.size()-1,int(distances.size()*.95))],"max_centroid_displacement_m":max_centroid,"min_delta_xyz_m":vec3list(min_delta),"max_delta_xyz_m":vec3list(max_delta),"mean_delta_xyz_m":vec3list(mean),"max_actual_geom_normal_distance":max_winding,"max_actual_vertex_normal_distance":max_norm,"max_actual_non_side_uv_delta":max_non_side_uv,"side_changed_loops":side_loop_change,"candidate_side_uv_vertex_r_bounds":[min_r,max_r],"candidate_bad_side_tangent_corners":bad_tangents,"original_mesh_aabb":str(a.get_aabb()),"candidate_mesh_aabb":str(b.get_aabb())}
    results[tier]=qa
    gate(tier+" actual native unique one-to-one centroid correspondence diagnostic",orig.size()==expected and rev.size()==expected and used.size()==expected and zero_in_unmatched==0 and side_classification_matches==expected,used.size())
    gate(tier+" strict actual native positions unchanged (never waive)",strict_equal_triangles==expected,qa)
    gate(tier+" actual UV degeneracy removed on corresponding original barrel",orig_zero==target and rev_zero==0 and orig_sides==target and rev_sides==target,{"original":orig_zero,"corrected":rev_zero})
    gate(tier+" native side loop guard and finite tangent direction",side_loop_change==target*3 and min_r>.484 and max_r<.499 and bad_tangents==0,{"changed":side_loop_change,"r":[min_r,max_r],"bad_tangents":bad_tangents})
    gate(tier+" actual non-side UV loops preserved",max_non_side_uv<.000001,max_non_side_uv)
    gate(tier+" actual native normals retained",max_norm<.000001,max_norm)
func run()->void:
    var p="res://Map001/Props/B-STREET_SIGN-003/"
    var a=load(p+"PF_MeregateFictionalCivicSeal.tscn").instantiate()
    var b=load(p+"revisions/r1_1/PF_MeregateFictionalCivicSeal_R1_1.tscn").instantiate()
    for tier in ["Near","Far"]:
        var x:MeshInstance3D=a.get_node(tier+"_face")
        var y:MeshInstance3D=b.get_node(tier+"_face")
        gate(tier+" exact inherited actual face material, transform and explicit LOD",x.material_override==y.material_override and x.transform==y.transform and x.custom_aabb==y.custom_aabb and x.visibility_range_begin==y.visibility_range_begin and x.visibility_range_end==y.visibility_range_end)
        compare(x.mesh,y.mesh,tier)
    a.free();b.free()
    var passed=0
    for q in gates:
        if q["pass"]:passed+=1
        else:print("FAIL ",q["name"]," ",q["observed"])
    var file=FileAccess.open("res://meregate-pair-correspondence.json",FileAccess.WRITE)
    file.store_string(JSON.stringify({"scope":"Actual matched native triangle centroid correspondence diagnostic. Strict native equality separately gated and genuine failures preserved, no visual, physics change or art approval.","engine":Engine.get_version_info(),"gates":gates,"observations":results,"passed":passed,"total":gates.size()}, "  "))
    print("MEREGATE_CORRESPONDENCE ",passed,"/",gates.size())
    quit(0 if passed==gates.size() else 1)
