extends SceneTree
const FRAME=preload("res://assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn")
var bad:=PackedStringArray();var results={};var out:=OS.get_environment("FRAME_OUT")
func check(v:bool,n:String)->void:if not v:bad.append(n)
func _initialize()->void:call_deferred("run")
func graph(m:Mesh,name:String)->Dictionary:
 var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX];var ts=a[Mesh.ARRAY_TANGENT];var edges={}
 var deg:=0;var wrong:=0;var uvbad:=0;var nworst:=1.;var positions=[];var norms=[];var tx=[]
 for j in range(v.size()):
  var u:=v[j];var nn:=n[j];positions.append([u.x,u.y,u.z]);norms.append([nn.x,nn.y,nn.z]);tx.append([uv[j].x,uv[j].y])
 for j in range(0,ids.size(),3):
  var ia:=ids[j];var ib:=ids[j+1];var ic:=ids[j+2];var cr:Vector3=(v[ic]-v[ia]).cross(v[ib]-v[ia]);var metric:float=cr.normalized().dot((n[ia]+n[ib]+n[ic]).normalized())
  nworst=minf(nworst,metric)
  if cr.length()<1.e-10:deg+=1
  if metric<.55:wrong+=1
  if absf((uv[ib]-uv[ia]).cross(uv[ic]-uv[ia]))<1.e-10:uvbad+=1
  for ee in [[ia,ib],[ib,ic],[ic,ia]]:
   var a0:=Vector3i((v[ee[0]]*1.e6).round());var b0:=Vector3i((v[ee[1]]*1.e6).round());var kk=str(a0)+'|'+str(b0) if a0<b0 else str(b0)+'|'+str(a0);edges[kk]=edges.get(kk,0)+1
 var inv:=0;var bound:=0
 for k in edges:
  if edges[k]==1:bound+=1
  elif edges[k]!=2:inv+=1
 var f=FileAccess.open(out+'/'+name+'.readback.json',FileAccess.WRITE);f.store_string(JSON.stringify({'p':positions,'n':norms,'uv':tx,'idx':Array(ids)}));f.close()
 var bb=m.get_aabb();return {'triangles':ids.size()/3,'vertices':v.size(),'surfaces':m.get_surface_count(),'bounds_min':[bb.position.x,bb.position.y,bb.position.z],'bounds_max':[bb.end.x,bb.end.y,bb.end.z],'degenerate':deg,'normals_wrong':wrong,'worst_normals_dot':nworst,'uv_collapsed':uvbad,'unpaired':bound,'nonmanifold':inv,'tangent_count':ts.size()/4}
func seam(m:Mesh,which:bool,offset:Vector3)->Dictionary:
 var d={};var a=m.surface_get_arrays(0)
 for p0 in a[Mesh.ARRAY_VERTEX]:
  var p:Vector3=p0;var inplane:float=p.y+(1.248-p.x if which else p.x)-2.224
  if absf(inplane)<.000003:d[str(Vector3i(((p+offset)*1.e5).round()))]=1
 return d
func shared(aa:Dictionary,bb:Dictionary)->int:
 var n:=0;for k in aa:if bb.has(k):n+=1
 return n
func seat(s:Mesh,z:float,offset:float)->float:
 var a=s.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var i:PackedInt32Array=a[Mesh.ARRAY_INDEX];var total:=0.
 for j in range(0,i.size(),3):
  var aa:=v[i[j]];var bb:=v[i[j+1]];var cc:=v[i[j+2]]
  if maxf(maxf(absf(aa.z+offset-z),absf(bb.z+offset-z)),absf(cc.z+offset-z))>.0000015:continue
  var cp:Vector3=(aa+bb+cc)/3.
  if cp.x<-.0001 or cp.x>1.2481 or cp.y>2.2241:total+=.5*(bb-aa).cross(cc-aa).length()
 return total
