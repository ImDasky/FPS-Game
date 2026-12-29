extends SceneTree
var checks=0
var fails=[]
var host:Node3D
func ck(ok:bool,msg:String)->void:
 if ok:checks+=1
 else:fails.append(msg)
var grid:Dictionary
var actual_arc:float
var bias:float
func heading(u:float)->float:
 var r=0.125;var k=PI/4./(1.-r);var base:float
 if u<r:base=k*0.5*(u-r/PI*sin(PI*u/r))
 elif u>1.-r:base=PI/4.-k*0.5*(1.-u-r/PI*sin(PI*(1.-u)/r))
 else:base=k*(u-r*0.5)
 return -base+bias*pow(sin(PI*u),3)
func turn_rate(u:float)->float:
 var r=0.125;var k=PI/4./(1.-r);var v:float
 if u<r:v=k*0.5*(1.-cos(PI*u/r))
 elif u>1.-r:v=k*0.5*(1.-cos(PI*(1.-u)/r))
 else:v=k
 return (-v+3.*bias*PI*pow(sin(PI*u),2)*cos(PI*u))/12.
func profile(t:float)->Array:
 if t<=0.:return [0.,t,0.,1.,0.]
 if t>=12.:return [-4.5+(t-12.)*sin(-PI/4.),11.+(t-12.)*cos(PI/4.),-PI/4.,cos(PI/4.),sin(-PI/4.)]
 var u=clampf(t/12.,0.,1.);var v=u*960.;var q=mini(959,int(floor(v)));var f=v-q;var a=heading(u)
 return [lerpf(grid.center_x[q],grid.center_x[q+1],f),lerpf(grid.center_z_advance[q],grid.center_z_advance[q+1],f),a,cos(a),sin(a)]
func bend(x:float,t:float)->Vector2:
 var p=profile(t)
 return Vector2(4.+float(p[0])+(x-4.)*float(p[3]),-float(p[1])+(x-4.)*float(p[4]))
func project(xz:Vector2)->Vector2:
 var t=clampf(-xz.y,-4.,16.)
 for i in range(12):
  var p=profile(t);var c=float(p[3]);var s=float(p[4]);var q=xz-Vector2(4.+float(p[0]),-float(p[1]));var off=q.dot(Vector2(c,s));var speed=1. if t<0. or t>12. else actual_arc/12.-off*turn_rate(clampf(t/12.,0.,1.))
  t=clampf(t+q.dot(Vector2(s,-c))/maxf(0.52,speed),-5.,17.)
 var p=profile(t);var q=xz-Vector2(4.+float(p[0]),-float(p[1]));return Vector2(4.+q.dot(Vector2(float(p[3]),float(p[4]))),t)
func ray(p:Vector2)->Dictionary:
 return host.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x,.43,p.y),Vector3(p.x,-.21,p.y),1))
func diagnostic()->void:
 grid=JSON.parse_string(FileAccess.get_file_as_string("res://fenbarrow/center-profile.json"));actual_arc=float(grid.true_arc_m);bias=float(grid.bias_rad)
 host=load("res://fenbarrow/PF_Map001_Fenbarrow_Matched_Terminals.tscn").instantiate();root.add_child(host);await physics_frame;await physics_frame
 var p=bend(4.,6.);var responses=[]
 for dx in [-.0005,-.00005,0.,.00005,.0005]:
  for dt in [-.0005,-.00005,0.,.00005,.0005]:
   var q=bend(4.+dx,6.+dt);var h=ray(q)
   responses.append({"local_dx":dx,"local_dt":dt,"actual_point":[q.x,q.y],"actual_hit":not h.is_empty(),"actual_grade_y":h.position.y if not h.is_empty() else null})
 var g={"exact_problem_coordinate":[p.x,p.y],"actual_25_bracket_rays":responses,"native_actual_road_concave_faces":host.get_node("Bend/StreetShell/Road").shape.get_faces().size()/3}
 var f=FileAccess.open("res://exact-shared-boundary-diagnostic.json",FileAccess.WRITE);f.store_string(JSON.stringify(g,"  "));f.close();quit()
func _initialize()->void:call_deferred("diagnostic")
