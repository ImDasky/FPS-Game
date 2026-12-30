extends SceneTree
var gates:Array[Dictionary]=[]
func gate(name:String,ok:bool,detail:Variant=null)->void:
    gates.append({"name":name,"pass":ok,"observed":detail})
func _initialize()->void:
    call_deferred("run")
func vkey(v:Vector3)->String:
    return "%.7f|%.7f|%.7f"%[v.x,v.y,v.z]
func signed_area2(a:Vector2,b:Vector2,c:Vector2)->float:
    return (b-a).cross(c-a)
func mesh_triangles(m:Mesh)->Dictionary:
    var out:Dictionary={}
    var zeros=0
    var zero_side=0
    var side_count=0
    var count=0
    var vertex_count=0
    var side_bad_tangents=0
    for si in range(m.get_surface_count()):
        var arr=m.surface_get_arrays(si)
        var pos:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
        var normals:PackedVector3Array=arr[Mesh.ARRAY_NORMAL]
        var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV]
        var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
        var tangent:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT]
        vertex_count+=pos.size()
        var face_count=int(idx.size()/3) if idx.size()>0 else int(pos.size()/3)
        assert(normals.size()==pos.size() and uv.size()==pos.size())
        for f in range(face_count):
            var i0=idx[3*f] if idx.size()>0 else 3*f
            var i1=idx[3*f+1] if idx.size()>0 else 3*f+1
            var i2=idx[3*f+2] if idx.size()>0 else 3*f+2
            var ids=[i0,i1,i2]
            var pp=[pos[i0],pos[i1],pos[i2]]
            var face_normal:Vector3=(pp[1]-pp[0]).cross(pp[2]-pp[0])
            assert(face_normal.length()>0.000000001)
            var side=abs(face_normal.normalized().z)<0.000001
            var ar=abs(signed_area2(uv[i0],uv[i1],uv[i2]))
            var deg=ar<0.00000000001
            if deg:zeros+=1
            if side:
                side_count+=1
                if deg:zero_side+=1
                if tangent.size()!=4*pos.size():side_bad_tangents+=1
                else:
                    for i in ids:
                        var tv=Vector3(tangent[4*i],tangent[4*i+1],tangent[4*i+2])
                        if not tv.is_finite() or tv.length()<0.8:side_bad_tangents+=1
            var keys=[vkey(pp[0]),vkey(pp[1]),vkey(pp[2])]
            var best=""
            var shift=0
            for j in range(3):
                var k=keys[j]+";"+keys[(j+1)%3]+";"+keys[(j+2)%3]
                if best=="" or k<best:
                    best=k
                    shift=j
            assert(not out.has(best))
            var us:Array[Vector2]=[]
            var ns:Array[Vector3]=[]
            for j in range(3):
                var i=ids[(j+shift)%3]
                us.append(uv[i])
                ns.append(normals[i])
            out[best]={"side":side,"uvs":us,"normals":ns,"area":ar}
            count+=1
    return {"triangles":out,"triangle_count":count,"vertex_count":vertex_count,"zero_count":zeros,"zero_side_count":zero_side,"side_count":side_count,"side_bad_tangents_corner_count":side_bad_tangents}
func compare_tier(a:MeshInstance3D,b:MeshInstance3D,tier:String,want_side:int,want_tri:int)->void:
    var aa=mesh_triangles(a.mesh)
    var bb=mesh_triangles(b.mesh)
    gate(tier+" actual single surface retained",a.mesh.get_surface_count()==1 and b.mesh.get_surface_count()==1)
    gate(tier+" actual original axial side degenerate witness",aa.side_count==want_side and aa.zero_side_count==want_side and aa.zero_count==want_side,{"side":aa.side_count,"degenerate":aa.zero_count})
    gate(tier+" actual corrected no UV-degenerate face triangles",bb.side_count==want_side and bb.zero_side_count==0 and bb.zero_count==0,{"side":bb.side_count,"degenerate":bb.zero_count,"bad_tangent_corners":bb.side_bad_tangents_corner_count})
    gate(tier+" exact actual triangle counts",aa.triangle_count==want_tri and bb.triangle_count==want_tri,{"original_vertices":aa.vertex_count,"corrected_vertices":bb.vertex_count,"triangles":bb.triangle_count})
    gate(tier+" working corrected native tangent directions",bb.side_bad_tangents_corner_count==0,bb.side_bad_tangents_corner_count)
    var keys=aa.triangles.keys()
    var matched=0
    var max_normal=0.0
    var max_non_side_uv=0.0
    var changed_side=0
    var minr=1.0
    var maxr=0.0
    for key in keys:
        if not bb.triangles.has(key):continue
        matched+=1
        var q=aa.triangles[key]
        var r=bb.triangles[key]
        for k in range(3):
            max_normal=maxf(max_normal,q.normals[k].distance_to(r.normals[k]))
            if q.side:
                if q.uvs[k].distance_to(r.uvs[k])>0.000001:changed_side+=1
                var rr:float=r.uvs[k].distance_to(Vector2(.5,.5))
                minr=minf(minr,rr);maxr=maxf(maxr,rr)
            else:
                max_non_side_uv=maxf(max_non_side_uv,q.uvs[k].distance_to(r.uvs[k]))
    gate(tier+" all actual oriented position triangles retained",matched==want_tri and bb.triangles.size()==want_tri,matched)
    gate(tier+" all actual per-corner normal vectors retained",max_normal<0.000001,max_normal)
    gate(tier+" native front/back/bevel UV loops retained",max_non_side_uv<0.000001,max_non_side_uv)
    gate(tier+" actual side loops changed only into unprinted-margin radii",changed_side==3*want_side and minr>.484 and maxr<.499,{"side_changed":changed_side,"min_vertex_radius":minr,"max_vertex_radius":maxr})