func extents(m:Mesh,y:float,z:float)->Vector2:
 # Intersect native triangles with two symmetric inward horizontal rays; keep furthest-left/right material edges.
 var ar=m.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var ii:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var left=-1.;var right=3.
 for t in range(0,ii.size(),3):
  var a:Vector3=v[ii[t]];var b:Vector3=v[ii[t+1]];var c:Vector3=v[ii[t+2]]
  var e:=Vector2(b.y-a.y,b.z-a.z);var f:=Vector2(c.y-a.y,c.z-a.z);var h:=Vector2(y-a.y,z-a.z);var det:=e.cross(f)
  if absf(det)<1.e-15:continue
  var s:=h.cross(f)/det;var u:=e.cross(h)/det
  if minf(s,u)>=-.000005 and s+u<=1.000005:
   var x:=a.x+s*(b.x-a.x)+u*(c.x-a.x)
   if x<.624:left=maxf(left,x)
   else:right=minf(right,x)
 return Vector2(left,right)
func capsule_hits(space:PhysicsDirectSpaceState3D,x:float)->int:
 var cap:=CapsuleShape3D.new();cap.radius=.30;cap.height=1.70
 var query:=PhysicsShapeQueryParameters3D.new();query.shape=cap;query.collision_mask=1;query.margin=0.;var hits:=0
 for i in range(47):
  query.transform=Transform3D(Basis(),Vector3(x,.856,-.40+.020*i))
  if not space.intersect_shape(query,1).is_empty():hits+=1
 return hits
func actual_sweep(x:float)->Dictionary:
 var ch:=CharacterBody3D.new();ch.collision_layer=0;ch.collision_mask=1;ch.safe_margin=.0004
 var so:=CollisionShape3D.new();var cap:=CapsuleShape3D.new();cap.radius=.30;cap.height=1.70;so.shape=cap;ch.add_child(so);ch.position=Vector3(x,.856,-.40);root.add_child(ch)
 await physics_frame
 var hit:=ch.move_and_collide(Vector3(0,0,.92),false,.0004)
 var result={'blocked':hit!=null,'travel_m':ch.position.z+.4,'collider_name':str(hit.get_collider().name) if hit else null}
 ch.free();return result
func overhead(space:PhysicsDirectSpaceState3D,y:float)->bool:
 var rq=PhysicsRayQueryParameters3D.create(Vector3(.624,y,-.26),Vector3(.624,y,.4),1)
 return not space.intersect_ray(rq).is_empty()
