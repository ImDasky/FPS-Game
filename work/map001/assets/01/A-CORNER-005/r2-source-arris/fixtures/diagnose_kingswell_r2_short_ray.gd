extends SceneTree
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,bit:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(mesh:Mesh,bit:int,scale:float=1.,offset=Vector3.ZERO):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=bit;var c=CollisionShape3D.new()
 var sh=mesh.create_trimesh_shape();sh.backface_collision=true
 if scale!=1.:
  var verts=sh.get_faces()
  for i in verts.size():verts[i]*=scale
  sh.set_faces(verts)
 c.shape=sh;s.add_child(c);root.add_child(s);s.position=offset
func run():
 var m=load("res://assets/map001/architecture/A-CORNER-005/KingswellR2/SM_URB_KingswellRealMortarJoints_005.obj")
 proxy(m,1);proxy(m,2,10.,Vector3(30,0,0))
 var b=load("res://assets/map001/architecture/A-CORNER-005/KingswellR2/SM_URB_KingswellIndividualBrickNear_005.obj");proxy(b,4)
 await physics_frame;await physics_frame
 var j=JSON.parse_string(FileAccess.get_file_as_string("res://kingswell-r2-expected.json"));var stations=[]
 for z in j.head_joints:
  if not int(z[6]) in [18,19,20,21,22]:continue
  var s=(float(z[1])+float(z[2]))*.5;var y=(float(z[3])+float(z[4]))*.5;var q=float(z[5])
  var p=Vector3(s,y,q) if z[0]=="front" else Vector3(1+q,y,s);var d=Vector3(0,0,1) if z[0]=="front" else Vector3.RIGHT
  stations.append([p,d,"head"])
 for z in j.bed_joints:
  var y=(float(z[0])+float(z[1]))*.5;var q=float(z[2])
  if y<1.35 or y>1.74:continue
  for side in [false,true]:
   for v in ([.60,.72,.84,.95] if not side else [-.07,-.18,-.31,-.40]):
    var p=Vector3(v,y,q) if not side else Vector3(1+q,y,v);var d=Vector3.RIGHT if side else Vector3(0,0,1)
    stations.append([p,d,"bed"])
 var rows=[];var good=[0,0,0,0];var misses=[0,0,0,0]
 for st in stations:
  var p=st[0];var d=st[1];var q2=p*10+Vector3(30,0,0)
  var rays=[ray(p+d*.05,p-d*.025,1),ray(p+d*.50,p-d*.25,1),ray(p+d*1.5,p-d*.25,1),ray(q2+d*.5,q2-d*.25,2)]
  var vals=[]
  for i in range(4):
   var h=rays[i]
   if h.is_empty():vals.append(null);misses[i]+=1;continue
   var dep=-(h.position-p).dot(d) if i<3 else -(h.position-q2).dot(d)/10
   vals.append(dep*1000)
   if dep>.0017 and dep<.0033:good[i]+=1
  rows.append({"type":st[2],"station":[p.x,p.y,p.z],"depth_mm":[vals[0],vals[1],vals[2],vals[3]]})
 var back=[]
 for z in [["Corner_22","front",Vector3(.904,1.6975,-.088),Vector3(0,0,1)],["Side_20_1","side",Vector3(.913,1.5475,-.211),Vector3.RIGHT]]:
  var p=z[2];var d=z[3];var v=[]
  for length in [.025,.2,1.5]:
   var h=ray(p-d*.004,p+d*length,4);v.append(null if h.is_empty() else (h.position-p).dot(d)*1000)
  back.append({"brick":z[0],"face":z[1],"rear_hit_error_mm_short_medium_long":v})
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"physics_engine":ProjectSettings.get_setting("physics/3d/physics_engine"),"scope":"Same actual decorative mortar mesh; native short, medium, long ray lengths and explicitly diagnostic 10x scaled native face array. Original player collision untouched. No inference of exact internal backend threshold absent source verification.","test_count":stations.size(),"query_types":["0.075m short native","0.75m medium native","1.75m long native","10x actual shape source geometry diagnostic"],"correct_raked_depth_counts":good,"miss_counts":misses,"rows":rows,"rear_face_diagnostic":back},"  ")+"\n");f.close();print("KINGSWELL_R2_RAY_LENGTH ",good," ",misses," ",back);quit(0)
