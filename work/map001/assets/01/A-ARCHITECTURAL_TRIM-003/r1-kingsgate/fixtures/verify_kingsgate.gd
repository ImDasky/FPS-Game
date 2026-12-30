extends SceneTree
var tests={}
var bad=[]
func test(n:String,k:bool):
 tests[n]=k
 if not k:bad.append(n)
func _initialize():run.call_deferred()
func proxy(root_node:Node3D,n:MeshInstance3D,bit:int):
 var b=StaticBody3D.new();b.collision_layer=bit;b.collision_mask=0;var s=CollisionShape3D.new();var t=n.mesh.create_trimesh_shape();t.backface_collision=true;s.shape=t;b.add_child(s);root_node.add_child(b);b.global_transform=n.global_transform
func ray(a:Vector3,b:Vector3,bit:int):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func front(x:float,y:float,l:int):return ray(Vector3(x,y,.60),Vector3(x,y,-.15),l)
func back(x:float,y:float,l:int):return ray(Vector3(x,y,-.15),Vector3(x,y,.60),l)
func up(x:float,z:float,l:int):return ray(Vector3(x,.49,z),Vector3(x,.82,z),l)
func isz(q:Dictionary,z:float,t:float=.0005):return not q.is_empty() and absf(q.position.z-z)<t
func isy(q:Dictionary,y:float,t:float=.0005):return not q.is_empty() and absf(q.position.y-y)<t
func run():
 var r=load('res://PF_KingsgateActualRidgemereJoinedBands_003.tscn').instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node('Kingsgate');var e=r.get_node('EastTrim');var w=r.get_node('WestTrim');var old=r.get_node('OriginalRidgemere');var oldw=r.get_node('OriginalWestNeighbor');var ex=JSON.parse_string(FileAccess.get_file_as_string('res://kingsgate-geometry.json'));var count={'Near':0,'Far':0};var data={}
 for tier in ['Near','Far']:
  for role in ['Stone','Backing','Joint']:
   var gr=tier if role=='Stone' else 'Common';var key=role+tier if role=='Stone'else role;var nd=a.get_node(gr+'/'+role)as MeshInstance3D;var ar=nd.mesh.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX]as PackedVector3Array;var n=ar[Mesh.ARRAY_NORMAL]as PackedVector3Array;var uv=ar[Mesh.ARRAY_TEX_UV]as PackedVector2Array;var t=ar[Mesh.ARRAY_TANGENT];var idx=ar[Mesh.ARRAY_INDEX]as PackedInt32Array
   test(key+tier+' original imported face and UV normals tangent array cardinality',idx.size()==int(ex.roles[key].triangles)*3 and n.size()==v.size()and uv.size()==v.size()and t.size()==v.size()*4)
   var ok=true;for i in v.size():ok=ok and v[i].is_finite() and n[i].is_finite() and n[i].length()>.99 and uv[i].is_finite()
   test(key+tier+' finite source geometry and normals',ok)
   var mat=nd.material_override as StandardMaterial3D;test(key+tier+' real exact original PBR stock',mat and mat.resource_path.ends_with('MAT_URB_Stone_Plinth_001.tres'if role=='Stone'else'MAT_URB_Concrete_Cast_001.tres')and mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.ao_texture)
   if role=='Stone':test(key+' correct 12m visibility gate',nd.visibility_range_end==12. if tier=='Near'else nd.visibility_range_begin==12.)
   count[tier]+=int(idx.size()/3);data[key]=[v.size(),int(idx.size()/3)]
 test('native triangle totals exact and meaningful reduction',count.Near==int(ex.triangle_counts.Near)and count.Far==int(ex.triangle_counts.Far)and count.Far<count.Near*.36)
 for p in [['Near/Stone',2],['Far/Stone',4],['Common/Backing',8],['Common/Joint',16]]:proxy(r,a.get_node(p[0]),p[1])
 for p in [['Near/Stone',32],['Far/Stone',64],['Common/Backing',128],['Common/Joint',256]]:proxy(r,e.get_node(p[0]),p[1])
 for p in [['Near/Stone',512],['Far/Stone',1024],['Common/Backing',2048],['Common/Joint',4096]]:proxy(r,w.get_node(p[0]),p[1])
 proxy(r,old.get_node('Near/PiercedRenderedShell'),8192);proxy(r,oldw.get_node('Near/PiercedRenderedShell'),16384)
 await physics_frame;await physics_frame
 var gp=[];var join=[];var backg=[];var disp=[];var colerr=[]
 for v in ex.actual_three_block_intervals:
  var xa=float(v[0]);var xb=float(v[1])
  for u in [.10,.29,.50,.74,.89]:
   var x=lerpf(xa,xb,u)
   for tier in [2,4]:
    var recessed=up(x,.322,tier);var beside=up(x,.331,tier)
    test('real concave underside pocket throat depth %.4f %d'%[x,tier],isy(recessed,.688,.00055)and isy(beside,.678,.00055))
    if not recessed.is_empty()and not beside.is_empty():gp.append((recessed.position.y-beside.position.y)*1000.)
   var ci=up(x,.322,1);test('actual static concave nominal collider includes real recess %.4f'%x,isy(ci,.688,.0006))
   test('actual source underside geometry seats over nominal continuous backing %.4f'%x,isz(back(x,.646,2),.257)and isz(back(x,.646,4),.257)and isz(front(x,.646,8),.257))
   var actual=front(x,.644,2);var body=front(x,.644,1)
   test('nominal collider follows visible macro face with bounded micro-relief %.4f'%x,not actual.is_empty()and isz(body,.312,.0006)and absf(actual.position.z-body.position.z)<.0035)
   if not actual.is_empty()and not body.is_empty():colerr.append(absf(actual.position.z-body.position.z)*1000.)
 for x in [.665,1.335]:
  for y in [.580,.644,.707]:
   var a0=front(x,y,2);var a1=front(x,y,4);var b=front(x,y,16);var c=front(x-.010,y,2);var d=front(x+.010,y,2)
   var ok=a0.is_empty()and a1.is_empty()and not b.is_empty()and not c.is_empty()and not d.is_empty() and c.position.z-b.position.z>.003 and d.position.z-b.position.z>.003
   test('actual distinct 6mm block mouth, no stone, true recessed binder %.3f %.3f'%[x,y],ok)
   if ok:join.append(1000*minf(c.position.z-b.position.z,d.position.z-b.position.z))
 for k in [0.,2.]:
  var oldbit=512 if k==0 else 2;var newbit=2 if k==0 else 32;var oldfar=1024 if k==0 else 4;var newfar=4 if k==0 else 64;var oldjoint=4096 if k==0 else 16;var newjoint=16 if k==0 else 256
  for y in [.58,.644,.707]:
   var l=front(k-.002,y,oldbit);var rr=front(k+.002,y,newbit);var lf=front(k-.002,y,oldfar);var rf=front(k+.002,y,newfar);var lj=front(k-.002,y,oldjoint);var rj=front(k+.002,y,newjoint)
   test('two real 2m-module sockets create 8mm backed visible mouth at %.1f %.3f'%[k,y],l.is_empty()and rr.is_empty()and lf.is_empty()and rf.is_empty()and not lj.is_empty()and not rj.is_empty()and absf(lj.position.z-rj.position.z)<.00035 and not front(k-.012,y,oldbit).is_empty()and not front(k+.012,y,newbit).is_empty())
  test('deliberate wrong side beyond nominal module extent %.1f'%k,front(k-.005,.644,newbit).is_empty()and front(k+.005,.644,oldbit).is_empty())
 for i in range(1,40):
  var x=.1*i;var layer=8 if x<2 else 128
  for y in [.570,.625,.690,.742]:
   var face=front(x,y,8192);var pad=back(x,y,layer)
   var ok=not face.is_empty()and not pad.is_empty()
   var delta=1.0
   if ok:delta=face.position.z-pad.position.z;backg.append(delta*1000.)
   test('actual continuous trim backing seats on original measured wall %.2f %.3f'%[x,y],ok and delta>=0. and delta<.001)
 for ix in range(1,101):
  var x=1.99*ix/101.
  var q=front(x,.644,2)
  if not q.is_empty():disp.append((q.position.z-.312)*1000.)
 test('actual stone face demonstrates nonzero signed height source geometry, not a flat textured plane',disp.size()>85 and disp.min()<-.15 and disp.max()>.15)
 test('original paired walls preserve original scene source and transform',old.position==Vector3.ZERO and oldw.position==Vector3(-4,0,0)and old.scene_file_path==oldw.scene_file_path and old.scene_file_path.contains('A-WALL-007')and e.position==Vector3(2,0,0)and w.position==Vector3(-2,0,0))
 var res={'asset':'A-ARCHITECTURAL_TRIM-003 Kingsgate','engine':Engine.get_version_info().string,'checks':tests,'failed':bad,'metrics':{'visible_triangles':count,'source_mesh_array_counts':data,'actual_underside_pocket_depth_mm_minmax':[gp.min(),gp.max()],'real_visible_binder_setback_mm_minmax':[join.min(),join.max()],'actual_original_wall_mount_capture_range_mm':[backg.min(),backg.max()],'source_front_face_relief_mm_minmax':[disp.min(),disp.max()],'static_nominal_collider_max_difference_mm':colerr.max()},'scope':'Only native source geometry and real original wall assembly plus static nominal concave trim collider. No structural, weather, player or native GPU performance claim.'};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(res,'  ')+'\n');f.close();print('KINGSGATE_NATIVE ',tests.size()-bad.size(),'/',tests.size(),' ',bad,' ',res.metrics);quit(0 if bad.is_empty()else 6)
