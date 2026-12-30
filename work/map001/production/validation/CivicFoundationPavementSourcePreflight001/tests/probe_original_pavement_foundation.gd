extends SceneTree
func verts(p:Node3D,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for m:MeshInstance3D in p.find_children("*","MeshInstance3D",true,false):
  if m.mesh==null:continue
  if tier=="Near" and m.visibility_range_begin>0.0:continue
  if tier=="Far" and m.visibility_range_end>0.0:continue
  for v in m.mesh.get_faces():out.append(m.to_global(v))
 return out
func hits(v:PackedVector3Array,p:Vector2,axis:int)->Array[float]:
 var out:Array[float]=[];var i=1 if axis==0 else 0;var j=1 if axis==2 else 2
 for k in range(0,v.size(),3):
  var a=Vector2(v[k][i],v[k][j]);var b=Vector2(v[k+1][i],v[k+1][j]);var c=Vector2(v[k+2][i],v[k+2][j]);var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(b-a).cross(p-a)/d
  if s>=-.000001 and t>=-.000001 and s+t<=1.000001:out.append(v[k][axis]+s*(v[k+1][axis]-v[k][axis])+t*(v[k+2][axis]-v[k][axis]))
 return out
func run()->void:
 var p=load("res://PF_FoundationDraftActualReceiver.tscn").instantiate();root.add_child(p);await process_frame
 var results=[]
 for case in [{"id":"A-FND003+D-SIDEWALK001 straight","base":"003_0","walk":"StraightWalk","xs":[.20,.70,1.30,1.80]},{"id":"A-FND002+D-SIDEWALK001 existing front corner leg only","base":"002_0","walk":"CornerWalk","xs":[19.55,19.65,19.80,19.90,19.98]}]:
  var r={"id":case.id,"actual_mixed_tier_results":{}}
  for ft in ["Near","Far"]:
   var base=verts(p.get_node(case.base),ft)
   for wt in ["Near","Far"]:
    var walk=verts(p.get_node(case.walk),wt);var rows=[];var tops=[]
    for x in case.xs:
     for y in [-.001,-.003,-.005,-.010,-.020,-.040,-.060,-.080,-.100,-.120,-.140]:
      var a=hits(base,Vector2(x,y),2);var b=hits(walk,Vector2(x,y),2)
      var ar=a.filter(func(z):return z>.17 and z<.35);var br=b.filter(func(z):return z>.17 and z<.35)
      var gap=(br.min()-ar.max())*1000 if not ar.is_empty() and not br.is_empty() else null
      rows.append({"x":x,"y":y,"actual_foundation_forward_max_z":ar.max() if not ar.is_empty() else null,"actual_walk_rear_min_z":br.min() if not br.is_empty() else null,"actual_gap_mm":gap})
     for z in [.23,.24,.247,.250,.253,.260,.270,.290]:
      var a=hits(base,Vector2(x,z),1);var b=hits(walk,Vector2(x,z),1)
      tops.append({"x":x,"z":z,"actual_foundation_top_y":a.max() if not a.is_empty() else null,"actual_walk_top_y":b.max() if not b.is_empty() else null})
    r.actual_mixed_tier_results[ft+"/"+wt]={"foundation_actual_triangles":base.size()/3,"walk_actual_triangles":walk.size()/3,"actual_shallow_interface_profiles":rows,"actual_top_source_rays":tops}
  results.append(r)
 var out={"scope":"Actual prior exact installed foundation and original D-SIDEWALK001 source native triangular receiver fit, all mixed tiers, entirely read-only. Corner front source leg only; no invented additional side sidewalk or live map.","actual_native_cases":results}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));f.close();print("FOUNDATION_PAVEMENT_JUNCTION_PROBE ",results.size());quit()
func _initialize()->void:call_deferred("run")
