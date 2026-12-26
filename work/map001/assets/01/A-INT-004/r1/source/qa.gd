extends SceneTree
var results:Dictionary={}
var failures:Array=[]
var out:=OS.get_environment('NICHE_OUT')
var rows:Array=[]
var probes:Array=[]
const PP='res://assets/map001/architecture/'
func _init(): call_deferred('run')
func test(label:String, actual:bool, detail:Variant=true):
 results[label]={'pass':actual,'detail':detail}
 if not actual: failures.append(label)
func ray(x:float,y:float,layer:int,flip:=false)->Dictionary:
 var a:=Vector3(x,y,1.);var b:=Vector3(x,y,-.7)
 if flip: var c=a;a=b;b=c
 var q=PhysicsRayQueryParameters3D.create(a,b,layer)
 return root.world_3d.direct_space_state.intersect_ray(q)
func zs(x:float,y:float,l:int)->float:
 var q=ray(x,y,l)
 return q.position.z if not q.is_empty() else -99.
func body_for(mesh:Mesh,l:int)->StaticBody3D:
 var s:=StaticBody3D.new();s.collision_layer=l;s.collision_mask=0;var c:=CollisionShape3D.new();c.shape=mesh.create_trimesh_shape();s.add_child(c);root.add_child(s);return s
func instance(path:String, x:float):
 var sc=load(PP+path);if sc==null: return null
 var n=sc.instantiate();n.position.x=x;root.add_child(n);return n
func capture(node:MeshInstance3D,key:String,report:=true)->void:
 var mesh=node.mesh;var arr=mesh.surface_get_arrays(0);var ps:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=arr[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var ts:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT];var ids:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
 if ids.is_empty():
  for i in ps.size():ids.append(i)
 var uv2:Variant=arr[Mesh.ARRAY_TEX_UV2];var hn=uv2!=null and uv2.size()==ps.size()
 var p=[];var n=[];var u=[];var bad=0;var low=1.;var up=0.;var zmin=Vector2(2,2);var zmax=Vector2(-1,-1)
 for i in ps.size():
  var pp=node.global_transform*ps[i];var nn=(node.global_transform.basis*ns[i]).normalized()
  p.append([pp.x,pp.y,pp.z]);n.append([nn.x,nn.y,nn.z]);u.append([uv[i].x,uv[i].y])
  if not pp.is_finite() or not ns[i].is_finite() or absf(ns[i].length()-1.)>.002 or not uv[i].is_finite():bad+=1
  if ts.size()==4*ps.size():
   var tan=Vector3(ts[i*4],ts[i*4+1],ts[i*4+2]);if not tan.is_finite() or absf(tan.length()-1.)>.035:bad+=1
  if hn:zmin=zmin.min(uv2[i]);zmax=zmax.max(uv2[i])
 for j in range(0,ids.size(),3):
  var a=ids[j];var b=ids[j+1];var c=ids[j+2];var cr:Vector3=(ps[c]-ps[a]).cross(ps[b]-ps[a])
  if cr.length_squared()<.000000000000001:bad+=1;continue
  cr=cr.normalized();var worst=minf(cr.dot(ns[a]),minf(cr.dot(ns[b]),cr.dot(ns[c])));low=minf(low,worst)
 var m=node.material_override
 var desc={'name':key,'vertices':ps.size(),'triangles':ids.size()/3,'minimum_normal_alignment':low,'invalid':bad,'has_UV2':hn,'uv2_min':str(zmin),'uv2_max':str(zmax),'material':m.resource_path if m else 'unset'}
 rows.append(desc)
 var ff=FileAccess.open(out+'/'+key+'.geometry.json',FileAccess.WRITE);ff.store_string(JSON.stringify({'vertices':p,'normals':n,'uv':u,'indices':Array(ids),'material':desc.material})+'\n');ff.close()
 if report:
  test(key+'.finite',bad==0,desc);test(key+'.correct-fronts',low>.88,low)
  test(key+'.tangents',ts.size()==ps.size()*4)
  test(key+'.unique-lightmap-channel',hn and zmin.x>=-.001 and zmin.y>=-.001 and zmax.x<=1.001 and zmax.y<=1.001,desc)
  test(key+'.scan-reference',m and m.resource_path=='res://MAT_URB_Plaster_Painted_001.tres')
