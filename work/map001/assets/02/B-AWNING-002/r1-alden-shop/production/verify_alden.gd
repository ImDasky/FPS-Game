extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,y:bool,v:Variant=null)->void:gates.append({"name":n,"pass":y,"observed":v})
func ray(n:Node3D,a:Vector3,b:Vector3,mask:int=1)->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask))
func capsule(n:Node3D,pos:Vector3)->bool:
    var q=PhysicsShapeQueryParameters3D.new()
    var c=CapsuleShape3D.new();c.height=1.72;c.radius=.20
    q.shape=c;q.transform=Transform3D(Basis.IDENTITY,pos);q.collision_mask=1
    return not n.get_world_3d().direct_space_state.intersect_shape(q,8).is_empty()
func _initialize()->void:call_deferred("run")
func run()->void:
    var ps:PackedScene=load("res://Map001/Props/B-AWNING-002/PF_AldenShopFormedCanopy.tscn")
    var rs:PackedScene=load("res://PF_ExactWicklowCollisionReceiver.tscn")
    gate("native original prop scene",ps!=null)
    gate("exact prior native receiver shapes loaded",rs!=null)
    if ps==null or rs==null:quit(1);return
    var prop:Node3D=ps.instantiate();var receiver:StaticBody3D=rs.instantiate();root.add_child(receiver);root.add_child(prop)
    var mount=Vector3(2.,2.90,.25);prop.position=mount
    await process_frame
    await physics_frame
    await physics_frame
    var totals={"Near":0,"Far":0};var bounds=AABB();var started=false
    for tier:String in ["Near","Far"]:
        for role:String in ["paint","under","trim"]:
            var m:MeshInstance3D=prop.get_node(tier+"_"+role);var mat:StandardMaterial3D=m.material_override
            gate(tier+role+" actual mesh source imported",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(tier+role+" actual PBR textures resolved",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(tier+role+" native visibility range",abs(m.visibility_range_begin-(0. if tier=="Near" else 8.))<.0001 and abs(m.visibility_range_end-(8. if tier=="Near" else 65.))<.0001)
            totals[tier]+=m.mesh.get_faces().size()/3
            if tier=="Near":
                if started:bounds=bounds.merge(m.mesh.get_aabb())
                else:bounds=m.mesh.get_aabb();started=true
    gate("actual expected triangles",totals["Near"]==3244 and totals["Far"]==1704,totals)
    gate("Far actual useful lower detail",totals["Far"]<totals["Near"]*.56,totals)
    for role:String in ["paint","under","trim"]:
        var shape:CollisionShape3D=prop.get_node("StaticCollision/Shape_"+role)
        gate(role+" exact exported Far authored static collision",shape.shape is ConcavePolygonShape3D and shape.shape.data.size()>0 and shape.shape.backface_collision)
    gate("actual 2m nominal modular bay width and positive gap",bounds.size.x<1.90 and 2.-bounds.size.x>.10,bounds.size)
    gate("wall-facing rear plane no inward protrusion",bounds.position.z>-.00005 and bounds.position.z<.00005,bounds.position)
    gate("actual canopy under prior 3m wall upper datum",mount.y+bounds.end.y<3.,mount.y+bounds.end.y)
    gate("all canopy structure clears prior registered projecting head course",mount.y+bounds.position.y>2.4495,mount.y+bounds.position.y)
    # Actual existing upper wall backing receiver, source points and native coordinate retained.
    for side:float in [-.73,.73]:
        for dx:float in [-.022,.022]:
            for y:float in [-.31,-.11]:
                var p=mount+Vector3(side+dx,y,0.)
                var wall=ray(receiver,p+Vector3(0,0,.10),p-Vector3(0,0,.08),2)
                var plate=ray(prop,p-Vector3(0,0,.04),p+Vector3(0,0,.04),1)
                var good=not wall.is_empty() and not plate.is_empty()
                var gap:float=abs(wall.position.z-plate.position.z) if good else -1.0
                gate("actual wall receiver front/real mount plate back paired "+str(side)+"/"+str(dx)+"/"+str(y),good and gap<.001,gap)
    # True physically thin contiguous deck and actual slope, sampled away from structural channels.
    for x:float in [-.48,.48]:
        var heights:Array[float]=[]
        for z:float in [.29,.57]:
            var t=ray(prop,mount+Vector3(x,.15,z),mount+Vector3(x,-.25,z))
            var b=ray(prop,mount+Vector3(x,-.25,z),mount+Vector3(x,.15,z))
            var h:float=(t.position.y-b.position.y) if not t.is_empty() and not b.is_empty() else -1.0
            gate("true modeled sheet upper/lower volume "+str(x)+"/"+str(z),h>.0046 and h<.0067,h)
            heights.append(t.position.y if not t.is_empty() else -2.)
        gate("actual physical sloped deck "+str(x),heights[0]-heights[1]>.034,heights)
    for x:float in [-.305,.305]:
        var rib=ray(prop,mount+Vector3(x,.15,.42),mount+Vector3(x,-.15,.42))
        var base=ray(prop,mount+Vector3(x+.045,.15,.42),mount+Vector3(x+.045,-.15,.42))
        var delta:float=(rib.position.y-base.position.y) if not rib.is_empty() and not base.is_empty() else -1.0
        gate("actual geometric raised seam "+str(x),delta>.015 and delta<.026,delta)
    for x:float in [-.3,0.,.3]:
        for z:float in [-.15,.05,.25,.45,.65,.85,1.05]:
            gate("native pedestrian clearance under canopy x/z "+str(x)+"/"+str(z),not capsule(prop,Vector3(2.+x,.86,z)))
    prop.position=mount+Vector3(0,0,.04)
    await physics_frame
    await physics_frame
    for x:float in [-.73,.73]:
        var p=mount+Vector3(x,-.31,0.)
        var wall=ray(receiver,p+Vector3(0,0,.10),p-Vector3(0,0,.08),2)
        var plate=ray(prop,p-Vector3(0,0,.03),p+Vector3(0,0,.095),1)
        var gap:float=abs(wall.position.z-plate.position.z) if not wall.is_empty() and not plate.is_empty() else -1.0
        gate("deliberately displaced 40mm mount control detected "+str(x),abs(gap-.04)<.001,gap)
    prop.position=Vector3(2.,1.64,.25)
    await physics_frame
    await physics_frame
    gate("deliberate too-low instance blocks walking capsule",capsule(prop,Vector3(2.,.86,.60)))
    prop.position=mount
    await physics_frame
    await physics_frame
    gate("original mount restored pedestrian clearance",not capsule(prop,Vector3(2.,.86,.60)))
    var fail=0
    for g in gates:
        if not g.pass: fail+=1;print(g)
    var out={"scope":"Native passive canopy, exact two existing native architectural collision receiver shapes only. No structural safety or engineering, no visual claim of original wall mesh, no gameplay/system changes.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fail,"failed":fail,"actual_bounds":str(bounds),"triangle_counts":totals}
    var f=FileAccess.open("res://alden-validation.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));print("ALDEN_NATIVE ",gates.size()-fail,"/",gates.size());quit(1 if fail else 0)
