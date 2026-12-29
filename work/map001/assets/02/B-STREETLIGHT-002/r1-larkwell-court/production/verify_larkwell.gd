extends SceneTree
var gates:Array[Dictionary] = []
func gate(n:String,y:bool,v:Variant=null)->void:gates.append({"name":n,"pass":y,"observed":v})
func ray(n:Node3D,a:Vector3,b:Vector3)->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func point(angle:float,r:float,h:float)->Vector3:
    return Vector3(cos(angle)*r,h,sin(angle)*r)
func _initialize()->void:call_deferred("run")
func run()->void:
    var base="res://Map001/Props/B-STREETLIGHT-002/"
    for state:String in ["Unlit","WarmAppearance"]:
        var sc:PackedScene=load(base+"PF_LarkwellCourt_"+state+".tscn")
        gate(state+" actual native prefab loaded",sc!=null)
        if sc==null:continue
        var n:Node3D=sc.instantiate();root.add_child(n)
        await process_frame
        await physics_frame
        await physics_frame
        var tri={"Near":0,"Far":0}
        for tier:String in ["Near","Far"]:
            for role:String in ["cast","zinc","seal","opal"]:
                var m:MeshInstance3D=n.get_node(tier+"_"+role);var mat:StandardMaterial3D=m.material_override
                gate(state+tier+role+" imported real mesh",m.mesh!=null and m.mesh.get_faces().size()>0)
                gate(state+tier+role+" PBR source references",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
                gate(state+tier+role+" visibility transition",abs(m.visibility_range_begin-(0. if tier=="Near" else 7.))<.0001 and abs(m.visibility_range_end-(7. if tier=="Near" else 55.))<.0001)
                if role=="opal":
                    gate(state+tier+" actual intended visual emission only",mat.emission_enabled==(state=="WarmAppearance"))
                tri[tier]+=m.mesh.get_faces().size()/3
        gate(state+" actual matching triangle totals",tri["Near"]==14472 and tri["Far"]==5232,tri)
        gate(state+" Far reduction over half",tri["Far"]*2<tri["Near"])
        for role:String in ["cast","zinc","seal","opal"]:
            var c:CollisionShape3D=n.get_node("StaticCollision/Collide_"+role)
            if role=="opal":
                gate(state+" solid optic uses exact source-vertex convex body",c.shape is ConvexPolygonShape3D and c.shape.points.size()>0)
            else:
                gate(state+role+" matched concave source collision",c.shape is ConcavePolygonShape3D and c.shape.data.size()>0 and c.shape.backface_collision)
        gate(state+" passive node hierarchy contains no actual Light3D",n.find_children("*","Light3D",true,false).is_empty())
        # Actual physics of grade and post.
        for a:float in [0.,PI/2.,PI,3.*PI/2.]:
            var grade=ray(n,point(a,.07,-.03),point(a,.07,.008))
            var h:float=grade.position.y if not grade.is_empty() else -1.
            gate(state+" real grade flange "+str(a),abs(h)<.0001,h)
            var side=ray(n,point(a,.18,.41),point(a,0.,.41))
            gate(state+" real shaft diameter "+str(a),not side.is_empty() and abs(Vector2(side.position.x,side.position.z).length()-.057)<.005,side.get("position"))
            var neg=ray(n,point(a,.15,-.03),point(a,.15,.01))
            gate(state+" outside flange empty "+str(a),neg.is_empty())
        # Air gaps and three real canopy struts; cast limbs only at the actual authored azimuths.
        for h:float in [.782,.811,.842]:
            for k:int in range(3):
                var a:float=k*TAU/3.
                var hit=ray(n,point(a,.15,h),point(a,.070,h))
                gate(state+" physical cast strut "+str(k)+" height "+str(h),not hit.is_empty(),hit.get("position"))
                var mid=a+PI/3.
                var air=ray(n,point(mid,.15,h),point(mid,.070,h))
                gate(state+" actual open sector "+str(k)+" height "+str(h),air.is_empty())
                var optic=ray(n,point(mid,.070,h),point(mid,0.,h))
                gate(state+" recessed opaque optic volume "+str(k)+" height "+str(h),not optic.is_empty() and Vector2(optic.position.x,optic.position.z).length()<.066,optic.get("position"))
        # Dense 72 rays directly test the former optic triangle seam from every 15deg azimuth.
        for h:float in [.772,.806,.842]:
            for i:int in range(24):
                var a:float=i*TAU/24.
                var optic=ray(n,point(a,.070,h),point(a,0.,h))
                gate(state+" solid optic dense "+str(i)+"/"+str(h),not optic.is_empty() and Vector2(optic.position.x,optic.position.z).length()<.066,optic.get("position"))
        # Deliberately wrong solid closed collision control, isolated and immediately removed.
        var wrong:=StaticBody3D.new();wrong.collision_layer=1
        var s:=CollisionShape3D.new();var cyl:=CylinderShape3D.new();cyl.height=.09;cyl.radius=.10
        s.shape=cyl;wrong.add_child(s);n.add_child(wrong);wrong.position=Vector3(0,.811,0)
        await physics_frame
        await physics_frame
        var bad=ray(n,point(PI/3.,.15,.811),point(PI/3.,.070,.811))
        gate(state+" deliberately closed collision negative detected",not bad.is_empty())
        n.remove_child(wrong);wrong.free()
        await physics_frame
        await physics_frame
        gate(state+" identical real gap clear after control removed",ray(n,point(PI/3.,.15,.811),point(PI/3.,.070,.811)).is_empty())
        root.remove_child(n);n.free()
        await process_frame
        await physics_frame
    var fail=0
    for g in gates:
        if not g["pass"]:fail+=1;print(g)
    var out={"scope":"Native static visual-only courtyard asset; two static appearance configurations, actual physical open sectors; no real electrical or actual gameplay lighting validation.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fail,"failed":fail}
    var f=FileAccess.open("res://larkwell-validation.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));print("LARKWELL_NATIVE ",gates.size()-fail,"/",gates.size());quit(1 if fail else 0)
