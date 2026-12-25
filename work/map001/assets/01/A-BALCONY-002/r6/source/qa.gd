extends SceneTree
const ROOM=preload("res://LoggiaFixture/PF_URB_Loggia_Four_Joined_002.tscn")
var out:=OS.get_environment("LOGGIA_OUT")
var errors:=PackedStringArray()
var checks:=0
func ck(v:bool,name:String)->void:
 checks+=1
 if not v:errors.append(name)
func _initialize()->void:call_deferred("run")
func ray(space:PhysicsDirectSpaceState3D,a:Vector3,b:Vector3)->Dictionary:return space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func graph(m:Mesh,node_name:String)->Dictionary:
 var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX];var ts=a[Mesh.ARRAY_TANGENT]
 var examples=[];var p=[];var nn=[];var tt=[];var bad:=0;var wrong:=0;var uvbad:=0;var tang_bad:=0;var min_dot:=1.;var uvmin:=1.
 if ids.is_empty():
  for j in v.size():ids.append(j)
 for j in v.size():
  p.append([v[j].x,v[j].y,v[j].z]);nn.append([n[j].x,n[j].y,n[j].z]);tt.append([uv[j].x,uv[j].y])
  if ts!=null and ts.size()==v.size()*4:
   var tan:=Vector3(ts[4*j],ts[4*j+1],ts[4*j+2]);if absf(tan.length()-1.)>.02 or absf(tan.dot(n[j]))>.025:
    tang_bad+=1
    if examples.size()<30:examples.append({'p':str(v[j]),'tan':str(tan),'n':str(n[j]),'orthogonal':tan.dot(n[j]),'length':tan.length()})
 for off in range(0,ids.size(),3):
  var i:=ids[off];var j:=ids[off+1];var k:=ids[off+2];var cr:Vector3=(v[k]-v[i]).cross(v[j]-v[i]);var dd:float=cr.normalized().dot((n[i]+n[j]+n[k]).normalized());var ud:float=absf((uv[j]-uv[i]).cross(uv[k]-uv[i]))
  min_dot=minf(dd,min_dot);uvmin=minf(ud,uvmin);if cr.length()<1.e-11:bad+=1
  if dd < .001:wrong+=1
  if ud<1.e-11:uvbad+=1
 var f=FileAccess.open(out+'/'+node_name+'.readback.json',FileAccess.WRITE);f.store_string(JSON.stringify({'p':p,'n':nn,'uv':tt,'idx':Array(ids)}));f.close()
 return {'triangles':ids.size()/3,'vertices':v.size(),'surfaces':m.get_surface_count(),'tiny_faces':bad,'reversed_normals':wrong,'min_normaldot':min_dot,'bad_uv':uvbad,'min_uv':uvmin,'tangents':ts.size()/4 if ts!=null else 0,'bad_tangents':tang_bad,'tangent_examples':examples}