func run():
 var asset=instance('A-INT-004/PF_URB_ArchedExhibitionNiche_004.tscn',0)
 var left=instance('A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn',-2)
 var right=instance('A-CORNER-002/PF_URB_Rounded_Interior_Return_002.tscn',2)
 if not asset or not left or not right:push_error('Cannot load genuine target or its two original receivers');quit(3);return
 var near:MeshInstance3D=asset.get_node('NearPlaster');var far:MeshInstance3D=asset.get_node('FarPlaster')
 test('asset ID',asset.get_meta('asset_id')=='A-INT-004')
 test('LOD exclusive boundaries',near.visibility_range_end==far.visibility_range_begin and is_equal_approx(near.visibility_range_end,10.))
 var toward=body_for(near.mesh,2);var away=body_for(far.mesh,4)
 var flat=StaticBody3D.new();flat.collision_layer=8;flat.collision_mask=0;var shape=CollisionShape3D.new();var box=BoxShape3D.new();box.size=Vector3(2.,3.,.015);shape.shape=box;flat.add_child(shape);flat.position=Vector3(1,1.5,.1425);root.add_child(flat)
 for i in 4:await physics_frame
 capture(near,'Niche-Near');capture(far,'Niche-Far')
 for child in left.get_node('Near').get_children():
  if child is MeshInstance3D: capture(child,'Receiver-West-'+child.name,false)
 for child in right.get_node('Near').get_children():
  if child is MeshInstance3D: capture(child,'Receiver-East-'+child.name,false)
 # Closed recess: front/bed/back depths measured on original physics + actual imported
 # Near/Far triangles, with a wrong fully flat panel passing scale yet failing the depth detector.
 for l in [1,2,4,8]:
  var front=[];var bed=[];var back=[];var inside=[];var rerr=0.;var apex=[]
  for x in [.10,.25,.40,1.60,1.75,1.92]:
   for y in [.25,.86,1.38,1.80,2.15,2.88]:front.append(zs(x,y,l))
  for x in [.65,.82,1.,1.18,1.35]:
   for y in [.94,1.19,1.56,1.80]:bed.append(zs(x,y,l))
  for x in [.10,.54,.84,1.0,1.42,1.88]:
   for y in [.44,1.32,2.6]:var h=ray(x,y,l,true);back.append(h.position.z if h else -99.)
  for y in [2.13,2.16,2.25,2.31]:apex.append(zs(1.,y,l))
  var depth=float(front.min())-float(bed.max());var recognized=depth>.100 and depth<.110
  probes.append({'layer':l,'front_samples':front.size(),'front_range':[front.min(),front.max()],'seat_samples':bed.size(),'bed_range':[bed.min(),bed.max()],'rear_samples':back.size(),'rear_range':[back.min(),back.max()],'depth_m':depth,'apex':apex})
  if l!=8:
   test('continuous face %d'%l,absf(front.min()-.15)<.00015 and absf(front.max()-.15)<.00015)
   test('106 mm physical dish %d'%l,recognized,depth)
   test('closed bed %d'%l,absf(bed.min()-.044)<.0002 and absf(bed.max()-.044)<.0002)
   test('actual rear skin %d'%l,absf(back.min())<.00015 and absf(back.max())<.00015)
   test('arched crown %d'%l,apex[0]<.05 and apex[1]<.053 and apex[2]>.1499 and apex[3]>.1499,apex)
  else:test('matched flat panel rejected',not recognized and absf(depth)<.0002,depth)
 # Across both real mating surfaces, positive and negative/shift case.
 var hits=0;var gaps=0;var maxerr=0.;var heights=[.06,.12,.39,.71,.91,1.17,1.41,1.73,1.92,2.16,2.41,2.67,2.93]
 for edge in [0.,2.]:
  for y in heights:
   for dx in [-.012,-.003,.003,.012]:
    var z=zs(edge+dx,y,1);if absf(z-.15)<.00025:hits+=1
    maxerr=maxf(maxerr,absf(z-.15))
 test('joined original alcove, new bay and original rounded return',hits==104,{'hits':hits,'total':104,'peak_error_m':maxerr})
 right.position.x+=.07
 for i in 3:await physics_frame
 for y in heights:if ray(2.035,y,1).is_empty():gaps+=1
 test('misplaced 70 mm mate leaves detectable gap',gaps==13,gaps)
 right.position.x-=.07
 var vv={'id':'A-INT-004','engine':Engine.get_version_info().string,'method':'Godot 4.8 GL Compatibility HEADLESS CPU mesh/physics/texture handle checks in new project, not native color or target performance.','checks':results.size(),'failures':failures,'geometry':rows,'source_and_collider_probes':probes,'assertions':results}
 var f=FileAccess.open(out+'/native-qa.json',FileAccess.WRITE);f.store_string(JSON.stringify(vv,'  ')+'\n');f.close()
 print('NICHE_NATIVE ',results.size(),' checks; failed ',failures);quit(0 if failures.is_empty() else 7)
