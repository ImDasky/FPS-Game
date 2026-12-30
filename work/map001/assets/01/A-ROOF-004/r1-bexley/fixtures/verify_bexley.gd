extends SceneTree
var checks={}
var bad=[]
func test(label:String,b:bool):
 checks[label]=b
 if not b:bad.append(label)
func _initialize():run.call_deferred()
func proxy(root_node:Node3D,mesh:MeshInstance3D,mask:int):
 var b=StaticBody3D.new();b.collision_layer=mask;b.collision_mask=0;var s=CollisionShape3D.new();var tr=mesh.mesh.create_trimesh_shape();tr.backface_collision=true;s.shape=tr;b.add_child(s);root_node.add_child(b);b.global_transform=mesh.global_transform
func ray(a:Vector3,b:Vector3,mask:int)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(a,b,mask);q.hit_back_faces=true;return root.world_3d.direct_space_state.intersect_ray(q)
func down(x:float,z:float,mask:int):return ray(Vector3(x,.8,z),Vector3(x,-.4,z),mask)
func up(x:float,z:float,mask:int):return ray(Vector3(x,-.4,z),Vector3(x,.8,z),mask)
func yis(hit:Dictionary,y:float,t:float=.0004)->bool:return not hit.is_empty() and absf(hit.position.y-y)<t
func plane(z:float)->float:return .245+.055*(z-.94)
func run():
 var r=load("res://PF_BexleyActualKirksteadReceiver_004.tscn").instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node('Bexley');var e=r.get_node('EastKirkstead');var n=r.get_node('NorthKirkstead');var j=JSON.parse_string(FileAccess.get_file_as_string("res://bexley-geometry.json"));var t={'Near':0,'Far':0};var count={}
 for tier in ['Near','Far']:
  for role in ['Curb','Cap','Frame','Deck','Top','Glass','Gaskets']:
   var group=tier if role in ['Curb','Cap','Frame']else 'Common';var nm=role+tier if group!='Common'else role;var nd=a.get_node(group+'/'+role) as MeshInstance3D;var ar=nd.mesh.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX] as PackedVector3Array;var normal=ar[Mesh.ARRAY_NORMAL] as PackedVector3Array;var uv=ar[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var idx=ar[Mesh.ARRAY_INDEX] as PackedInt32Array
   test(nm+tier+' actual triangle and vertex arrays',idx.size()==int(j.roles[nm].triangles)*3 and normal.size()==v.size() and uv.size()==v.size() and ar[Mesh.ARRAY_TANGENT].size()==v.size()*4)
   var good=true;for i in v.size():good=good and v[i].is_finite() and normal[i].is_finite() and normal[i].length()>.99 and uv[i].is_finite()
   test(nm+tier+' finite and valid authored normal/UV data',good);t[tier]+=int(idx.size()/3);count[nm]=[v.size(),int(idx.size()/3)]
   var mat=nd.material_override as StandardMaterial3D
   if role in ['Curb','Deck','Top','Cap','Frame']:test(nm+tier+' exact existing PBR refs',mat and mat.albedo_texture and mat.normal_enabled and mat.roughness_texture and mat.normal_texture)
   if role=='Glass':test('real native glass material alpha (not decorative opaque surface) '+tier,mat and mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and mat.albedo_color.a<.2 and mat.roughness<.12)
   if group!='Common':test(nm+' exact assigned near/far interval',nd.visibility_range_end==14.0 if tier=='Near'else nd.visibility_range_begin==14.0)
 test('actual native total visible count and LOD reduction',t.Near==int(j.triangle_counts.Near) and t.Far==int(j.triangle_counts.Far) and t.Far<t.Near*.4)
 for v in [['Common/Deck',2],['Common/Top',4],['Near/Curb',8],['Far/Curb',16],['Near/Cap',32],['Far/Cap',64],['Near/Frame',128],['Far/Frame',256],['Common/Glass',512],['Common/Gaskets',1024]]:proxy(r,a.get_node(v[0]),v[1])
 for v in [[e,'Near/Roll',2048],[e,'Common/Base',4096],[n,'Near/Roll',8192],[n,'Common/Base',16384]]:proxy(r,v[0].get_node(v[1]),v[2])
 await physics_frame;await physics_frame
 var thick=[];var seat_gaps=[];var inside_height=[];var capgap=[]
 for z in [1.16,1.57,1.99,2.39,2.84]:
  for x in [1.42,1.66,1.84,2.11,2.37,2.56]:
   var low=up(x,z,512);var high=down(x,z,512)
   test('actual through void slab and curb clear %.2f %.2f'%[x,z],up(x,z,2|4|8|16|32|64|128|256).is_empty())
   test('actual two solid pane faces at intended incline %.2f %.2f'%[x,z],yis(low,plane(z)+.020) and yis(high,plane(z)+.028))
   if not low.is_empty() and not high.is_empty():thick.append((high.position.y-low.position.y)*1000.)
   test('actual installed static glazing surface closes same opening %.2f %.2f'%[x,z],yis(down(x,z,1),plane(z)+.028,.00065) and not up(x,z,1).is_empty())
  for x in [1.357,1.958,2.041,2.642]:
   var glass_under=up(x,z,512);var seat=down(x,z,1024)
   test('genuine 4 perimeter glazing seat edges touch real pane underside %.3f %.2f'%[x,z],yis(glass_under,plane(z)+.020) and yis(seat,plane(z)+.020))
   if not glass_under.is_empty()and not seat.is_empty():seat_gaps.append(absf(glass_under.position.y-seat.position.y)*1000.)
  for x in [1.18,2.82]:
   for pair in [[8,32],[16,64]]:
    var cast=down(x,z,pair[0]);var capbottom=up(x,z,pair[1]);var cp=down(x,z,pair[1])
    test('actual cast curb cap base and cover closed profile %.2f %.2f %d'%[x,z,pair[0]],yis(cast,plane(z)) and yis(capbottom,plane(z)) and yis(cp,plane(z)+.008))
    if not cast.is_empty() and not capbottom.is_empty():capgap.append(absf(cast.position.y-capbottom.position.y)*1000.)
  for x in [1.30,2.0,2.70]:
   test('real frame top physically raised above glass and installed surface %.2f %.2f'%[x,z],yis(down(x,z,128),plane(z)+.042,.0006) and yis(down(x,z,256),plane(z)+.042,.0006) and yis(down(x,z,1),plane(z)+.042,.00065))
 for d in [.16,.51,1.08,1.45,2.07,2.55,3.14,3.79]:
  test('exact x4 seam modules original Kirkstead base, visual roof and static layer %.2f'%d,yis(down(3.997,d,4),0.) and yis(down(4.003,d,2048),0.) and yis(up(3.997,d,2),-.16) and yis(up(4.003,d,4096),-.16) and yis(down(3.997,d,1),0.) and yis(down(4.003,d,1),0.) and down(4.003,d,4).is_empty())
  # North receiver has actual raised pavers at central run; roof datum fixed at y=0 underneath, independent deliberate paver surface.
  test('exact z4 seam actual covering base and support %.2f'%d,yis(down(d,3.997,4),0.) and yis(down(d,4.003,8192),.004 if absf(d-1.)<.055 and d<1. or absf(d-2.)<.055 and d<2. or absf(d-3.)<.055 and d<3. else 0.,.0006) and yis(up(d,4.003,16384),-.16))
 test('both actual prior geometry nodes keep original scene paths and placements',e.scene_file_path.contains('A-ROOF-003')and n.scene_file_path.contains('A-ROOF-003') and e.position==Vector3(4,0,0) and n.position==Vector3(0,0,4))
 var rct={'asset':'A-ROOF-004 Bexley','engine':Engine.get_version_info().string,'checks':checks,'failed':bad,'metrics':{'visible_triangles':t,'indexed_geometry':count,'native_vertical_glass_thickness_mm':[thick.min(),thick.max()],'actual_gasket_underside_max_gap_mm':seat_gaps.max(),'actual_curb_cap_contact_max_gap_mm':capgap.max()},'scope':'Actual isolated Godot meshes, real structural through aperture and separate visible solid glass, nominal non-enterable static collision. Source holder only; no player gameplay, native graphics or installation engineering.'};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(rct,'  ')+'\n');f.close();print('BEXLEY_NATIVE ',checks.size()-bad.size(),'/',checks.size(),' ',bad,' ',rct.metrics);quit(0 if bad.is_empty() else 6)
