extends SceneTree
const P="res://assets/map001/architecture/A-WALL-006/"
var out:=OS.get_environment('RIBBON_OUT')
var checks:Array=[];var errs:Array=[];var descs:Array=[];var raysets={}
func _init():call_deferred("run")
func test(n:String,r:bool,o:Variant=null):
 checks.append({'name':n,'pass':r,'observed':o});if not r:errs.append(n)
func ray(a:Vector3,b:Vector3,layer:=1)->Dictionary:
 var p:=PhysicsRayQueryParameters3D.create(a,b,layer);return root.world_3d.direct_space_state.intersect_ray(p)
func zray(x:float,y:float,l:=1,side:=false)->float:
 var a=Vector3(x,y,1.);var b=Vector3(x,y,-.8);var hit=ray(b,a,l) if side else ray(a,b,l)
 return hit.position.z if hit else -99.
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
func test_mate(j1:Node3D,j2:Node3D):
 var hits=0;var blocked=0;var data=[]
 for i in range(1,40):
  var y=i*.1
  for dx in [-.008,-.002,.002,.008]:
   var z=zray(4+dx,y);if absf(z-.25)<.0001:hits+=1
 test('actual joined 4m modular end full front',hits==156,hits)
 j2.position.x+=.06
 for s in 3:await physics_frame
 for i in range(1,40):
  if zray(4.03,i*.1)<-1:blocked+=1
 test('60mm wrongly placed neighbor exposes missing mate',blocked==39,blocked)
 j2.position.x-=.06
 for s in 3:await physics_frame
func run():
 var pack=load('res://PF_URB_JoinedWorkshopFrontages_006.tscn')
 if not pack:push_error('original assembled fixture unavailable');quit(2);return
 var team=pack.instantiate();root.add_child(team);var b=team.get_node('BayOne');var b2=team.get_node('BayTwo')
 var wrong=StaticBody3D.new();wrong.collision_layer=8;wrong.collision_mask=0;var shape=BoxShape3D.new();shape.size=Vector3(3.38,1.18,.019);var cc=CollisionShape3D.new();cc.shape=shape;wrong.add_child(cc);wrong.position=Vector3(2,1.95,.192);root.add_child(wrong)
 for s in 5:await physics_frame
 test('asset is distinct',b.get_meta('asset_id')=='A-WALL-006')
 for tag in ['Near','Far']:
  for n in b.get_node(tag).get_children():
   capture(n,tag+'-'+n.name)
   test(tag+' '+n.name+' 13m display decision',is_equal_approx(n.visibility_range_end if tag=='Near' else n.visibility_range_begin,13.0))
 capture(b.get_node('ContinuousBedJoints'),'Both-BedJoints')
 for pane in b.get_node('Glazing').get_children():
  var mesh=pane.get_node('ActualLaminatedSheet');capture(mesh,'Both-Pane-'+pane.name)
  test('glass '+pane.name+' native alpha and independent collider',mesh.material_override.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and mesh.material_override.albedo_color.a>.1 and mesh.material_override.albedo_color.a<.25 and pane is StaticBody3D and pane.get_node('IntactGlassContact').shape!=null)
 var wall_side=0
 for x in [.08,.19,.231,3.759,3.89,3.95]:
  for y in [.16,.96,1.72,2.17,2.98,3.86]:
   if absf(zray(x,y)-.25)<.0001 and absf(zray(x,y,1,true))<.0001:wall_side+=1
 test('solid masonry actual street and inner faces',wall_side==36,wall_side)
 var each=[['Left',.52,.68,.94],['Wide',1.45,2.05,2.65],['Right',2.98,3.21,3.49]]
 var total=0;var thickness=[];var removals=0;var retained=0;var falseblocked=0
 for info in each:
  var node=b.get_node('Glazing/'+info[0]);var ok=0
  for xi in range(1,4):
   for y in [1.55,1.75,1.94,2.18,2.42]:
    var x:float=info[xi];var fr=zray(x,y);var bk=zray(x,y,1,true)
    if absf(fr-.135)<.00009 and absf(bk-.128)<.00009:ok+=1;thickness.append((fr-bk)*1000)
  total+=ok
  # Remove ONLY optical static shape of this pane in the diagnostic. No destruction gameplay.
  node.collision_layer=0
  for s in 3:await physics_frame
  for xi in range(1,4):
   for y in [1.55,1.75,1.94,2.18,2.42]:
    if zray(info[xi],y)<-1.:removals+=1
    if zray(info[xi],y,8)>0.18:falseblocked+=1
  for other in each:
   if other[0]==info[0]:continue
   for y in [1.61,1.91,2.32]:
    if absf(zray(other[2],y)-.135)<.00009:retained+=1
  node.collision_layer=1
  for s in 2:await physics_frame
 test('three panes cut in real through-wall',total==45,{'front_back_rays':total*2,'mm_range':[thickness.min(),thickness.max()] if not thickness.is_empty() else []});test('individual removed pane leaves actual unobstructed aperture',removals==45,removals);test('other two sheets retain their contact',retained==18,retained);test('intentionally filled aperture detected',falseblocked==45,falseblocked)
 var mullions=0
 for x in [1.128,2.827]:
  for y in [1.52,1.77,2.04,2.32]:
   if absf(zray(x,y)-.1425)<.00009:mullions+=1
 test('independent physical mullions still block',mullions==8,mullions)
 var slope=0;var drop=[]
 for x in [.37,.78,1.57,1.93,2.89,3.11,3.56]:
  var hi=ray(Vector3(x,1.7,.157),Vector3(x,1.1,.157));var low=ray(Vector3(x,1.7,.313),Vector3(x,1.1,.313));
  if hi and low:var d=(hi.position.y-low.position.y)*1000;drop.append(d);if d>13. and d<24.:slope+=1
 test('three actual seated sloped sill pieces under glazing',slope==7,drop)
 await test_mate(b,b2)
 var q={'asset':'A-WALL-006','scope':'Two detached 4m-by-4m original Godot 4.8 bays. Actual preview data, references, 3 independently removable diagnostic glass contact shapes. Not networked destruction, renderer performance or GPU optics.','engine':Engine.get_version_info().string,'pass':errs.is_empty(),'checks':checks.size(),'failed':errs,'parts':descs,'assertions':checks}
 var f=FileAccess.open(out+'/actual-native-frontage.json',FileAccess.WRITE);f.store_string(JSON.stringify(q,'  ')+'\n');f.close();print('RIBBON_NATIVE ',checks.size(),' failed ',errs);quit(0 if errs.is_empty() else 4)
