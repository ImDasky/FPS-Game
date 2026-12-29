extends SceneTree
var gates:Array[Dictionary] = []
func gate(n:String,yes:bool,value:Variant=null) -> void:
    gates.append({"name":n,"pass":yes,"observed":value})
func ray(stage:Node3D,a:Vector3,b:Vector3) -> Dictionary:
    return stage.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func _initialize() -> void:
    call_deferred("run")
func run() -> void:
    var path:String = "res://Map001/Props/B-TRASH_CAN_DUMPSTER-004/PF_WexfordHallSortingStation.tscn"
    var scene:PackedScene = load(path)
    gate("native prefab loaded",scene != null)
    if scene == null:
        quit(1)
        return
    var n:Node3D = scene.instantiate()
    root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var totals:Dictionary={"Near":0,"Far":0}
    var rolelist:Array[String]=["body","kick","zinc","rubber","paper","mixed"]
    for tier:String in ["Near","Far"]:
        for role:String in rolelist:
            var m:MeshInstance3D=n.get_node(tier+"_"+role)
            gate(tier+role+" mesh real",m.mesh != null and m.mesh.get_faces().size()>0)
            gate(tier+role+" PBR maps",m.material_override is StandardMaterial3D and m.material_override.albedo_texture != null and m.material_override.normal_texture != null and m.material_override.roughness_texture != null)
            gate(tier+role+" visibility range",abs(m.visibility_range_begin-(0.0 if tier=="Near" else 6.0))<0.0001 and abs(m.visibility_range_end-(6.0 if tier=="Near" else 40.0))<0.0001)
            totals[tier]+=m.mesh.get_faces().size()/3
    gate("matching registered Near triangle count", totals["Near"]==6880,totals)
    gate("matching registered Far triangle count", totals["Far"]==2904)
    gate("Far reduction over 50 percent",totals["Far"]*2<totals["Near"])
    for role:String in ["body","kick","zinc","rubber"]:
        var s:CollisionShape3D=n.get_node("StaticCollision/Shape_"+role)
        gate(role+" actual concave authored collision",s.shape is ConcavePolygonShape3D and s.shape.data.size()>0 and s.shape.backface_collision)
    # Native physics rays hit deep floors, not a flat texture or painted fake open mouth.
    for c:float in [-.181,.181]:
        for x:float in [-.091,0.,.091]:
            for z:float in [-.085,0.,.085]:
                var d:Dictionary=ray(n,Vector3(c+x,1,z),Vector3(c+x,0,z))
                var h:float=d.position.y if not d.is_empty() else -1.0
                gate("open liner depth "+str(c)+"/"+str(x)+"/"+str(z),h>.119 and h<.130,h)
    for x:float in [-.009,0.,.009]:
        var a:Dictionary=ray(n,Vector3(x,1,0),Vector3(x,0,0))
        var h:float=a.position.y if not a.is_empty() else -1.0
        gate("raised divider real "+str(x),h>.745 and h<.762,h)
    for c:float in [-.181,.181]:
        for z:float in [-.179,.179]:
            var a:Dictionary=ray(n,Vector3(c,1,z),Vector3(c,0,z))
            var h:float=a.position.y if not a.is_empty() else -1.0
            gate("folded perimeter rim "+str(c)+"/"+str(z),h>.750 and h<.763,h)
    for x:float in [-.37,.37]:
        for z:float in [-.10,0.,.10]:
            var a:Dictionary=ray(n,Vector3(x,1,z),Vector3(x,0,z))
            var h:float=a.position.y if not a.is_empty() else -1.0
            gate("seated outside top rim coverage "+str(x)+"/"+str(z),h>.754 and h<.763,h)
    for x:float in [-.3,.3]:
        for z:float in [-.116,.116]:
            var a:Dictionary=ray(n,Vector3(x,-.03,z),Vector3(x,.03,z))
            var h:float=a.position.y if not a.is_empty() else -1.0
            gate("grade true foot "+str(x)+"/"+str(z),abs(h)<.0001,h)
    var wrong:Dictionary=ray(n,Vector3(0,-.03,0),Vector3(0,.006,0))
    gate("under-base negative clearance",wrong.is_empty())
    for i:float in [-1.,1.]:
        var a:Dictionary=ray(n,Vector3(i,.38,0),Vector3(0,.38,0))
        gate("convex side shell "+str(i),not a.is_empty() and abs(abs(a.position.x)-.38)<.013,a.get("position"))
        a=ray(n,Vector3(0,.38,i),Vector3(0,.38,0))
        gate("continuous front/back shell "+str(i),not a.is_empty() and abs(abs(a.position.z)-.2)<.013,a.get("position"))
    var bad=ray(n,Vector3(.48,1.,0.),Vector3(.48,0.,0.))
    gate("outside negative control no invisible shell",bad.is_empty())
    var failed=0
    for g:Dictionary in gates:
        if not g["pass"]: failed+=1
    var out={"engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-failed,"failed":failed,"triangle_count":totals,"scope":"native passive prop static collisions + true recessed holes; no map or runtime GPU claim"}
    var f:FileAccess=FileAccess.open("res://wexford-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("WEXFORD_NATIVE ",gates.size()-failed,"/",gates.size())
    if failed:
        for g in gates:
            if not g.pass: print(g)
    quit(1 if failed else 0)