func run()->void:
 var ins:Node3D=FRAME.instantiate();root.add_child(ins);await process_frame
 for l in ['Near','Far']:
  var a:MeshInstance3D=ins.get_node(l+'/Frame');var p:MeshInstance3D=ins.get_node(l+'/Buffers')
  var m=a.mesh;var sta:StandardMaterial3D=a.material_override
  check(sta.albedo_texture and sta.normal_texture and sta.roughness_texture and sta.metallic==0 and is_equal_approx(sta.normal_scale,.125),l+" correct opaque coat and transfer scale")
  var q=graph(m,l+'Frame');var qp=graph(p.mesh,l+'Buffers');results[l]={'frame':q,'buffers':qp,'material':sta.resource_path}
  check(q.degenerate+q.normals_wrong+q.uv_collapsed+q.nonmanifold+q.unpaired==0,l+' closed actual folded material vs standalone planes')
  check(qp.degenerate+qp.normals_wrong+qp.uv_collapsed+qp.nonmanifold+qp.unpaired==0,l+' closed actual three buffers, including their wall-seated base caps')
  var cl:PackedVector2Array=m.centreline();var sec:PackedVector2Array=m.section();var err:=0.
  for i in range(cl.size()-1):
   var d:Vector2=(cl[i+1]-cl[i]).normalized();var norm:=Vector2(-d.y,d.x);var j:int=sec.size()-1-i
   err=maxf(err,absf(absf(norm.dot(sec[i]-sec[j]))-.0014))
  results[l].sheet_thickness_max_error_mm=err*1000;check(err<.000003,l+' 1.4mm physical gauge along each line segment')
  var ms:Array[Mesh]=[]
  for j in range(3):
   var mm:Mesh=m.duplicate();mm.show_piece=j;ms.append(mm)
  var jw={}
  for side in [false,true]:
   var j:int=2 if side else 0;var aa=seam(ms[j],side,Vector3.ZERO);var bb=seam(ms[1],side,Vector3.ZERO);var falseB=seam(ms[1],side,Vector3(.012,0,0));var hit=shared(aa,bb);var wrong=shared(aa,falseB)
   jw[str(j)]={'jamb':aa.size(),'head':bb.size(),'match':hit,'wrong_shift_12mm_match':wrong};check(aa.size()==bb.size() and hit==aa.size() and hit>40 and wrong==0,l+' 45 degree miter fit '+str(j))
  results[l].miter=jw
  var front:=seat(m,.15,0);var back:=seat(m,0.,0)
  var lose_front:=seat(m,.15,.005);var lose_back:=seat(m,0.,-.005)
  results[l].returned_skin_contact={'partition_front_mm2':1.e6*front,'partition_rear_mm2':1.e6*back,'forward_5mm_front_seat':lose_front,'backward_5mm_rear_seat':lose_back}
  check(front>.009 and back>.009 and lose_front==0 and lose_back==0,l+' both actual 150mm wall-face hem seats, rejected float')
  var a0:=extents(m,.82,.063);var a1:=extents(m,.82,.031)
  results[l].true_profile_clear_at_stop_m=a0.y-a0.x;results[l].clear_at_recess_m=a1.y-a1.x
  check(absf(a0.y-a0.x-1.2)<.00003 and a1.y-a1.x>1.231,l+' actual panel relief and unobstructed 1200 mm between real stop faces')
 check(results.Far.frame.triangles<results.Near.frame.triangles*.85 and results.Far.buffers.triangles<results.Near.buffers.triangles*.6,'two reduced native LODs')
 # Use the actual shipped detached three-solid partition receiver, not an unbounded laboratory void.
 ins.free()
 var mounted:PackedScene=load("res://assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Frame_150mm_Receiver_Test_002.tscn")
 var received:Node3D=mounted.instantiate();root.add_child(received)
 check(absf(received.get_node('TestPartition/Left').mesh.size.z-.15)<.00001 and absf(received.get_node('TestPartition/Head').global_position.y-received.get_node('TestPartition/Head').mesh.size.y*.5-2.224)<.00001,'actual intended 150mm partition test receiver and raw aperture')
 await physics_frame;await physics_frame;await physics_frame
 var sp:PhysicsDirectSpaceState3D=root.world_3d.direct_space_state;var pp={}
 for x in [.315,.330,.624,.918,.933]:pp[str(x)]=capsule_hits(sp,x)
 var sweeps={}
 for x in [.315,.330,.624,.918,.933]:sweeps[str(x)]=await actual_sweep(x)
 for x in [.330,.624,.918]:check(not sweeps[str(x)].blocked and sweeps[str(x)].travel_m>.919,'actual CharacterBody3D positive '+str(x))
 for x in [.315,.933]:check(sweeps[str(x)].blocked and sweeps[str(x)].travel_m<.7 and sweeps[str(x)].collider_name=='CollisionOutsideClear','actual CharacterBody3D negative hits frame, not wall '+str(x))
 results.character_body_motor=sweeps
 results.capsule_travel=pp;check(pp[str(.315)]>0 and pp[str(.933)]>0 and pp[str(.330)]==0 and pp[str(.624)]==0 and pp[str(.918)]==0,'native .3 radius/1.70 body left/center/right + both shoulder negative')
 results.opening_height={'ray_at_2198mm_hits':overhead(sp,2.198),'ray_at_2202mm_hits':overhead(sp,2.202)}
 check(not results.opening_height.ray_at_2198mm_hits and results.opening_height.ray_at_2202mm_hits,'native head lip preserves 2200mm datum')
 # False positive / restore: a solid panel in the actual clear field must break an otherwise passing capsule path.
 var block:=StaticBody3D.new();var cs:=CollisionShape3D.new();var bx:=BoxShape3D.new();bx.size=Vector3(.4,2.,.08);cs.shape=bx;block.position=Vector3(.624,1.,.06);block.add_child(cs);root.add_child(block);await physics_frame;await physics_frame
 var errhits:=capsule_hits(sp,.624);block.free();await physics_frame;await physics_frame;var restore:=capsule_hits(sp,.624)
 results.negative_blocked_center=errhits;results.restored_center=restore;check(errhits>0 and restore==0,'solid false door and restored clear')
 results.engine=Engine.get_version_info().string;results.pass=bad.is_empty();results.errors=Array(bad)
 var f=FileAccess.open(out+'/native-frame.json',FileAccess.WRITE);f.store_string(JSON.stringify(results,'  ')+'\n');print(JSON.stringify(results));received.free();quit(0 if bad.is_empty() else 5)
