extends SceneTree
var out:=OS.get_environment('OCULUS_OUT')
var checks:Array=[];var errs:Array=[];var descs:Array=[]
func _init():call_deferred("run")
func test(n:String,r:bool,o:Variant=null):
 checks.append({'name':n,'pass':r,'observed':o});if not r:errs.append(n)
func yhit(x:float,z:float,layer:=1,reverse:=false)->Dictionary:
 var a=Vector3(x,-.7,z);var b=Vector3(x,.7,z);var p=PhysicsRayQueryParameters3D.create(b,a,layer) if reverse else PhysicsRayQueryParameters3D.create(a,b,layer);return root.world_3d.direct_space_state.intersect_ray(p)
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
 var scene=load('res://PF_URB_MerrinThreeBayJoin_002.tscn')
 if not scene:push_error('Lost actual receiving fixture');quit(3);return
 var team=scene.instantiate();root.add_child(team);var b:Node3D=team.get_node('Middle');var east:Node3D=team.get_node('East');var north:Node3D=team.get_node('North')
 var block=StaticBody3D.new();block.collision_layer=8;block.collision_mask=0;var col=CollisionShape3D.new();var box=BoxShape3D.new();box.size=Vector3(4,.16,4);col.shape=box;block.add_child(col);block.position=Vector3(2,.08,2);root.add_child(block)
 for j in 5:await physics_frame
 test('original native id, actual socket and independent three-bay assembly',b.get_meta('asset_id')=='A-CEILING-002' and b.get_node('ActualRoundMountDatum').position.distance_to(Vector3(2,0,2))<.000001 and is_equal_approx(b.get_node('ActualRoundMountDatum').get_meta('clear_diameter_m'),.116) and east.position.x==4. and north.position.z==4.)
 for t in ['Near','Far']:
  for n in b.get_node(t).get_children():
   capture(n,t+'-'+n.name);test(t+' 14m tier '+n.name,is_equal_approx(n.visibility_range_end if t=='Near' else n.visibility_range_begin,14.))
 var hole=0;var wrong=0;var ring=0;var wrongdatum=0;var ring_y=[];var core=0
 for j in 48:
  var a=TAU*j/48+.011;var h=Vector2(cos(a),sin(a))
  for r in [.009,.03,.048,.052,.0563,.0574]:
   var p=Vector2(2,2)+r*h
   if not yhit(p.x,p.y) and not yhit(p.x,p.y,1,true):hole+=1
   if yhit(p.x,p.y,8) and yhit(p.x,p.y,8,true):wrong+=1
  for r in [.061,.063,.066,.069,.072]:
   var p=Vector2(2,2)+r*h;var hit=yhit(p.x,p.y)
   if hit and absf(hit.position.y)<.00007 and hit.normal.y<-.9999:ring+=1;ring_y.append(float(hit.position.y)*1000)
  var c=Vector2(2,2)+.082*h;var up=yhit(c.x,c.y,1,true)
  if up and absf(up.position.y-.16)<.00007:core+=1
 for j in 24:
  var a=TAU*j/24;var p=Vector2(2.071,2)+.010*Vector2(cos(a),sin(a));if yhit(p.x,p.y):wrongdatum+=1
 test('through bore open for all 288 axial pairs from room and plenum',hole==288,hole);test('independent solid-coupon negative blocks same 288',wrong==288,wrong);test('actual 240 bearing contacts on single y=0 plane',ring==240,[ring,ring_y.min() if ring_y.size()>0 else null,ring_y.max() if ring_y.size()>0 else null]);test('48 top structural returns at 160mm',core==48,core);test('71mm erroneous socket aim is not the bore',wrongdatum==24,wrongdatum)
 var xe=0;var zn=0;var top=0
 for j in range(1,40):
  var v:float=.1*j
  for dx in [-.009,-.002,.002,.009]:
   var x=yhit(4+dx,v);var z=yhit(v,4+dx)
   if x and absf(x.position.y)<.00007:xe+=1
   if z and absf(z.position.y)<.00007:zn+=1
   var xx=yhit(4+dx,v,1,true);var zz=yhit(v,4+dx,1,true)
   if xx and zz and absf(xx.position.y-.16)<.00007 and absf(zz.position.y-.16)<.00007:top+=2
 test('two perpendicular 4m native seams close from below',xe==156 and zn==156,[xe,zn]);test('both edges meet at same 160mm top elevation',top==312,top)
 east.position.x+=.06;north.position.z+=.06
 for s in 3:await physics_frame
 var g1=0;var g2=0
 for j in range(1,40):
  if not yhit(4.03,.1*j):g1+=1
  if not yhit(.1*j,4.03):g2+=1
 test('deliberate 60mm misplaced two neighbor sockets fail',g1==39 and g2==39,[g1,g2])
 var js={'asset':'A-CEILING-002','scope':'Actual detached three 4m native bays; original unoccupied open ceiling. Collider is an overhead approximation off the mount ring (≤4.5 mm visual step), not a light. Aliased hardware fit and GPU/native graphical work are separate.','engine':Engine.get_version_info().string,'pass':errs.is_empty(),'checks':checks.size(),'failed':errs,'parts':descs,'assertions':checks}
 var f=FileAccess.open(out+'/actual-native-service-ceiling.json',FileAccess.WRITE);f.store_string(JSON.stringify(js,'  ')+'\n');f.close();print('OCULUS_NATIVE ',checks.size(),' failed ',errs);quit(0 if errs.is_empty() else 4)
