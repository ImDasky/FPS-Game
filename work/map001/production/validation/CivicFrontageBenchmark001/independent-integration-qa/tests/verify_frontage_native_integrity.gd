extends SceneTree
## Independent detached fictional environment source/seat check only.
## Existing native contact coordinates from original prop specialist receipts; no geometry or live gameplay changes.
var checks:int=0
var fails:Array=[]
var all_bodies:Array[CollisionObject3D]=[]
var prop_bodies:Dictionary={}
var fixture:Node3D
const SOURCE_CONTACTS={
 "B-STREET_SIGN-001":{"axis":"z","points":[[-.346,-.013],[.346,-.013],[-.346,.018],[.346,.018]],"old":"verify_vellwick.gd, separate ear pads"},
 "B-STREET_SIGN-002":{"axis":"y","points":[[-.076,-.062],[.074,.059],[-.029,.059],[.031,-.062]],"old":"verify_canalwalk.gd, actual grade-seated base"},
 "B-STREET_SIGN-003":{"axis":"z","points":[[-.016,-.042],[.016,-.042],[-.016,.043],[.016,.043]],"old":"verify_meregate.gd, central pad"},
 "B-STREET_SIGN-004":{"axis":"z","points":[[-.178,-.037],[.178,-.037],[-.178,.041],[.178,.041]],"old":"verify_orchard.gd, dual wall pads"},
 "B-STREET_SIGN-005":{"axis":"z","points":[[-.015,-.04],[.015,-.04],[-.015,.04],[.015,.04]],"old":"verify_havencross.gd, projected sign rear pad"},
 "B-TRASH_CAN_DUMPSTER-005":{"axis":"y","points":[[-.151,-.121],[.149,-.121],[-.067,.102],[.097,.102]],"old":"verify_branwick.gd, cast plinth"},
 "B-TRASH_CAN_DUMPSTER-006":{"axis":"y","points":[[-.133,-.058],[.132,-.058],[-.055,.048],[.063,.048]],"old":"verify_kinsley_r11.gd, actual slab grade plinth"},
 "B-STREETLIGHT-003":{"axis":"z","points":[[-.021,-.027],[.019,-.027],[-.021,.026],[.019,.026]],"old":"verify_brookmere_r11.gd, actual rear plate"},
 "B-PLANTER-004":{"axis":"y","points":[],"old":"verify_rookery.gd, 16 ring base source supports (at least 12 near grade)"}
}
func req(ok:bool,s:String):
 checks+=1
 if not ok:fails.append(s)
func ar(v:Vector3):return [v.x,v.y,v.z]
func transform_record(t:Transform3D):return [ar(t.basis.x),ar(t.basis.y),ar(t.basis.z),ar(t.origin)]
func resource_graph(path:String,out:Dictionary,errors:Array):
 if out.has(path):return
 if not ResourceLoader.exists(path):errors.append("missing dependency "+path);return
 var r=load(path)
 if r==null:errors.append("native resource load failed "+path);return
 var children:Array=[]
 for x in ResourceLoader.get_dependencies(path):
  var a=String(x).split("::");var p=String(a[-1])
  if p.begins_with("res://"):children.append(p)
  else:errors.append("unresolved native dependency literal "+String(x))
 children.sort()
 out[path]={"class":r.get_class(),"dependencies":children}
 for p in children:resource_graph(p,out,errors)
func descendants(n:Node)->Array[CollisionObject3D]:
 var out:Array[CollisionObject3D]=[]
 if n is CollisionObject3D:out.append(n)
 for c in n.find_children("*","CollisionObject3D",true,false):out.append(c)
 return out
func ray_for(p:Node3D,a:Vector3,b:Vector3,eligible:Array[CollisionObject3D])->Dictionary:
 var exclude:Array[RID]=[]
 for n in all_bodies:
  if not eligible.has(n):exclude.append(n.get_rid())
 var q=PhysicsRayQueryParameters3D.create(p.to_global(a),p.to_global(b),0xffffffff,exclude)
 return p.get_world_3d().direct_space_state.intersect_ray(q)
