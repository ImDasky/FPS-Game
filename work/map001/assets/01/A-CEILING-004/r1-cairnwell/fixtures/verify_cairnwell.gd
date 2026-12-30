extends SceneTree
## Reads the original installed body and independent trimesh queries from BOTH native LODs. The beam-skin collision/profile check intentionally exposes a convex hull bridging a concave return if present. No render or multiplayer assertions.
var checks:Dictionary={}
var bad:Array=[]
func test(n:String,b:bool):
 checks[n]=b
 if not b: bad.append(n)
func proxy(scope:Node3D,source:MeshInstance3D,layer:int):
 var body=StaticBody3D.new();body.collision_layer=layer;body.collision_mask=0;var shape=CollisionShape3D.new();var tri=source.mesh.create_trimesh_shape();tri.backface_collision=true;shape.shape=tri;body.add_child(shape);scope.add_child(body);body.global_transform=source.global_transform
func ray(a:Vector3,b:Vector3,m:int)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(a,b,m);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func up(x:float,z:float,m:int)->Dictionary:
 return ray(Vector3(x,-.35,z),Vector3(x,.32,z),m)
func yis(q:Dictionary,y:float,t:float=.0004)->bool:
 return not q.is_empty() and absf(q.position.y-y)<t
func _initialize(): run.call_deferred()
func run():
 var room=(load("res://PF_CairnwellActualOrthogonalBeamReceiver_004.tscn") as PackedScene).instantiate();root.add_child(room);await physics_frame;await physics_frame
 var a=room.get_node('Cairnwell');var e=room.get_node('EastMerrin');var w=room.get_node('WestMerrin');var n=room.get_node('NorthCairnwell')
 var expected=JSON.parse_string(FileAccess.get_file_as_string('res://cairnwell-expected.json'));var nt={"Near":0,"Far":0};var counts={};var slopes={};var metrics={}
 for tier in ['Near','Far']:
  for field in ['Slab','Beam','Backing']:
   var nd=a.get_node('Common/Backing' if field=='Backing' else tier+'/'+field) as MeshInstance3D
   var key=field if field=='Backing' else field+tier;var ar=nd.mesh.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX] as PackedVector3Array;var ns=ar[Mesh.ARRAY_NORMAL] as PackedVector3Array;var uv=ar[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var idx=ar[Mesh.ARRAY_INDEX] as PackedInt32Array
   test(key+' actual indexed triangle count',idx.size()==int(expected.roles[key].triangles)*3);test(key+' native normal/UV/tangent cardinality',ns.size()==v.size() and uv.size()==v.size() and ar[Mesh.ARRAY_TANGENT].size()==4*v.size())
   var all_finite=true;var normal_min=1.;var lo=Vector2(INF,INF);var hi=Vector2(-INF,-INF)
   for i in v.size():all_finite=all_finite and v[i].is_finite() and ns[i].is_finite() and uv[i].is_finite();normal_min=minf(normal_min,ns[i].length());lo=lo.min(uv[i]);hi=hi.max(uv[i])
   test(key+' finite geometry/unit normals/nonempty actual UV chart',all_finite and normal_min>.99 and (hi-lo).length()>.15)
   var mat=nd.material_override as StandardMaterial3D;test(key+' actual shared PBR material and four native maps',mat and mat.resource_path=='res://MAT_URB_Concrete_Cast_001.tres' and mat.albedo_texture and mat.normal_enabled and mat.normal_texture and mat.roughness_texture and mat.ao_enabled and mat.ao_texture)
   if field!='Backing':test(key+' correct assigned 14m LOD interval',nd.visibility_range_end==14. if tier=='Near' else nd.visibility_range_begin==14.)
   nt[tier]+=int(idx.size()/3);counts[key]=[v.size(),idx.size()/3]
  proxy(room,a.get_node(tier+'/Slab'),2 if tier=='Near' else 4);proxy(room,a.get_node(tier+'/Beam'),8 if tier=='Near' else 16)
 proxy(room,a.get_node('Common/Backing'),32);proxy(room,e.get_node('Near/CeilingPerimeterSeat'),64);proxy(room,w.get_node('Near/CeilingPerimeterSeat'),128)
 proxy(room,n.get_node('Near/Beam'),256);proxy(room,n.get_node('Near/Slab'),512);proxy(room,e.get_node('Near/ServiceCeilingSubstrate'),1024);proxy(room,w.get_node('Near/ServiceCeilingSubstrate'),2048);proxy(room,n.get_node('Common/Backing'),4096);proxy(room,n.get_node('Far/Beam'),8192)
 await physics_frame;await physics_frame
 test('native visible LOD counts and net reduction',nt.Near==int(expected.visible_near_triangles) and nt.Far==int(expected.visible_far_triangles) and nt.Far<nt.Near*.3)
 test('unchanged receiver transforms and sources',e.position==Vector3(4,0,0) and w.position==Vector3(-4,0,0) and n.position==Vector3(0,0,4) and e.scene_file_path.contains('A-CEILING-002') and w.scene_file_path.contains('A-CEILING-002') and n.scene_file_path.contains('A-CEILING-004'))
 var zs=[.13,.53,1.11,1.73,2.37,3.02,3.81]
 for x in [1.08,2.86]:
  for z in zs:
   for layer in [2,4]:
    var label='%s %.2f %.2f'%[layer,x,z]
    test(label+' recessed joint center genuinely open in panel and backed separately',up(x,z,layer).is_empty() and yis(up(x,z,32),.022))
    test(label+' both joint shoulders have distinct visible chamfers',yis(up(x-.006,z,layer),.002,.00035) and yis(up(x+.006,z,layer),.002,.00035))
    test(label+' two throat edges open and faces close',up(x-.004,z,layer).is_empty() and up(x+.004,z,layer).is_empty() and yis(up(x-.009,z,layer),0.) and yis(up(x+.009,z,layer),0.))
   test('real installed ceiling backs cosmetic joint %.2f %.2f'%[x,z],yis(up(x,z,1),0.))
 for z in zs:
  for x in [.003,3.997]:
   test('Cairnwell transverse seam two LODs/integral floor ceiling %.3f %.2f'%[x,z],yis(up(x,z,2),0.) and yis(up(x,z,4),0.) and yis(up(x,z,1),0.) and yis(ray(Vector3(x,.25,z),Vector3(x,-.25,z),32),.16))
  for x in [-.003,4.003]:
   test('Merrin original seat, continuous top, installed collider / wrong-side control %.3f %.2f'%[x,z],yis(up(x,z,128 if x<0 else 64),0.) and yis(up(x,z,1),0.) and yis(ray(Vector3(x,.25,z),Vector3(x,-.25,z),2048 if x<0 else 1024),.16) and up(x,z,2).is_empty() and up(x,z,4).is_empty())
 for x in [1.784,1.80,1.84,1.97,2.17,2.216]:
  var y=-.181 if x>=1.792 and x<=2.208 else (-.169-(x-1.78) if x<1.792 else -.169-(2.22-x))
  test('same-kit straight beam first & second placement two LODs and installed collision %.4f'%x,yis(up(x,3.998,8),y) and yis(up(x,3.998,16),y) and yis(up(x,4.002,256),y) and yis(up(x,4.002,8192),y) and yis(up(x,3.998,1),y,.0006) and yis(up(x,4.002,1),y,.0006))
 for x in [.123,.91,1.08,1.39,2.57,2.86,3.46]:
  var joint=absf(x-1.08)<.0001 or absf(x-2.86)<.0001
  var sides=up(x,3.998,2).is_empty() and up(x,4.002,512).is_empty() if joint else yis(up(x,3.998,2),0.) and yis(up(x,4.002,512),0.)
  test('longitudinal seam continuous face/recess and plenum backing %.2f'%x,sides and yis(up(x,3.998,32),.022) and yis(up(x,4.002,4096),.022) and yis(up(x,3.998,1),0.) and yis(up(x,4.002,1),0.))
 test('deliberate open hole negative controls in actual east/west Merrin unchanged',up(6.,2.,1).is_empty() and up(-2.,2.,1).is_empty())
 var side_errors=[];var worst=0.
 for y in [-.004,-.011,-.026,-.04,-.08,-.12,-.156,-.175]:
  for side in [0,1]:
   var start=Vector3(1.3 if side==0 else 2.7,y,.002);var stop=Vector3(2.,y,.002);var visual=ray(start,stop,8);var body=ray(start,stop,1)
   if visual.is_empty() or body.is_empty():test('side query has real hits '+str(y)+' '+str(side),false);continue
   var err=absf(visual.position.x-body.position.x)*1000.;worst=maxf(worst,err);side_errors.append([y,side,visual.position.x,body.position.x,err])
 test('installed beam collision follows physical nominal exposed profile at end within 0.55mm',side_errors.size()==16 and worst<.55)
 var ymin=INF;var ymax=-INF;var nh=0
 for iz in range(1,25):
  for ix in range(1,25):
   var x=.13+float(ix)*.13;var z=.12+float(iz)*.143;var q=up(x,z,2)
   if q.is_empty():continue
   if q.position.y<.005:ymin=minf(ymin,q.position.y);ymax=maxf(ymax,q.position.y);nh+=1
 test('actual native room-side concrete surface is not flat, both signs over field',nh>300 and ymin<-.0004 and ymax>.0004);metrics={'triangles':nt,'vertices_and_triangles':counts,'pair_of_4m_transverse_receivers':'A-CEILING-002 real through-hole kept both sides','same_type_4m_beam_continuation':true,'joint_centers_m':[1.08,2.86],'ray_shoulder_chamfers_m':[-.006,.006],'actual_native_slab_sample_range_mm':[1000*ymin,1000*ymax],'native_panel_stations':nh,'beam_collider_at_original_socket_worst_error_mm':worst,'beam_collider_section_tests':side_errors}
 var data={'asset':'A-CEILING-004 Cairnwell original recovered service soffit','engine':Engine.get_version_info().string,'checks':checks,'failed':bad,'metrics':metrics,'scope':'Fresh isolated native Godot headless imported indexed meshes, real primitive/static collision, original neighbor fixtures; no GPU, network or live map validation.'};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,'  ')+'\n');f.close();print('CAIRNWELL_NATIVE ',checks.size()-bad.size(),'/',checks.size(),' ',bad,' worst beam skin error mm ',worst,' native relief ',metrics.actual_native_slab_sample_range_mm);quit(0 if bad.is_empty() else 6)
