extends SceneTree
var fail:Array[String]=[]
func need(b:bool,s:String):
 if not b:fail.append(s)
func _initialize():call_deferred("run")
func tris(m:MeshInstance3D)->Array:
 var result=[]
 for si in range(m.mesh.get_surface_count()):
  var a=m.mesh.surface_get_arrays(si);var v=a[Mesh.ARRAY_VERTEX];var idx=a[Mesh.ARRAY_INDEX]
  for i in range(0,idx.size(),3):result.append(PackedVector3Array([m.global_transform*v[idx[i]],m.global_transform*v[idx[i+1]],m.global_transform*v[idx[i+2]]]))
 return result
func ray(tt:Array,xy:Array,sgn:float=-1.,start:float=.25):
 var best=null;var d=INF
 for t in tt:
  var v=Geometry3D.ray_intersects_triangle(Vector3(.75+xy[0],start,-2-xy[1]),Vector3(0,sgn,0),t[0],t[1],t[2])
  if v!=null and absf(v.y-start)<d:best=v.y;d=absf(v.y-start)
 return best
func edge_keys(tt:Array,z:float)->Dictionary:
 var ks={}
 for t in tt:
  for a in t:
   if absf(a.z-z)<.00001:ks[str(Vector2i(roundi(a.x*1000000),roundi(a.y*1000000)))]=true
 return ks
func run():
 var n=load("res://D-MANHOLE_COVER-001.tscn").instantiate();root.add_child(n);await process_frame
 need(n.find_children("*","CollisionObject3D",true,false).is_empty() and n.find_children("*","CollisionShape3D",true,false).is_empty() and n.find_children("*","NavigationRegion3D",true,false).is_empty(),"visual only")
 var col=tris(n.meshes(n.get_node("Collar"))[0]);var host=tris(n.meshes(n.get_node("Receiver"))[0]);var cover:MeshInstance3D;var ring:MeshInstance3D
 for m in n.meshes(n.get_node("Metal")):
  if tris(m).size()==6076:cover=m
  else:ring=m
 var B=tris(cover);var R=tris(ring);need(B.size()==6076 and R.size()==4416 and col.size()==2496 and host.size()==768,"exact actual geometry counts")
 var test=JSON.parse_string(FileAccess.get_file_as_string("res://diagnostic/probe_tests.json"));var counts={"tapers":0,"flange":0,"pockets":0,"traction":0,"aperture":0,"perimeter":0,"lift":0,"flat_negative":0}
 var wrong=load("res://diagnostic/G167-Plain-Wrong.glb").instantiate();root.add_child(wrong);wrong.position=Vector3(.75,0,-2);var plain=[]
 for m in n.meshes(wrong):plain.append_array(tris(m))
 cover.position.y+=.028;var raised=tris(cover);cover.position.y-=.028
 for row in test.tapers:
  var x=ray(B,row.xy_m,1,-.25);var y=ray(R,row.xy_m);var w=ray(raised,row.xy_m,1,-.25)
  if x!=null and y!=null and absf(x-y)<.00001:counts.tapers+=1
  if w!=null and y!=null and absf(w-y-.028)<.00001:counts.lift+=1
 for row in test.flange:
  var x=ray(R,row.xy_m,1,-.25);var y=ray(col,row.xy_m,-1,-.098)
  if x!=null and y!=null and absf(x-y)<.00001:counts.flange+=1
 for row in test.pockets:
  var x=ray(B,row.xy_m);var y=ray(plain,row.xy_m)
  if x!=null and absf(x-row.seat_top_m)<.00001:counts.pockets+=1
  if x!=null and y!=null and absf(y-x-.0174)<.00001:counts.flat_negative+=1
 for row in test.traction:
  var x=ray(B,row.xy_m)
  if x!=null and absf(x-row.candidate_top_m)<.00001:counts.traction+=1
 for xy in test.aperture:
  if ray(R+col+host,xy)==null:counts.aperture+=1
 for row in test.perimeter:
  var best=-INF;var owner="";var vals={"ring":ray(R,row.xy_m),"collar":ray(col,row.xy_m),"asphalt":ray(host,row.xy_m)}
  for k in vals:
   if vals[k]!=null and vals[k]>best:best=vals[k];owner=k
  if owner==row.dominant_expected:counts.perimeter+=1
 var second=load("res://D-MANHOLE_COVER-001.tscn").instantiate();second.position.z=-4.;root.add_child(second);await process_frame
 var h2=tris(second.meshes(second.get_node("Receiver"))[0]);var end0=edge_keys(host,-4.);var start1=edge_keys(h2,-4.)
 need(end0.size()==22 and end0==start1,"actual 22 native matching end points after repeat translation")
 var target={"tapers":192,"flange":144,"pockets":18,"traction":90,"aperture":96,"perimeter":144,"lift":192,"flat_negative":18}
 for k in target:need(counts[k]==target[k],"exact source probe "+k)
 print(JSON.stringify({"pass":fail.is_empty(),"fails":fail,"actual_probe_counts":counts,"native_repeat_end_keys":end0.size(),"scope":"native imported art geometry on separate 1.5x4 detached visual-only fixture; no real install/collision/game graphics"}));quit(0 if fail.is_empty() else 1)