func run()->void:
 var n:Node3D=ROOM.instantiate();root.add_child(n);await process_frame;await physics_frame;await physics_frame
 var first=n.get_node("Loggia_0_0");var meshes={};var actual={}
 for lv in ['Near','Far']:
  for mi in first.get_node(lv).get_children():
   var h:float=7. if mi.name=='Apron' else 13.;ck(absf((mi.visibility_range_end if lv=='Near' else mi.visibility_range_begin)-h)<.001,lv+' '+mi.name+' intentional LOD distance');var st=graph(mi.mesh,lv+'-'+mi.name);meshes[lv+'-'+mi.name]=st
   ck(mi.material_override!=null and mi.mesh.get_surface_count()==1,lv+' '+mi.name+' resolved');ck(st.tiny_faces==0 and st.reversed_normals==0 and st.bad_uv==0,lv+' '+mi.name+' clean normals/UV/triangles');ck(st.tangents==st.vertices and st.bad_tangents==0,lv+' '+mi.name+' tangents')
 for tag in ['Frame','Buffers']:
  var mi:MeshInstance3D=n.get_node('OpenReceiver_0_0/Near/'+tag);actual['donor'+tag]=graph(mi.mesh,'PriorDoor'+tag)
 var floorhits=[];var door_pass:=0;var return_hits:=0;var overhead:=0;var space=n.get_world_3d().direct_space_state
 for j in 2:
  for i in 2:
   var dx:=i*4.;var dy:=j*3.
   for a in 9:
    for b in 11:
     var x:=dx+.35+a*.38;var z:=-.46-b*.098
     var hit=ray(space,Vector3(x,dy+.30,z),Vector3(x,dy-.24,z));var expected:=dy-.012+clampf(-z/1.5,0,1)*.012
     if z<=-1.407 and x-dx>=1.01 and x-dx<=2.238:expected=dy+.0117
     ck(not hit.is_empty() and absf(hit.position.y-expected)<.001,'grade '+str([i,j,a,b]));if not hit.is_empty():floorhits.append(hit.position.y-expected)
   for x in [.25,.62,1.02]:
    for y in [.185,.75,1.31,2.05]:
     var rr=ray(space,Vector3(dx+1.+x,dy+y,-1.419),Vector3(dx+1.+x,dy+y,-1.73))
     if rr.is_empty():door_pass+=1
   for x in [.33,2.79]:
    var rr=ray(space,Vector3(dx+x,dy+1.50,-1.419),Vector3(dx+x,dy+1.50,-1.73))
    if not rr.is_empty() and absf(rr.position.z+1.50)<.0001:return_hits+=1
   for x in [.35,1.5,2.50,3.55]:
    for z in [-.55,-1.25]:
     var rr=ray(space,Vector3(dx+x,dy+2.00,z),Vector3(dx+x,dy+3.10,z));if not rr.is_empty() and absf(rr.position.y-dy-2.821)<.012:overhead+=1
 ck(door_pass==48,'open rear portal with original frame');ck(return_hits==8,'returns either side block');ck(overhead==32,'stacked floors/caps really furnish soffit')
 var maxerr=0.
 for e in floorhits:maxerr=maxf(maxerr,absf(e))
 # Wrong filler must block identical rays through a real clear rear opening. Removal restores it.
 var wrong:=StaticBody3D.new();var sh:=CollisionShape3D.new();var bx:=BoxShape3D.new();bx.size=Vector3(1.248,2.224,.08);sh.shape=bx;wrong.add_child(sh);wrong.position=Vector3(1.624,1.112,-1.56);root.add_child(wrong);await physics_frame;await physics_frame
 var blocked:=0;var restored:=0
 for a in [1.18,1.60,2.06]:
  for b in [.4,1.1,1.93]:
   if not ray(space,Vector3(a,b,-1.42),Vector3(a,b,-1.73)).is_empty():blocked+=1
 wrong.free();await physics_frame;await physics_frame
 for a in [1.18,1.60,2.06]:
  for b in [.4,1.1,1.93]:
   if ray(space,Vector3(a,b,-1.42),Vector3(a,b,-1.73)).is_empty():restored+=1
 ck(blocked==9 and restored==9,'reject wrong door filler and restore')
 var res={'asset':'A-BALCONY-002','engine':Engine.get_version_info().string,'success':errors.is_empty(),'checks':checks,'errors':Array(errors),'geometry':meshes,'donor':actual,'grade_samples':floorhits.size(),'max_grade_error_m':maxerr,'actual_clear_doorway_rays':door_pass,'opaque_rear_shoulder_rays':return_hits,'actual_ceiling_rays':overhead,'wrong_filler_rejections':blocked,'restored_open':restored,'scope':'Real cold Godot data + static physics; not pixels, map or GPU.'}
 var ff=FileAccess.open(out+'/native-assembly.json',FileAccess.WRITE);ff.store_string(JSON.stringify(res,'  ')+'\n');ff.close();print('LOGGIA_NATIVE ',res.success,' ',checks,' ',Array(errors).slice(0,10));quit(0 if errors.is_empty() else 5)