func measure(p:Node3D,axis:String,v:Array,own:Array[CollisionObject3D],recv:Array[CollisionObject3D])->Dictionary:
 var a=Vector3.ZERO;var b=Vector3.ZERO;var c=Vector3.ZERO;var d=Vector3.ZERO
 if axis=="z":
  a=Vector3(v[0],v[1],-.035);b=Vector3(v[0],v[1],.006);c=Vector3(v[0],v[1],.045);d=Vector3(v[0],v[1],-.15)
 else:
  a=Vector3(v[0],-.04,v[1]);b=Vector3(v[0],.01,v[1]);c=Vector3(v[0],.075,v[1]);d=Vector3(v[0],-.06,v[1])
 var h=ray_for(p,a,b,own);var g=ray_for(p,c,d,recv)
 var info={"local_sample":v,"actual_prop_collision_hit":not h.is_empty(),"actual_receiver_collision_hit":not g.is_empty()}
 if not h.is_empty() and not g.is_empty():
  var pp:Vector3=p.to_local(h.position);var gp:Vector3=p.to_local(g.position)
  info["prop_local_contact"]=ar(pp);info["receiver_local_contact"]=ar(gp)
  info["actual_gap_along_prop_local_axis_m"]=(pp.z-gp.z if axis=="z" else pp.y-gp.y)
  info["actual_prop_collider_node"]=String(fixture.get_path_to(h.collider))
  info["actual_receiver_collider_node"]=String(fixture.get_path_to(g.collider))
 return info
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args();var inp=JSON.parse_string(FileAccess.get_file_as_string(args[0]));var output=args[1]
 var root_path=String(inp.fixture_scene);var scene=load(root_path) as PackedScene
 if scene==null:
  print("Cannot load detached source fixture");quit(2);return
 var closure={};var all_errors:Array=[]
 resource_graph(root_path,closure,all_errors);req(all_errors.is_empty(),"complete native source graph for actual detached fixture")
 fixture=scene.instantiate();root.add_child(fixture);await physics_frame;await physics_frame
 var context_rows:Array=[]
 for expected in inp.get("required_original_context_nodes",[]):
  var p=fixture.get_node_or_null(expected.node_path)
  var actual_path=String(p.scene_file_path) if p else ""
  var passed=p!=null and actual_path==String(expected.expected_source_scene)
  req(passed,"actual original inherited context scene identity "+String(expected.node_path))
  context_rows.append({"node_path":expected.node_path,"expected_original_source":expected.expected_source_scene,"actual_exists":p!=null,"actual_source_scene":actual_path,"pass":passed})
 all_bodies=descendants(fixture)
 var rows=[];var orig_trace=[]
 for m in inp.prop_instances:
  var p=fixture.get_node_or_null(m.node_path) as Node3D
  if p==null:
   req(false,"actual declared prop missing "+String(m.node_path));continue
  prop_bodies[m.node_path]=descendants(p)
 for m in inp.prop_instances:
  var p=fixture.get_node_or_null(m.node_path) as Node3D
  if p==null:continue
  var aid=String(m.asset_id);var declared=String(m.expected_source_scene)
  var expected:Dictionary=m.expected_native_resources;var actual={};var err:Array=[];resource_graph(declared,actual,err)
  req(err.is_empty() and actual==expected,"original exact batch source native graph "+aid)
  req(p.scene_file_path==declared,"actual prop scene identity "+aid)
  req(prop_bodies[m.node_path].size()>0,"actual original prop collision bodies "+aid)
  var receiver:Array[CollisionObject3D]=[]
  for rp in m.receiver_node_paths:
   var r=fixture.get_node_or_null(rp)
   req(r!=null,"actual declared receiver "+String(rp))
   if r:
    for q in descendants(r):
     if not receiver.has(q):receiver.append(q)
  # Never accept another prop as receiver.
  for group in prop_bodies.values():
   for q in group:
    if receiver.has(q):receiver.erase(q)
  req(receiver.size()>0,"actual source receiver collision bodies "+aid)
  var shape=SOURCE_CONTACTS.get(aid,{})
  req(not shape.is_empty(),"known original source contact profile "+aid)
  if shape.is_empty():continue
  var axis=shape.axis;var points:Array=shape.points.duplicate(true)
  if aid=="B-PLANTER-004":
   for j in 16:
    var aa=.192+j*TAU/16.;points.append([.31*cos(aa),.31*sin(aa)])
  var original=p.global_transform
  var result={"asset_id":aid,"revision":m.revision,"node_path":m.node_path,"actual_scene_file_path":p.scene_file_path,"source_graph_exact_against_previous_batch":actual==expected and err.is_empty(),"actual_transform":transform_record(original),"actual_receiver_node_paths":m.receiver_node_paths,"actual_original_contact_profile":shape.old,"contact_axis":axis,"samples":[]}
  var accepted=0;var valid:Dictionary={}
  for v in points:
   var q=measure(p,axis,v,prop_bodies[m.node_path],receiver)
   result.samples.append(q)
   if q.actual_prop_collision_hit and q.actual_receiver_collision_hit:
    var gap=float(q.actual_gap_along_prop_local_axis_m)
    if abs(gap)<=.002:
     accepted+=1
     if valid.is_empty():valid=q
    if aid=="B-PLANTER-004":req(gap>=-.002 and gap<=.0105,"broad planter source support band "+str(v))
    else:req(abs(gap)<=.002,"original source mount/grade proxy contact "+aid+" "+str(v))
   else:req(false,"original source contact ray missed "+aid+" "+str(v))
  if aid=="B-PLANTER-004":req(accepted>=12,"original broad planter at least 12 source contacts near grade")
  else:req(accepted==points.size(),"all original seat samples in scoped band "+aid)
  result["near_contact_samples"]=accepted
  if not valid.is_empty():
   var move_axis=original.basis.z.normalized() if axis=="z" else original.basis.y.normalized()
   p.global_position=original.origin+move_axis*.025
   await physics_frame;await physics_frame
   var raised=measure(p,axis,valid.local_sample,prop_bodies[m.node_path],receiver)
   result["deliberate_25mm_gap_control"]=raised
   if raised.actual_prop_collision_hit and raised.actual_receiver_collision_hit:
    var diff=float(raised.actual_gap_along_prop_local_axis_m)-float(valid.actual_gap_along_prop_local_axis_m)
    result["actual_gap_control_delta_m"]=diff
    req(abs(diff-.025)<.002,"controlled temporary gap correctly measured "+aid)
   else:req(false,"controlled gap hit missing "+aid)
   p.global_transform=original;await physics_frame;await physics_frame
   var restored=measure(p,axis,valid.local_sample,prop_bodies[m.node_path],receiver)
   result["restored_known_source_sample"]=restored
   req(p.global_transform.is_equal_approx(original),"exact original in-memory placement restored "+aid)
   req(restored.actual_prop_collision_hit and restored.actual_receiver_collision_hit and abs(float(restored.get("actual_gap_along_prop_local_axis_m",100.0))-float(valid.actual_gap_along_prop_local_axis_m))<.002,"actual original sample restored "+aid)
  else:req(false,"no valid contact for controlled gap "+aid)
  rows.append(result)
 var report={"scope":"Detached original fictional source native dependency and collision-proxy seating integrity only; no physical real-world advice, live map, gameplay or hardware graphics. Prior genuine original prop contact samples not a full geometry or visual acceptance test.","engine":Engine.get_version_info().string,"display":DisplayServer.get_name(),"fixture_scene":root_path,"actual_resource_closure":closure,"actual_fixture_resource_errors":all_errors,"actual_collision_body_count":all_bodies.size(),"actual_required_original_context_nodes":context_rows,"checks":checks,"failed":fails.size(),"failure_labels":fails,"instances":rows}
 var f=FileAccess.open(output,FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close();print("DETACHED_FRONTAGE_SOURCE_INTEGRITY ",checks," checks ",fails.size()," failures");quit(2 if not fails.is_empty() else 0)