func run()->void:
    var rootpath="res://Map001/Props/B-STREET_SIGN-003/"
    var original=load(rootpath+"PF_MeregateFictionalCivicSeal.tscn").instantiate()
    var corrected=load(rootpath+"revisions/r1_1/PF_MeregateFictionalCivicSeal_R1_1.tscn").instantiate()
    gate("Two exact original and candidate scene instances",original!=null and corrected!=null)
    gate("Both static prop actual child counts unchanged",original.get_child_count()==corrected.get_child_count(),original.get_child_count())
    var expected={"Near":Vector2(0,8),"Far":Vector2(8,70)}
    for t in ["Near","Far"]:
        for role in ["paint","zinc","seal","face","emblem"]:
            var a:MeshInstance3D=original.get_node(t+"_"+role)
            var b:MeshInstance3D=corrected.get_node(t+"_"+role)
            gate(t+"_"+role+" exact transform/AABB/LOD/pivot",a.transform==b.transform and a.custom_aabb==b.custom_aabb and Vector2(b.visibility_range_begin,b.visibility_range_end)==expected[t] and a.visibility_range_begin==b.visibility_range_begin and a.visibility_range_end==b.visibility_range_end)
            gate(t+"_"+role+" unchanged exact material resource assignment",a.material_override==b.material_override)
            if role!="face":
                gate(t+"_"+role+" unchanged original actual mesh resource",a.mesh==b.mesh)
            else:
                gate(t+" changed native mesh resource alone",a.mesh.resource_path.ends_with("SM_Meregate_face_"+t+".obj") and b.mesh.resource_path.ends_with("SM_Meregate_face_"+t+"_R1_1.obj"))
                var mat:StandardMaterial3D=b.material_override
                gate(t+" exact original face artwork and roughness",mat.resource_path.ends_with("MAT_Meregate_face.tres") and mat.albedo_texture.resource_path.ends_with("Meregate_Original_DistrictEmblem_BaseColor.png") and mat.roughness_texture.resource_path.ends_with("Meregate_Original_Print_and_Enamel_Roughness.png") and mat.normal_texture.resource_path.ends_with("Fenwick_ReturnedZinc_NormalGL.png"))
                compare_tier(a,b,t,160 if t=="Near" else 80,640 if t=="Near" else 320)
    var ac:StaticBody3D=original.get_node("StaticCollision")
    var bc:StaticBody3D=corrected.get_node("StaticCollision")
    gate("Native collision root unchanged including layer and mask",ac.get_child_count()==8 and bc.get_child_count()==8 and ac.transform==bc.transform and ac.collision_layer==bc.collision_layer and ac.collision_mask==bc.collision_mask)
    for ashp in ac.get_children():
        var bshp=bc.get_node(str(ashp.name))
        gate("Exact native collision shape "+str(ashp.name),ashp.shape==bshp.shape and ashp.transform==bshp.transform)
    original.free();corrected.free()
    var passed=0
    for q in gates:
        if q["pass"]:passed+=1
        else:print("FAIL ",q)
    var out={"scope":"Actual native original and inherited candidate same-batch geometry, UV, material, LOD and collision body comparison. No image, rendering or art grade.","engine":Engine.get_version_info(),"passed":passed,"total":gates.size(),"gates":gates}
    var f=FileAccess.open("res://meregate-pair-batch.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("MEREGATE_PAIR_BATCH ",passed,"/",gates.size())
    quit(0 if passed==gates.size() else 1)
