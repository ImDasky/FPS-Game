extends SceneTree
const WALL=preload("res://map001/architecture/A-WALL-002/A-WALL-002.tscn")
const KIT=preload("res://assets/map001/architecture/A-ROOF-002/PF_URB_Coping_Joined_Roof_Art_002.tscn")
func _initialize()->void:call_deferred("run")
func projected(a:Vector3,b:Vector3,c:Vector3,p:Vector2)->float:
 var av:=Vector2(a.x,a.z);var e:=Vector2(b.x,b.z)-av;var f:=Vector2(c.x,c.z)-av;var h:=p-av;var d:=e.cross(f)
 if absf(d)<1.e-12:return -900.
 var w:=h.cross(f)/d;var u:=e.cross(h)/d
 if minf(w,u)>=-.000002 and w+u<=1.000002:return a.y+w*(b.y-a.y)+u*(c.y-a.y)
 return -900.
func tri_stream(nodes:Array,ceiling:bool)->PackedVector3Array:
 var groups:=PackedVector3Array()
 for nd in nodes:
  var mi:MeshInstance3D=nd;var faces:=mi.mesh.get_faces()
  for j in range(0,faces.size(),3):
   var a:=mi.global_transform*faces[j];var b:=mi.global_transform*faces[j+1];var c:=mi.global_transform*faces[j+2]
   if ceiling and minf(a.y,minf(b.y,c.y))<3.93:continue
   if not ceiling and maxf(a.y,maxf(b.y,c.y))>4.013:continue
   if absf((b-a).cross(c-a).y)<1.e-11:continue
   groups.append(a);groups.append(b);groups.append(c)
 return groups
func probes(tr:PackedVector3Array,p:Vector2)->PackedFloat32Array:
 var ys:=PackedFloat32Array()
 for i in range(0,tr.size(),3):
  var a:=tr[i];var b:=tr[i+1];var c:=tr[i+2]
  if p.x<minf(a.x,minf(b.x,c.x))-.00001 or p.x>maxf(a.x,maxf(b.x,c.x))+.00001 or p.y<minf(a.z,minf(b.z,c.z))-.00001 or p.y>maxf(a.z,maxf(b.z,c.z))+.00001:continue
  var y:=projected(a,b,c,p)
  if y>-50.:ys.append(y)
 ys.sort();return ys
func run()->void:
 var wall1:Node3D=WALL.instantiate();root.add_child(wall1);wall1.position=Vector3(-.875,0,0)
 var wall2:Node3D=WALL.instantiate();root.add_child(wall2);wall2.position=Vector3(3.125,0,-.25);wall2.rotation.y=.5*PI
 var cap:Node3D=KIT.instantiate();root.add_child(cap);cap.position=Vector3(0,4.,-.125)
 await process_frame;await physics_frame;await physics_frame
 var walls:Array=[];walls.append_array(wall1.get_node('Near').find_children('*','MeshInstance3D',true,false));walls.append_array(wall2.get_node('Near').find_children('*','MeshInstance3D',true,false))
 var caps:Array=[];for ob in cap.get_children():caps.append(ob.get_node('Near'))
 var a:=tri_stream(walls,true);var b:=tri_stream(caps,false);var pp:=PackedVector2Array()
 for x0 in [.10,.50,.99,1.50,1.86,2.12,2.51,2.80,2.96,3.04]:
  for d0 in [-.105,-.054,0.,.054,.105]: pp.append(Vector2(x0,-.125+d0))
 for z0 in [-.32,-.42,-.62,-.82,-1.06,-1.26,-1.62,-2.20,-2.86]:
  for d0 in [-.105,-.054,0.,.054,.105]:pp.append(Vector2(3.+d0,z0))
 var rows=[];var ok=true;var worst:=0.;var afloat:=0;var sunk:=0;var lacked:=0
 for p in pp:
  var w:=probes(a,p);var r:=probes(b,p)
  if w.is_empty() or r.is_empty():ok=false;lacked+=1;rows.append({'p':[p.x,p.y],'missing_wall':w.is_empty(),'missing_cast':r.is_empty()});continue
  var d:float=r[0]-w[-1];worst=maxf(worst,absf(d))
  if absf(d)>.0001:ok=false
  var dz:float=(r[0]+.006)-w[-1];var ds:float=(r[0]-.006)-w[-1];afloat+=int(dz>.0058);sunk+=int(ds<-.0058)
  rows.append({'xz':[p.x,p.y],'true_wall_y':w[-1],'true_under_y':r[0],'gap_mm':1000.*d})
 ok=ok and afloat==pp.size() and sunk==pp.size()
 var r={'checked_exact':'Archived V7 held wall used only as a fit receiver. All triangles are actual near asset transformed by two physically butted support instances. Placed 2m+L+2m at wall top 4m, center Z –125mm. Non-destructive fixture only.','wall_top_candidate_triangles':a.size()/3,'coping_bearing_candidate_triangles':b.size()/3,'witnesses':pp.size(),'worst_absolute_gap_mm_all':worst*1000,'missing':lacked,'deliberate_6mm_float_detected':afloat,'deliberate_6mm_burial_detected':sunk,'pairs':rows,'pass':ok}
 var f=FileAccess.open(OS.get_environment('ROOF_OUT')+'/actual-v7-seat.json',FileAccess.WRITE);f.store_string(JSON.stringify(r,'  ')+'\n');print('COPING TRUE V7 ',ok,' N=',pp.size(),' miss=',lacked,' worst_mm=',worst*1000);quit(0 if ok else 4)
