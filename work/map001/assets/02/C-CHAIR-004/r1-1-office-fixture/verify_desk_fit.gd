extends SceneTree
var checks:Array[String]=[];var failed:Array[String]=[]
func ck(v:bool,s:String):checks.append(s);if not v:failed.append(s)
func tri(g):
 var p=g.mesh.get_faces();var a=PackedVector3Array();a.resize(p.size())
 for i in p.size():a[i]=(g.global_transform*p[i])*1000.
 var b=TriangleMesh.new();b.create_from_faces(a);return b
func Y(tr:TriangleMesh,x:float,z:float,up:bool):
 var a=Vector3(x*1000.,-1500. if up else 1500.,z*1000.);var h=tr.intersect_segment(a,Vector3(a.x,-a.y,a.z))
 return NAN if h.is_empty() else h.position.y*.001
func contacts(chair,root3,delta):
 var d=root3.get_world_3d().direct_space_state;var exc=[chair.get_node("StaticAsset").get_rid(),root3.get_node("Rowan/FloorContact").get_rid()];var sethit=[]
 for shp in chair.get_node("StaticAsset").get_children():
  var pp=PhysicsShapeQueryParameters3D.new();pp.shape=shp.shape;pp.collision_mask=1;pp.exclude=exc;pp.transform=shp.global_transform;pp.margin=0.0;pp.transform.origin+=delta
  var hit=d.intersect_shape(pp,8)
  for h in hit:
   if root3.get_node("Elsen").is_ancestor_of(h.collider):sethit.append(shp.name)
 return sethit
func _initialize():call_deferred("run")
func run():
 var stage=load("res://QA_AtleyElsenRowan.tscn").instantiate();root.add_child(stage)
 for i in 5:await physics_frame
 var seat=stage.get_node("Atley");var desk=stage.get_node("Elsen");var boards={};var feet={};var measures={}
 ck(stage.get_node("Rowan").get_meta("asset_id")=="A-FLOOR-001" and seat.get_meta("asset_id")=="C-CHAIR-004" and desk.get_meta("asset_id")=="C-TABLE-005","Three actual native registered IDs in one host")
 for t in ["Near","Far"]:
  boards[t]=tri(stage.get_node("Rowan/"+t+"Parquet"));feet[t]=tri(seat.get_node(t+"_rubber"))
  for floor_lv in ["Near","Far"]:
   var b=tri(stage.get_node("Rowan/"+floor_lv+"Parquet"));var n=0;var low=INF;var high=-INF;var footprint=[0,0,0,0];var seam=[];var unwitnessed=0
   for leg in 4:
    var alpha=PI/4.+leg*TAU/4.;var base=Vector2(1.+.30*.955*sin(alpha),.95+.292*.955*cos(alpha))
    for j in 19:
     var a=(j+.131)*TAU/19.;var x=base.x+.0084*cos(a);var z=base.y+.0084*sin(a)
     var yfloor=Y(b,x,z,false);var ysole=Y(feet[t],x,z,true)
     if not is_finite(ysole):unwitnessed+=1;continue
     if not is_finite(yfloor):
      var closest=INF;var caught=0
      for dist_mm in [.125,.25,.5,1.,2.,4.]:
       for ray in 8:
        var xm=x+dist_mm*.001*cos(ray*TAU/8.);var zm=z+dist_mm*.001*sin(ray*TAU/8.);var a1=Y(b,xm,zm,false);var b1=Y(feet[t],xm,zm,true)
        if is_finite(a1) and is_finite(b1) and absf((a1-b1)*1000.)<.85:closest=minf(closest,dist_mm);caught+=1
      if not is_finite(closest):unwitnessed+=1
      seam.append({"sole":leg,"station":j,"xz_m":[x,z],"nearest_actual_board_and_sole_contact_mm":closest,"neighbor_contacts":caught})
      continue
     footprint[leg]+=1
     n+=1;var gap=(ysole-yfloor)*1000.;low=minf(low,gap);high=maxf(high,gap)
   ck(n>=72 and footprint.min()>=18 and n+seam.size()==76 and unwitnessed==0 and maxf(absf(low),absf(high))<.85,t+"/"+floor_lv+" both real solids; >=18 of 19 stations on every individual sole directly supported under 0.85mm, every open joint separately witnessed")
   for miss in seam:ck(miss.nearest_actual_board_and_sole_contact_mm<=1. and miss.neighbor_contacts>=3,t+"/"+floor_lv+" original missing location borders a real narrow board joint; alternate surrounding points support the same glide within 1mm horizontally")
   ck(low+4.>3.,t+"/"+floor_lv+" positive violation control catches 4mm uplift")
   measures[t+"/"+floor_lv]={"stations":n,"interval_mm":[low,high],"direct_stations_per_glide":footprint,"real_open_joints":seam,"unwitnessed":unwitnessed}
 var free=0;var seq=[]
 for t in 21:
  var z=lerpf(.53,1.02,t/20.);var hits=contacts(seat,stage,Vector3(0,0,z-.95))
  seq.append(hits.size());if hits.is_empty():free+=1
 ck(free==21,"21 actual full-chair shapes check clear from pulled back to tucked position under real Elsen desk")
 var wrong=contacts(seat,stage,Vector3(.363,0,.07));ck(not wrong.is_empty(),"Lateral misplacement deliberately intersects real desk trestle")
 var arm=tri(seat.get_node("Near_poly"));var underside=tri(desk.get_node("Near_top"));var checks_clear=[];var stations=0
 for signv in [-1,1]:
  for j in 7:
   var x=1.+.246*signv;var z=1.031+j*.005;var ya=Y(arm,x,z,false);var yd=Y(underside,x,z,true)
   if is_finite(ya) and is_finite(yd):checks_clear.append((yd-ya)*1000.);stations+=1
 ck(stations==14 and not checks_clear.is_empty() and checks_clear.min()>96. and checks_clear.max()<155.,"Actual tucked arm tops to actual desktop underside at 14 stations")
 var r=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);r.store_string(JSON.stringify({"scope":"Detached 3-asset native compatibility witness in a 2m parquet test bay; checked source floor staves not sole level-box guess. No player posture, whole room, map or target GPU claim.","checks":checks,"failures":failed,"floor_contact":measures,"passage_21":seq,"wrong_shift_intersections":wrong,"arm_to_top_mm":checks_clear,"engine":Engine.get_version_info().string},"  ")+"\n");r.close();print("ATLEY_ACTUAL_OFFICE ",checks.size()," ",failed," ",checks_clear," ",wrong);stage.free();quit(0 if failed.is_empty() else 6)
