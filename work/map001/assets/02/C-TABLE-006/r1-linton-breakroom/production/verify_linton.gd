extends SceneTree
var gates:Array[Dictionary]=[]
var observations:Array[Dictionary]=[]
var footprint_observations:Array[Dictionary]=[]
func gate(n:String,y:bool,v:Variant=null)->void:gates.append({"name":n,"pass":y,"observed":v})
func ray(n:Node3D,a:Vector3,b:Vector3,mask:int=1)->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask))
func cap(n:Node3D,at:Vector3)->bool:
    var q=PhysicsShapeQueryParameters3D.new();var s=CapsuleShape3D.new();s.height=1.72;s.radius=.20;q.shape=s;q.transform=Transform3D(Basis.IDENTITY,at);q.collision_mask=1
    return not n.get_world_3d().direct_space_state.intersect_shape(q,8).is_empty()
func _initialize()->void:call_deferred("run")
func run()->void:
    var ps:PackedScene=load("res://Map001/Props/C-TABLE-006/PF_LintonShopBreakroomTable.tscn")
    var fs:PackedScene=load("res://PF_ExactRowanReceiver.tscn")
    gate("actual native original table prefab",ps!=null);gate("exact prior native floor resource fixture",fs!=null)
    if ps==null or fs==null:quit(1);return
    var table:Node3D=ps.instantiate();var floor:StaticBody3D=fs.instantiate();root.add_child(floor);root.add_child(table)
    var pos=Vector3(1,0,1);table.position=pos
    var real_floor:MeshInstance3D=floor.get_node("ActualNearFloorVisual");var actual_faces:PackedVector3Array=real_floor.mesh.get_faces()
    gate("retained actual baked floor has real geometry",actual_faces.size()/3>10000,actual_faces.size()/3)
    var visual=StaticBody3D.new();visual.collision_layer=4;visual.collision_mask=0
    var sc=CollisionShape3D.new();var conc=ConcavePolygonShape3D.new();conc.data=actual_faces;conc.backface_collision=true;sc.shape=conc;visual.add_child(sc);floor.add_child(visual)
    await process_frame
    await physics_frame
    await physics_frame
    var tri={"Near":0,"Far":0};var box=AABB();var started=false
    for tier:String in ["Near","Far"]:
        for role:String in ["board","laminate","edge","frame","zinc"]:
            var m:MeshInstance3D=table.get_node(tier+"_"+role);var mat:StandardMaterial3D=m.material_override
            gate(tier+role+" actual imported mesh",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(tier+role+" intended actual material textures",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(tier+role+" LOD transition",abs(m.visibility_range_begin-(0. if tier=="Near"else 6.5))<.0001 and abs(m.visibility_range_end-(6.5 if tier=="Near"else 40.))<.0001)
            tri[tier]+=m.mesh.get_faces().size()/3
            if tier=="Near":
                if started:box=box.merge(m.mesh.get_aabb())
                else:box=m.mesh.get_aabb();started=true
    gate("expected actual triangles",tri["Near"]==7760 and tri["Far"]==3360,tri)
    gate("Far triangle reduction over 50 percent",tri["Far"]*2<tri["Near"])
    for role:String in ["board","laminate","edge","frame","zinc"]:
        var q:CollisionShape3D=table.get_node("StaticCollision/Shape_"+role)
        gate(role+" true native source triangle collision",q.shape is ConcavePolygonShape3D and q.shape.data.size()>0 and q.shape.backface_collision)
    for tag:String in ["West_0","West_1","East_0","East_1"]:
        var sole:CollisionShape3D=table.get_node("StaticCollision/Shoe_"+tag)
        gate("solid exact source-vertex convex molded shoe "+tag,sole.shape is ConvexPolygonShape3D and sole.shape.points.size()>0)
    gate("actual metric breakroom bounds and grade pivot",box.position.y>-.00005 and box.position.y<.00005 and box.size.x>.95 and box.size.x<.98 and box.size.y>.73 and box.size.y<.75,box)
    for x:float in [-.34,.34]:
        for z:float in [-.155,.155]:
            for delta:Vector2 in [Vector2(0,0),Vector2(.011,0),Vector2(-.011,0),Vector2(0,.017),Vector2(0,-.017)]:
                var at=pos+Vector3(x+delta.x,0,z+delta.y)
                var foot=ray(table,at-Vector3(0,.02,0),at+Vector3(0,.035,0),1)
                var proxy=ray(floor,at+Vector3(0,.05,0),at-Vector3(0,.02,0),2)
                var visualhit=ray(floor,at+Vector3(0,.05,0),at-Vector3(0,.035,0),4)
                var h:float=foot.position.y if not foot.is_empty()else -2.
                var ph:float=proxy.position.y if not proxy.is_empty()else -2.
                gate("actual shoe and original floor proxy grade "+str(x)+"/"+str(z)+"/"+str(delta),abs(h)<.0003 and abs(ph)<.0003,[h,ph])
                var vh:float=visualhit.position.y if not visualhit.is_empty()else -2.
                observations.append({"shoe_x":x,"shoe_z":z,"delta":str(delta),"actual_visual_receiver_y":vh})
            # A true 2D support footprint must bridge a narrow original parquet joint rather than falsely require every isolated wood ray to be on a stave.
            var supported=0;var left_support=0;var right_support=0;var front_support=0;var back_support=0
            var total=0;var low=0;var missing=0;var min_visual=0.;var max_shoe_error=0.
            var quadrant=[0,0,0,0]
            for ix:int in range(-4,5):
                for iz:int in range(-3,4):
                    var at=pos+Vector3(x+ix*.004+.00037,0.,z+iz*.007-.00029)
                    var shoe=ray(table,at-Vector3(0,.020,0),at+Vector3(0,.035,0),1)
                    var vis=ray(floor,at+Vector3(0,.05,0),at-Vector3(0,.035,0),4)
                    var height:float=vis.position.y if not vis.is_empty()else -2.
                    var hshoe:float=shoe.position.y if not shoe.is_empty()else -2.
                    max_shoe_error=max(max_shoe_error,abs(hshoe));total+=1
                    if vis.is_empty():missing+=1
                    else:min_visual=min(min_visual,height)
                    if abs(height)<=.002:
                        supported+=1
                        if ix<0:left_support+=1
                        if ix>0:right_support+=1
                        if iz<0:back_support+=1
                        if iz>0:front_support+=1
                        if ix<0 and iz<0:quadrant[0]+=1
                        if ix<0 and iz>0:quadrant[1]+=1
                        if ix>0 and iz<0:quadrant[2]+=1
                        if ix>0 and iz>0:quadrant[3]+=1
                    elif not vis.is_empty():low+=1
            var info={"samples":total,"supported_stave_samples":supported,"observed_recess_hits":low,"no_visual_ray_hit":missing,"quadrant_support":quadrant,"min_actual_visual_hit_y":min_visual,"max_shoe_grade_error":max_shoe_error,"left":left_support,"right":right_support,"front":front_support,"back":back_support}
            footprint_observations.append({"shoe_x":x,"shoe_z":z,"footprint":info})
            gate("actual broad shoe footprint bridges original parquet joints "+str(x)+"/"+str(z),supported>=42 and quadrant.min()>=6 and left_support>=14 and right_support>=14 and front_support>=15 and back_support>=15 and max_shoe_error<.0003,info)
    for x:float in [-.20,-.08,.14,.22]:
        for z:float in [-.067,.054]:
            var at=pos+Vector3(x,0,z);var top=ray(table,at+Vector3(0,.85,0),at+Vector3(0,.55,0))
            var lower=ray(table,at+Vector3(0,.45,0),at+Vector3(0,.85,0))
            var ht:float=top.position.y if not top.is_empty()else -1.
            var hb:float=lower.position.y if not lower.is_empty()else -1.
            gate("actual tabletop face and true board underside "+str(x)+"/"+str(z),abs(ht-.7416)<.0015 and abs(hb-.713)<.0015 and ht-hb>.027,[ht,hb])
    # Native vertical space, physical loop faces and expected outside clear rays.
    gate("genuine open knee space left-right",ray(table,pos+Vector3(-.65,.46,0),pos+Vector3(.65,.46,0)).is_empty())
    gate("genuine open knee space front-back",ray(table,pos+Vector3(0,.46,-.50),pos+Vector3(0,.46,.50)).is_empty())
    for x:float in [-.34,.34]:
        var at=pos+Vector3(x,.36,.39);var a=ray(table,at,pos+Vector3(x,.36,.10))
        gate("real continuous side loop body "+str(x),not a.is_empty(),a.get("position"))
    gate("expected standing actor collision at table center",cap(table,pos+Vector3(0,.86,0)))
    gate("no phantom standing actor collision beyond table width",not cap(table,pos+Vector3(.74,.86,0)))
    table.position=pos+Vector3(0,.025,0)
    await physics_frame
    await physics_frame
    for x:float in [-.34,.34]:
        var at=pos+Vector3(x,0,.155);var f=ray(table,at-Vector3(0,.012,0),at+Vector3(0,.05,0))
        gate("deliberate +25mm table lift wrong grade detected "+str(x),not f.is_empty() and abs(f.position.y-.025)<.0005,f.get("position"))
    table.position=pos
    await physics_frame
    await physics_frame
    var a=ray(table,pos+Vector3(.34,-.012,.155),pos+Vector3(.34,.040,.155))
    gate("restore actual seated grade",not a.is_empty() and abs(a.position.y)<.0003)
    var fail=0
    for g in gates:
        if not g.pass:fail+=1;print(g)
    var out={"scope":"Actual passive native original breakroom table; exact prior Rowan baked visual resource and grade proxy test; no structural engineering, gameplay or full map claims.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fail,"failed":fail,"actual_table_bounds":str(box),"triangle_counts":tri,"actual_floor_visual_triangle_count":actual_faces.size()/3,"original_point_visual_samples":observations,"dense_actual_shoe_footprints":footprint_observations}
    var f=FileAccess.open("res://linton-validation.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));print("LINTON_NATIVE ",gates.size()-fail,"/",gates.size());quit(1 if fail else 0)
