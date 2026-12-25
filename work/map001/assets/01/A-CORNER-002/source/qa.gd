extends SceneTree
const TEST=preload("res://CornerFixture/PF_URB_Rounded_Return_Two_Prior_Walls_002.tscn")
var out:=OS.get_environment('CORNER_OUT');var errors:=PackedStringArray();var count:=0
func ck(v:bool,n:String)->void:
 count+=1
 if not v:errors.append(n)
func _initialize()->void:call_deferred("run")
func graph(m:Mesh,namex:String)->Dictionary:
 var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX];var tan=a[Mesh.ARRAY_TANGENT]
 var p=[];var nn=[];var tx=[];var wrong:=0;var tiny:=0;var uvbad:=0;var tbad:=0;var md:=1.
 for j in v.size():
  p.append([v[j].x,v[j].y,v[j].z]);nn.append([n[j].x,n[j].y,n[j].z]);tx.append([uv[j].x,uv[j].y])
  if tan.size()==v.size()*4:
   var tt:=Vector3(tan[j*4],tan[j*4+1],tan[j*4+2]);if absf(n[j].dot(tt))>.025 or absf(tt.length()-1.)>.02:tbad+=1
 for off in range(0,ids.size(),3):
  var i:=ids[off];var j:=ids[off+1];var k:=ids[off+2];var cr:Vector3=(v[k]-v[i]).cross(v[j]-v[i]);var d:=cr.normalized().dot((n[i]+n[j]+n[k]).normalized());md=minf(d,md)
  if d<.4:wrong+=1
  if cr.length()<1.e-11:tiny+=1
  if absf((uv[j]-uv[i]).cross(uv[k]-uv[i]))<1.e-11:uvbad+=1
 var q=FileAccess.open(out+'/'+namex+'.readback.json',FileAccess.WRITE);q.store_string(JSON.stringify({'p':p,'n':nn,'uv':tx,'idx':Array(ids)}));q.close()
 return {'triangles':ids.size()/3,'vertices':v.size(),'bad_normals':wrong,'tiny':tiny,'bad_texture_uv':uvbad,'bad_tangents':tbad,'min_normal_dot':md,'n_tan':tan.size()/4}
func ray(space:PhysicsDirectSpaceState3D,a:Vector3,b:Vector3)->Variant:
 var r=space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1));return null if r.is_empty() else r.position
func run()->void:
 var room:Node3D=TEST.instantiate();root.add_child(room);await process_frame;await physics_frame;await physics_frame
 var tr:Node3D=room.get_node('Turn');var rr={};var prior={}
 for lv in ['Near','Far']:
  for ob in tr.get_node(lv).get_children():
   var d=graph(ob.mesh,lv+'-'+ob.name);rr[lv+'-'+ob.name]=d
   ck(d.bad_normals==0 and d.tiny==0 and d.bad_texture_uv==0,lv+' '+ob.name+' topology');ck(d.bad_tangents==0 and d.vertices==d.n_tan,lv+' '+ob.name+' native Mikk');ck(ob.material_override!=null,lv+' '+ob.name+' material')
 for ob in room.get_node('Incoming/Near').get_children():prior[ob.name]=graph(ob.mesh,'Prior-'+ob.name)
 for nm in ['FrontBoard','RearBoard','NicheLiner','ClosedBack','CastSill','EndChannels']:
  var ob=room.get_node('Outgoing/Near/'+nm);prior['outgoing_'+nm]=graph(ob.mesh,'Outgoing-'+nm)
 var space=room.get_world_3d().direct_space_state;var good=[0,0];var maxerr:=0.
 for level in [.13,.75,1.219,2.87]:
  for k in range(21):
   var x:float=(k-10)*.0031+.00037;var h=ray(space,Vector3(x,level,.30),Vector3(x,level,-.10))
   if h!=null and absf(h.z-.15)<.0001:good[0]+=1
   var z:float=-.5+(k-10)*.0031+.00037;h=ray(space,Vector3(.67,level,z),Vector3(.3,level,z));if h!=null and absf(h.x-.50)<.0001:good[1]+=1
 for i in 15:
  var rad:=Vector3(sin((i+.3)/15.*PI*.5),0,cos((i+.3)/15.*PI*.5));var c:=Vector3(.473,1.19,.123);var h=ray(space,c+.10*rad,c-.05*rad)
  if h!=null:maxerr=maxf(maxerr,absf((h-c).length()-.027))
  ck(h!=null and absf((h-c).length()-.027)<.0005,'physics follows eased outer return '+str(i))
 ck(good==[84,84],'both actual prior seam faces seated')
 var ob:Node3D=room.get_node('Outgoing');ob.position.z-=.012;await physics_frame;await physics_frame
 var miss:=0
 for y in [.2,.8,1.21,1.77,2.14,2.88]:
  var h=ray(space,Vector3(.70,y,-.506),Vector3(.26,y,-.506));if h==null:miss+=1
 ob.position.z+=.012;await physics_frame;await physics_frame
 var restored:=0
 for y in [.2,.8,1.21,1.77,2.14,2.88]:
  var h=ray(space,Vector3(.70,y,-.506),Vector3(.26,y,-.506));if h!=null:restored+=1
 ck(miss==6 and restored==6,'12mm shifted outgoing wall fails and restores actual seam')
 var rec={'asset':'A-CORNER-002','native':Engine.get_version_info().string,'checks':count,'errors':Array(errors),'pass':errors.is_empty(),'geometry':rr,'prior':prior,'seam_hits':good,'close_outer_contact_max_error_m':maxerr,'misplaced_outgoing_misses':miss,'restored':restored}
 var ff=FileAccess.open(out+'/native-corner.json',FileAccess.WRITE);ff.store_string(JSON.stringify(rec,'  ')+'\n');ff.close();print('CORNER_NATIVE ',rec.pass,' ',count,' ',Array(errors));quit(0 if rec.pass else 5)
