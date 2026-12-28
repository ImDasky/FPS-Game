extends SceneTree
var records={}
func _initialize():call_deferred("go")
func gather(n:Node,tier:String,found:Array)->void:
 if n is MeshInstance3D:
  var parent=n
  while parent!=null and String(parent.name)!=tier and String(parent.name)!="Near" and String(parent.name)!="Far":parent=parent.get_parent()
  if parent!=null and String(parent.name)==tier:
   for si in range(n.mesh.get_surface_count()):
    var mat=n.get_surface_override_material(si)
    if mat!=null:
     var path=mat.resource_path.to_lower()
     var kind="curb" if "curb_"in path else "walk"if "sidewalk_"in path else ""
     if kind!="":
      var ar=n.mesh.surface_get_arrays(si);found.append({"m":n,"kind":kind,"v":ar[Mesh.ARRAY_VERTEX],"i":ar[Mesh.ARRAY_INDEX],"bounds":n.mesh.get_aabb()})
 for c in n.get_children():gather(c,tier,found)
func visible_height(x:float,t:float,kind:String,found:Array)->float:
 var best=-10.
 for q in found:
  if q.kind!=kind:continue
  var local:Vector3=q.m.to_local(Vector3(x,.2,-t));var x0=local.x;var z=local.z
  if x0<q.bounds.position.x-.000005 or x0>q.bounds.end.x+.000005 or z<q.bounds.position.z-.000005 or z>q.bounds.end.z+.000005:continue
  var pos:PackedVector3Array=q.v;var ids:PackedInt32Array=q.i
  for k in range(0,ids.size(),3):
   var a=pos[ids[k]];var b=pos[ids[k+1]];var c=pos[ids[k+2]]
   if x0<minf(a.x,minf(b.x,c.x))-.000005 or x0>maxf(a.x,maxf(b.x,c.x))+.000005 or z<minf(a.z,minf(b.z,c.z))-.000005 or z>maxf(a.z,maxf(b.z,c.z))+.000005:continue
   var ab=Vector2(b.x-a.x,b.z-a.z);var ac=Vector2(c.x-a.x,c.z-a.z);var aq=Vector2(x0-a.x,z-a.z);var det=ab.cross(ac)
   if absf(det)<1.e-12:continue
   var u=aq.cross(ac)/det;var v=ab.cross(aq)/det
   if u>=-.00001 and v>=-.00001 and u+v<=1.00001:best=maxf(best,a.y+u*(b.y-a.y)+v*(c.y-a.y))
 return best
func go():
 var p=load("res://calver/PF_URB_Calver_Yard_T_Junction.tscn");if not p:quit(2);return
 var rootm=p.instantiate();root.add_child(rootm);await process_frame;var rows=[];var bad=[];var outcome={}
 for tier in ["Near","Far"]:
  var actual=[];gather(rootm,tier,actual);var samples=0
  for n in [[8.,1.5,0.,1.,1.,0.],[8.,14.5,0.,1.,1.,0.],[10.5,4.,1.,0.,0.,-1.],[10.5,12.,1.,0.,0.,1.],[12.,4.,1.,0.,0.,-1.],[12.,12.,1.,0.,0.,1.]]:
   for kind in ["curb","walk"]:
    var width=.105 if kind=="curb"else .974;var series=[]
    for du in [-.018,0.,.018]:
     var ht=visible_height(n[0]+du*n[2]+width*n[4],n[1]+du*n[3]+width*n[5],kind,actual);series.append(ht);samples+=1
    if not(series[0]>.094 and series[0]<.103 and series[2]>.094 and series[2]<.103 and series[1]>.084 and series[1]<.0965):bad.append([tier,n[0],n[1],kind,series])
    rows.append({"tier":tier,"junction_x_t":[n[0],n[1]],"role":kind,"native_surface_heights_m":series})
  var d1=visible_height(8.105,1.00,"curb",actual);var d2=visible_height(8.105,.75,"curb",actual)
  if not (d1<.0965 and d1>.085 and d2>.097):bad.append(["short adapter internal joint misplaced",d1,d2])
  var sh=rootm.get_node("ShortSouth");sh.position.z+=.047
  var wrong=visible_height(8.105,1.487,"curb",actual);var wrongwalk=visible_height(8.974,1.487,"walk",actual);sh.position.z-=.047
  var fixed=visible_height(8.105,1.487,"curb",actual)
  if wrong>0 or wrongwalk>0 or fixed<.094:bad.append(["shifted real 47mm lead gap not detected",wrong,wrongwalk,fixed])
  outcome[tier]={"seam_stations":samples,"short_stone_internal_joint_y":d1,"no_false_joint_at_750mm_y":d2,"intentional_short_adapter_minus_47mm_gap_native_hit":wrong>0 or wrongwalk>0,"restored_native_curb_y":fixed}
 print(JSON.stringify({"asset":"D-INTERSECTION-001 Calver R1","failures":bad,"tiers":outcome,"actual_native_world_space_render_surface_samples":rows,"scope":"Real original and new render arrays transformed by actual Godot scene instances. Not a collider-only test, renderer screenshot, or claim of no global z-fighting."}));quit(0 if bad.is_empty()else 1)
