extends SceneTree
const SC=preload("res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn")
var out:=OS.get_environment("WALL_OUT");var errs:=PackedStringArray()
func ck(v:bool,n:String)->void:if not v:errs.append(n)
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
func facez(mi:MeshInstance3D,p:Vector2)->PackedFloat32Array:
 var a:=mi.mesh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var zz:=PackedFloat32Array()
 for j in range(0,ix.size(),3):
  var aa:Vector3=mi.global_transform*v[ix[j]];var bb:Vector3=mi.global_transform*v[ix[j+1]];var cc:Vector3=mi.global_transform*v[ix[j+2]];var av:=Vector2(aa.x,aa.y);var ab:=Vector2(bb.x,bb.y)-av;var ac:=Vector2(cc.x,cc.y)-av;var d:=ab.cross(ac);if absf(d)<1.e-12:continue
  var e:=p-av;var u:=e.cross(ac)/d;var w:=ab.cross(e)/d
  if minf(u,w)>=-.000001 and u+w<=1.000001:zz.append(aa.z+u*(bb.z-aa.z)+w*(cc.z-aa.z))
 zz.sort();return zz
func ray(space:PhysicsDirectSpaceState3D,p:Vector2)->Variant:
 var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,p.y,.60),Vector3(p.x,p.y,-.25),1);var hit=space.intersect_ray(q)
 return hit.position.z if not hit.is_empty() else null
func run()->void:
 var n:Node3D=SC.instantiate();root.add_child(n);await process_frame;await physics_frame;await physics_frame
 var rr={};var tot=0
 for lv in ['Near','Far']:
  for tag in ['FrontBoard','RearBoard','NicheLiner','ClosedBack','CastSill','EndChannels']:
   var ob:MeshInstance3D=n.get_node(lv+'/'+tag);var z=graph(ob.mesh,lv+'-'+tag);rr[lv+'-'+tag]=z
   ck(z.triangles>0 and z.normals_wrong==0 and z.degenerate==0 and z.uv_collapsed==0 and z.unpaired==0 and z.nonmanifold==0,lv+'/'+tag+' topology')
   ck(ob.material_override!=null,lv+'/'+tag+' material')
 var space=n.get_world_3d().direct_space_state;var rp=[]
 for yy in [1.23,1.41,1.64,1.74]:
  for xx in [.5,.83,1.05,1.33,1.58]:
   var p:=Vector2(xx,yy);var zz=facez(n.get_node('Near/ClosedBack'),p);var lip=facez(n.get_node('Near/FrontBoard'),p);var ri=facez(n.get_node('Near/NicheLiner'),p);var z=ray(space,p)
   ck(lip.is_empty() and ri.is_empty() and not zz.is_empty() and z!=null and absf(zz[-1]-.0423)<.00001 and absf(z-zz[-1])<.00001,'recess actually clear to closed back '+str(p))
   rp.append({'xy':[xx,yy],'actual_visible_z':zz[-1] if !zz.is_empty() else null,'static_raycast_z':z,'no_false_front_skin':lip.is_empty() and ri.is_empty()})
 var shoulder=[]
 for p in [Vector2(.20,1.47),Vector2(1.85,1.47),Vector2(1.04,.98),Vector2(1.04,1.96)]:
  var zz=facez(n.get_node('Near/FrontBoard'),p);var z=ray(space,p)
  ck(!zz.is_empty() and absf(zz[-1]-.15)<.00001 and z!=null and absf(z-.15)<.00001,'front body stop '+str(p));shoulder.append(z)
 var ptest=facez(n.get_node('Near/CastSill'),Vector2(1.04,1.124));ck(!ptest.is_empty() and ptest[-1]>.170,'dimensioned sill projects past plaster face')
 # Enter explicit diagnostic: a flat panel placed across the opening makes every recessed reading wrong; remove and verify restoration.
 var f:=StaticBody3D.new();f.name='WRONG_FLAT_SKIN';var co:=CollisionShape3D.new();var bx:=BoxShape3D.new();bx.size=Vector3(1.26,.72,.004);co.shape=bx;f.add_child(co);f.position=Vector3(1.04,1.47,.148);root.add_child(f);await physics_frame;await physics_frame
 var reject:=0
 for row in rp:
  var z=ray(space,Vector2(row.xy[0],row.xy[1]));if z!=null and absf(z-.15)<.00001:reject+=1
 f.free();await physics_frame;await physics_frame
 var restore:=0
 for row in rp:
  var z=ray(space,Vector2(row.xy[0],row.xy[1]));if z!=null and absf(z-.0423)<.00001:restore+=1
 ck(reject==20 and restore==20,'false plane negative/restoration')
 var rec={'id':'A-INT-003','native':Engine.get_version_info().string,'meshes':rr,'true_depth_receivers':rp,'full_face_shoulder_z':shoulder,'sill_front_solid_at_mid':[ptest[0],ptest[-1]] if !ptest.is_empty() else null,'false_flat_rejected':reject,'restored_true_depth':restore,'errors':Array(errs),'pass':errs.is_empty()}
 var ff=FileAccess.open(out+'/native-service-wall.json',FileAccess.WRITE);ff.store_string(JSON.stringify(rec,'  ')+'\n');print('ALCOVE_NATIVE ',rec.pass,' actual ',rp.size(),' controls ',reject,'/',restore,' errors ',Array(errs));quit(0 if rec.pass else 5)
