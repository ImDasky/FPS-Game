extends SceneTree
func hits(v:PackedVector3Array,p:Vector2,axis:int)->Array[float]:
 var out:Array[float]=[];var i=1 if axis==0 else 0;var j=1 if axis==2 else 2
 for k in range(0,v.size(),3):
  var a=Vector2(v[k][i],v[k][j]);var b=Vector2(v[k+1][i],v[k+1][j]);var c=Vector2(v[k+2][i],v[k+2][j]);var det=(b-a).cross(c-a)
  if absf(det)<1e-12:continue
  var s=(p-a).cross(c-a)/det;var t=(b-a).cross(p-a)/det
  if s>=-0.00001 and t>=-0.00001 and s+t<=1.00001:out.append(v[k][axis]+s*(v[k+1][axis]-v[k][axis])+t*(v[k+2][axis]-v[k][axis]))
 return out
func floor_tris(walks:Array,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for p in walks:
  for m:MeshInstance3D in p.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for pt in m.mesh.get_faces():out.append(m.to_global(pt))
 return out
func run()->void:
 var container=Node3D.new();root.add_child(container);var walks=[]
 for i in range(3):
  var w=load("res://D-SIDEWALK-001.tscn").instantiate();container.add_child(w);w.position=Vector3(0,0,4-i*4);walks.append(w)
 var stock={}
 for tier in ["Near","Far"]:stock[tier]=floor_tris(walks,tier)
 var r=[]
 for center in [-1.15,-1.25,-1.35,-1.45,-1.55,-1.65,-1.75,-1.85,-1.95,-2.05]:
  var measurements=[];var failures=0;var lo=INF;var hi=-INF
  for sx in [-1.0,1.0]:
   for sz in [-1.0,1.0]:
    for off in [Vector2.ZERO,Vector2(.008,.006),Vector2(-.008,-.006)]:
     var x=1.63+sx*.225+off.x;var z=center+sz*.58+off.y
     for tier in ["Near","Far"]:
      var h=hits(stock[tier],Vector2(x,z),1);var g=(.10-h.max())*1000.0 if not h.is_empty() else INF
      var ok=is_finite(g) and g>=-2.2 and g<=.75;failures+=int(not ok)
      lo=minf(lo,g);hi=maxf(hi,g)
      measurements.append({"foot_x":x,"foot_z":z,"tier":tier,"actual_source_seat_gap_mm":g,"pass":ok})
  r.append({"candidate_center_z":center,"actual_gap_range_mm":[lo,hi],"unchanged_source_threshold_failure_count":failures,"actual_source_samples":measurements})
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Read-only actual original source grade candidate locations with same predeclared exact foot geometry and unchanged seat tolerance. No original receiver or asset changes.","actual_vendor_placement_candidates":r},"  "));f.close();print("FLORIST_RACK_GRADE_PROBE ",r.size());quit()
func _initialize()->void:call_deferred("run")
