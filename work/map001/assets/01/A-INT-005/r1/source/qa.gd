extends SceneTree
const PIVOT=Vector3(1.2445,1.008,.262)
var out:=OS.get_environment('CABINET_OUT')
var checks:Array=[];var errs:Array=[];var descs:Array=[]
func _init():call_deferred("run")
func test(n:String,r:bool,o:Variant=null):
 checks.append({'name':n,'pass':r,'observed':o});if not r:errs.append(n)
func ray(a:Vector3,b:Vector3,layer:=1)->Dictionary:
 var p:=PhysicsRayQueryParameters3D.create(a,b,layer);return root.world_3d.direct_space_state.intersect_ray(p)
func zr(x:float,y:float,l:=1,back:=false)->float:
 var a=Vector3(x,y,1.8);var b=Vector3(x,y,-.75);var h=ray(b,a,l) if back else ray(a,b,l)
 return h.position.z if h else -99.
func capture(n:MeshInstance3D,namex:String):
 var mesh=n.mesh;var surf=mesh.surface_get_arrays(0);var p:PackedVector3Array=surf[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=surf[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=surf[Mesh.ARRAY_TEX_UV];var tg:PackedFloat32Array=surf[Mesh.ARRAY_TANGENT];var ids:PackedInt32Array=surf[Mesh.ARRAY_INDEX]
 if ids.is_empty():for m in p.size():ids.append(m)
 var uv2=surf[Mesh.ARRAY_TEX_UV2];var h2=uv2!=null and uv2.size()==p.size();var lo=Vector2(2,2);var hi=Vector2(-1,-1)
 var pp=[];var ns=[];var us=[];var invalid=0;var mu=1.;var g_min=1.;var baduv=0;var minuv=1.;var bbox=AABB(p[0],Vector3.ZERO)
 for i in p.size():
  var pos=n.global_transform*p[i];var no=(n.global_transform.basis*nn[i]).normalized();bbox=bbox.expand(p[i])
  if not p[i].is_finite() or not nn[i].is_finite() or not uv[i].is_finite() or absf(nn[i].length()-1.)>.006:invalid+=1
  pp.append([pos.x,pos.y,pos.z]);ns.append([no.x,no.y,no.z]);us.append([uv[i].x,uv[i].y])
  if h2:lo=lo.min(uv2[i]);hi=hi.max(uv2[i])
 for j in range(0,ids.size(),3):
  var a=ids[j];var b=ids[j+1];var c=ids[j+2];var cr=(p[c]-p[a]).cross(p[b]-p[a]);var du=(uv[b]-uv[a]).cross(uv[c]-uv[a]);minuv=minf(minuv,absf(du))
  if absf(du)<1.e-12: baduv+=1
  var clen=cr.length();g_min=minf(g_min,clen);if clen<=1.e-10:invalid+=1;continue
  cr=cr.normalized();mu=minf(mu,minf(cr.dot(nn[a]),minf(cr.dot(nn[b]),cr.dot(nn[c]))))
 var m=n.material_override;var q={'mesh':namex,'triangles':ids.size()/3,'vertices':p.size(),'invalid':invalid,'UV0_collapsed':baduv,'UV0_min_uv2':minuv,'UV2_exists':h2,'UV2_box':[str(lo),str(hi)],'tangent_floats':tg.size(),'min_face_alignment':mu,'material':m.resource_path if m else 'missing','AABB':str(bbox)}
 descs.append(q);test(namex+' actual arrays/material',invalid==0 and baduv==0 and mu>.94 and tg.size()==4*p.size() and m!=null,q);test(namex+' lightmap atlas',h2 and lo.x>=-.001 and lo.y>=-.001 and hi.x<=1.001 and hi.y<=1.001,str(lo)+' .. '+str(hi))
 var f=FileAccess.open(out+'/'+namex+'.geometry.json',FileAccess.WRITE);f.store_string(JSON.stringify({'vertices':pp,'normals':ns,'uv':us,'indices':Array(ids),'material':q.material})+'\n');f.close()
func run():
 var pack=load('res://PF_URB_ClosedAndOpenServiceWall_005.tscn')
 if not pack:push_error('Missing original fixture');quit(3);return
 var team=pack.instantiate();root.add_child(team);var b:Node3D=team.get_node('ClosedBay');var op:Node3D=team.get_node('OpenBay');var pv:Node3D=b.get_node('DoorHingePivot');var opv:Node3D=op.get_node('DoorHingePivot')
 var wrong=StaticBody3D.new();wrong.collision_layer=8;wrong.collision_mask=0;var sh=BoxShape3D.new();sh.size=Vector3(1.02,1.31,.009);var co=CollisionShape3D.new();co.shape=sh;wrong.add_child(co);wrong.position=Vector3(5.78,1.68,.253);root.add_child(wrong)
 for _i in 5:await physics_frame
 test('correct native ID/pivot/fixture pose',b.get_meta('asset_id')=='A-INT-005' and pv.position.distance_to(PIVOT)<.000001 and absf(opv.rotation_degrees.y+72)<.0001,[str(pv.position),opv.rotation_degrees.y])
 for tag in ['Near','Far']:
  for n in b.get_node(tag).get_children():capture(n,tag+'-Fixed-'+n.name);test(tag+' fixed 12m '+n.name,is_equal_approx(n.visibility_range_end if tag=='Near' else n.visibility_range_begin,12.))
  for n in pv.get_node(tag).get_children():capture(n,tag+'-Door-'+n.name);test(tag+' hung 12m '+n.name,is_equal_approx(n.visibility_range_end if tag=='Near' else n.visibility_range_begin,12.))
 capture(pv.get_node('TwoRearHatStiffeners'),'Both-Door-TwoRearHatStiffeners')
 for n in opv.get_node('Near').get_children():capture(n,'Open-Door-'+n.name)
 capture(opv.get_node('TwoRearHatStiffeners'),'Open-Door-TwoRearHatStiffeners')
 var mat=b.get_node('Near/ServiceJournalPins').material_override
 test('shared three exact enamel maps; coated exterior is not bare metal',mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.metallic==0. and mat.normal_scale<.12,[str(mat.albedo_texture.get_size()),str(mat.roughness_texture.get_size()),str(mat.normal_texture.get_size())])
 var bf:StaticBody3D=pv.get_node('IndependentDoorContact');var of:StaticBody3D=opv.get_node('IndependentDoorContact');var shell:StaticBody3D=b.get_node('StructuralContact')
 test('both shipped physical contacts on project static layer',bf.collision_layer==1 and of.collision_layer==1 and shell.collision_layer==1)
 var rear=0;var front=0;var bay=0;var notfalse=0;var cavity=[]
 for x in [1.68,1.82,1.98,2.04,2.11,2.235]:
  for y in [1.12,1.32,1.58,1.84,2.02,2.22]:
   if absf(zr(x,y)-.2528)<.00013:front+=1
   var bck=zr(4+x,y)
   if absf(bck-.066)<.00013:bay+=1;cavity.append((zr(x,y)-bck)*1000.)
   if zr(4+x,y,8)>.25:notfalse+=1
   if absf(zr(x,y,1,true))<.00010:rear+=1
 test('closed cover actually seated 36 native rays',front==36,front);test('only open neighbor exposes 186.8mm physical depth at 36 positions',bay==36,{'n':bay,'depth_mm':[cavity.min(),cavity.max()] if not cavity.is_empty() else []});test('blind wall remains solid on reverse',rear==36,rear);test('full-box opaque false case blocks true recess',notfalse==36,notfalse)
 var hold=0
 for x in [2.160,2.166,2.172,2.185]:
  for y in [1.644,1.660,1.677,1.693]:
   if absf(zr(x,y)-.2267)<.00013:hold+=1
 test('closed door has an actual 26.1mm pickup recess, not painted handle',hold==16,hold)
 bf.collision_layer=2;of.collision_layer=2
 for s in 3:await physics_frame
 var gr=0;var le=0
 for x in [1.68,1.85,2.04,2.22]:
  for y in [1.14,1.45,1.75,2.00,2.18]:
   if absf(zr(x,y)-.066)<.00013:le+=1
   if absf(zr(x,y,2)-.2528)<.00013:gr+=1
 test('removing only leaf layer leaves the physically fitted liner',le==20 and gr==20,[le,gr])
 var hits=0;var misses=0;var ss=[]
 for ang in [0.,-3.,-12.,-25.,-48.,-72.]:
  pv.rotation.y=deg_to_rad(ang)
  for s in 3:await physics_frame
  var no=pv.global_basis*Vector3.BACK
  var count=0
  for x in [1.45,1.63,1.98,2.24]:
   for y in [1.22,1.77,2.12]:
    var p=pv.to_global(Vector3(x,y,.2528)-PIVOT);var h=ray(p+no*.04,p-no*.015,2)
    if h and h.collider==bf and h.position.distance_to(p)<.00016:count+=1;hits+=1
  ss.append([ang,count])
 test('saved visual leaf and physical contacts follow six actual static poses',hits==72,ss)
 # Deliberate inward pose puts the working face behind the lining; inverted swing is rejected.
 pv.rotation.y=deg_to_rad(72.)
 var w=pv.to_global(Vector3(1.98,1.77,.2528)-PIVOT)
 test('wrong-sign pose breaches the backing; physical control is not accepted',w.z<.0,str(w))
 pv.rotation.y=0.;bf.collision_layer=1;of.collision_layer=1
 for s in 3:await physics_frame
 var hits_join=0;var misses_join=0
 for j in range(1,40):
  for dx in [-.008,-.002,.002,.008]:
   if absf(zr(4+dx,j*.1)-.25)<.00013:hits_join+=1
 op.position.x+=.06
 for s in 3:await physics_frame
 for j in range(1,40):
  if zr(4.03,j*.1)<-1:misses_join+=1
 test('actual x4 meter front alignment',hits_join==156,hits_join);test('deliberate 60mm gap catches all wall heights',misses_join==39,misses_join)
 var v={'asset':'A-INT-005','scope':'Original static architecture only. Two assembled modules, native closed/open geometry and six diagnostic poses. No interactive mechanism, gameplay, wiring/contents, graphical or performance claim.','engine':Engine.get_version_info().string,'pass':errs.is_empty(),'checks':checks.size(),'failed':errs,'parts':descs,'assertions':checks}
 var f=FileAccess.open(out+'/actual-native-cabinet-partition.json',FileAccess.WRITE);f.store_string(JSON.stringify(v,'  ')+'\n');f.close();print('CABINET_NATIVE ',checks.size(),' failed ',errs);quit(0 if errs.is_empty() else 4)
