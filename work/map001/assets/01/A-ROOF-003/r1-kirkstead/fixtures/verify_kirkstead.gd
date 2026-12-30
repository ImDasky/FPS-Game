extends SceneTree
var tests={}
var bad=[]
func test(label:String,ok:bool):
 tests[label]=ok
 if not ok:bad.append(label)
func _initialize(): run.call_deferred()
func proxy(room:Node3D,mesh:MeshInstance3D,mask:int):
 var b=StaticBody3D.new();b.collision_layer=mask;b.collision_mask=0;var s=CollisionShape3D.new();var tr=mesh.mesh.create_trimesh_shape();tr.backface_collision=true;s.shape=tr;b.add_child(s);room.add_child(b);b.global_transform=mesh.global_transform
func ray(a:Vector3,b:Vector3,mask:int)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(a,b,mask);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func down(x:float,z:float,mask:int)->Dictionary:return ray(Vector3(x,.26,z),Vector3(x,-.3,z),mask)
func up(x:float,z:float,mask:int)->Dictionary:return ray(Vector3(x,-.3,z),Vector3(x,.26,z),mask)
func yis(h:Dictionary,y:float,t:float=.00035)->bool:return not h.is_empty() and absf(h.position.y-y)<t
func run():
 var src=load("res://PF_KirksteadActualGridReceiver_003.tscn") as PackedScene;var room=src.instantiate();root.add_child(room);await physics_frame;await physics_frame
 var a=room.get_node('Kirkstead');var e=room.get_node('EastKirkstead');var n=room.get_node('NorthKirkstead');var old=room.get_node('WestMerrinDatumOnly');var g=JSON.parse_string(FileAccess.get_file_as_string('res://kirkstead-geometry.json'));var tr={"Near":0,"Far":0}
 for tier in ['Near','Far']:
  for role in ['Roll','Pavers','Base','MembraneBacking','Seats']:
   var group=tier if role in ['Roll','Pavers'] else 'Common';var node=a.get_node(group+'/'+role) as MeshInstance3D;var key=role+(tier if group!='Common' else '');var ar=node.mesh.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX] as PackedVector3Array;var ix=ar[Mesh.ARRAY_INDEX] as PackedInt32Array;var norm=ar[Mesh.ARRAY_NORMAL] as PackedVector3Array;var uv=ar[Mesh.ARRAY_TEX_UV] as PackedVector2Array
   test(key+tier+' exact native role indexed face count',ix.size()==int(g.roles[key].triangles)*3);test(key+tier+' real normal/tangent/UV arrays',norm.size()==v.size() and uv.size()==v.size() and ar[Mesh.ARRAY_TANGENT].size()==v.size()*4)
   var good=true;for i in v.size():good=good and v[i].is_finite() and uv[i].is_finite() and norm[i].is_finite() and norm[i].length()>.99
   test(key+tier+' finite vertices and unit normals',good)
   var mat=node.material_override as StandardMaterial3D
   if role in ['Roll','Pavers','Base']:test(key+tier+' native exact PBR map dependencies',mat and mat.albedo_texture and mat.normal_enabled and mat.normal_texture and mat.roughness_texture and mat.ao_enabled and mat.ao_texture)
   if group!='Common':test(key+' 14m specified visibility interval',node.visibility_range_end==14.0 if tier=='Near' else node.visibility_range_begin==14.0)
   tr[tier]+=int(ix.size()/3)
 test('visible LOD totals exact and meaningful reduction',tr.Near==int(g.triangles.Near) and tr.Far==int(g.triangles.Far) and tr.Far<tr.Near*.36)
 for pair in [['Near/Roll',2],['Far/Roll',4],['Near/Pavers',8],['Far/Pavers',16],['Common/Base',32],['Common/MembraneBacking',64],['Common/Seats',128]]:proxy(room,a.get_node(pair[0]),pair[1])
 proxy(room,e.get_node('Near/Roll'),256);proxy(room,e.get_node('Common/Base'),512);proxy(room,n.get_node('Near/Roll'),1024);proxy(room,n.get_node('Near/Pavers'),2048);proxy(room,n.get_node('Far/Roll'),4096);proxy(room,n.get_node('Far/Pavers'),8192);proxy(room,old.get_node('Near/ServiceCeilingSubstrate'),16384)
 await physics_frame;await physics_frame
 var stations=[.17,.49,.97,1.36,1.79,2.21,2.69,3.15,3.74]
 var lh=[];var pp=[];var maxerr=0.;var support_gap=0.
 for z in stations:
  for seam in [1.,2.,3.]:
   for layer in [2,4]:
    var hit=down(seam-.035,z,layer);var fl=down(seam-.10,z,layer);var side=down(seam+.070,z,layer)
    var okay=not hit.is_empty() and hit.position.y>.0033 and hit.position.y<.0047 and yis(fl,0.) and yis(side,0.)
    test('native closed rolled lapped raised lip + opposite flat %.1f %.2f %d'%[seam,z,layer],okay)
    if okay:lh.append(hit.position.y*1000.)
 for i in g.paver_bounds.size():
  var b=g.paver_bounds[i];var x=(b[0]+b[1])/2.;var z=(b[2]+b[3])/2.
  for layer in [8,16]:
   var top=down(x,z,layer);var bottom=up(x,z,layer);var bevel=down(b[0]+.0025,z,layer)
   test('closed paver underside and sloped bevel above substrate '+str(i)+' '+str(layer),not top.is_empty() and top.position.y>.048 and top.position.y<.052 and yis(bottom,.012) and yis(bevel,.047,.00065))
   if not top.is_empty():pp.append(top.position.y*1000.)
   test('genuine paver side open negative '+str(i)+' '+str(layer),down(b[0]-.001,z,layer).is_empty())
  for xx in [b[0]+.107,b[1]-.107]:
   for zz in [b[2]+.107,b[3]-.107]:
    var seat=down(xx,zz,128);var paver=up(xx,zz,8);var roof=down(xx,zz,2)
    if not seat.is_empty() and not paver.is_empty():support_gap=maxf(support_gap,absf(seat.position.y-paver.position.y)*1000.)
    test('actual 32 seat tops touch real paver underside & neutral membrane '+str(i)+' '+str(xx)+' '+str(zz),yis(seat,.012) and yis(paver,.012) and yis(up(xx,zz,128),0.) and yis(roof,0.))
  test('installed static collision approximates roof walkway top '+str(i),yis(down(x,z,1),.05))
 for z in stations:
  test('x4 same-kit flush actual roof visible top and collision '+str(z),yis(down(3.997,z,2),0.) and yis(down(4.003,z,256),0.) and yis(down(3.997,z,1),0.) and yis(down(4.003,z,1),0.))
  test('x4 substrate bottoms & deliberate wrong-side rays '+str(z),yis(up(3.997,z,32),-.16) and yis(up(4.003,z,512),-.16) and down(4.003,z,2).is_empty())
  test('west original actual concrete backing top accepts flush roof datum '+str(z),yis(down(-.003,z,16384),0.) and yis(down(.003,z,2),0.) and yis(down(-.003,z,1),0.) and yis(down(.003,z,1),0.))
 for x in [.12,.965,1.30,1.965,2.46,2.965,3.30,3.965]:
  var lap=roundf(x)<=3. and roundf(x)>=1. and absf(x-roundf(x))>.02 and absf(x-roundf(x))<.055
  var y=.004 if lap else 0.
  test('longitudinal 4m exact tier-to-tier membrane seam '+str(x),yis(down(x,3.998,2),y,.0003) and yis(down(x,3.998,4),y,.0003) and yis(down(x,4.002,1024),y,.0003) and yis(down(x,4.002,4096),y,.0003))
 for x in [1.38,2.35]:
  test('longitudinal paver open joint 8mm + smooth nominal installed top '+str(x),down(x,3.998,8).is_empty() and down(x,4.002,2048).is_empty() and yis(down(x,3.998,1),.05) and yis(down(x,4.002,1),.05))
 test('original Merrin through opening still clear and outer placements exact',down(-2.,2.,1).is_empty() and old.position==Vector3(-4,-.16,0) and e.position==Vector3(4,0,0) and n.position==Vector3(0,0,4))
 test('full underlying membrane is real and physically separate from field and slab',yis(down(2.4,2.21,64),-.005) and yis(down(2.4,2.21,32),-.009) and yis(up(2.4,2.21,32),-.16))
 var rc={'asset':'A-ROOF-003 Kirkstead','engine':Engine.get_version_info().string,'checks':tests,'failed':bad,'metrics':{'native_visible_triangles':tr,'native_lap_height_minmax_mm':[lh.min(),lh.max()],'native_paver_top_minmax_mm':[pp.min(),pp.max()],'seat_top_to_paver_underside_max_gap_mm':support_gap},'scope':'Actual native isolated imported roof and original Merrin datum. Geometry and static smooth collision only, not gameplay traversal/real structural design or native raster performance.'};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(rc,'  ')+'\n');f.close();print('KIRKSTEAD_NATIVE ',tests.size()-bad.size(),'/',tests.size(),' ',bad,' ',rc.metrics);quit(0 if bad.is_empty() else 6)
