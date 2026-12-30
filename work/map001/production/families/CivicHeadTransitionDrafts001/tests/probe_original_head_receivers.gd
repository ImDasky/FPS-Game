extends SceneTree
func tris(p:Node3D,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for m:MeshInstance3D in p.find_children("*","MeshInstance3D",true,false):
  if m.mesh==null:continue
  var path=str(p.get_path_to(m))
  # Original directly authored Near/Far and inherited native pieces. Match visible source tier.
  var lower=path.to_lower()
  if tier=="Near" and (lower.contains("/far/") or lower.begins_with("far/") or lower.contains("lod1")):continue
  if tier=="Far" and (lower.contains("/near/") or lower.begins_with("near/") or lower.contains("lod0")):continue
  if tier=="Near" and m.visibility_range_begin>0.0:continue
  if tier=="Far" and m.visibility_range_end>0.0:continue
  for v in m.mesh.get_faces():out.append(m.to_global(v))
 return out
func planar(v:PackedVector3Array,p:Vector2,axis:int)->Array[float]:
 var out:Array[float]=[];var i=1 if axis==0 else 0;var j=1 if axis==2 else 2
 for k in range(0,v.size(),3):
  var a=Vector2(v[k][i],v[k][j]);var b=Vector2(v[k+1][i],v[k+1][j]);var c=Vector2(v[k+2][i],v[k+2][j]);var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(b-a).cross(p-a)/d
  if s>=-.000001 and t>=-.000001 and s+t<=1.000001:out.append(v[k][axis]+s*(v[k+1][axis]-v[k][axis])+t*(v[k+2][axis]-v[k][axis]))
 return out
func run()->void:
 var room=Node3D.new();root.add_child(room)
 var p=load("res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn").instantiate();room.add_child(p);p.position=Vector3(0,0,-4)
 var c=load("res://assets/map001/architecture/A-CEILING-002/PF_URB_MerrinRoundServiceCeiling_002.tscn").instantiate();room.add_child(c);c.position=Vector3(0,3,-4)
 var f=load("res://assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn").instantiate();room.add_child(f)
 await process_frame
 var rows={}
 for wt in ["Near","Far"]:
  var pv=tris(p,wt);var fv=tris(f,wt)
  for ct in ["Near","Far"]:
   var cv=tris(c,ct);var rec={"actual_partition_triangles":pv.size()/3,"actual_facade_triangles":fv.size()/3,"actual_ceiling_triangles":cv.size()/3,"partition_skin_samples":[],"facade_rear_head_samples":[]}
   for x in [.2,.7,1.3,1.8]:
    for z in [.0065,.04,.10,.141]:
     var a=planar(pv,Vector2(x,-4+z),1);var b=planar(cv,Vector2(x,-4+z),1)
     rec.partition_skin_samples.append({"x":x,"z":z,"walltop":a.max() if not a.is_empty() else null,"ceilingbottom":b.min() if not b.is_empty() else null,"delta_mm":(b.min()-a.max())*1000 if not a.is_empty() and not b.is_empty() else null})
   for x in [.20,.70,1.30,1.80,2.20,2.70,3.30,3.80]:
    for y in [2.91,2.96,2.98,2.995]:
     var w=planar(fv,Vector2(x,y),2)
     var below=planar(cv,Vector2(x,-.02),1);var above=planar(cv,Vector2(x,-.06),1);var more=planar(cv,Vector2(x,-.10),1)
     rec.facade_rear_head_samples.append({"x":x,"y":y,"actual_wall_rear_z":w.min() if not w.is_empty() else null,"actual_ceiling_underside_at_inner_20mm":below.min() if not below.is_empty() else null,"actual_ceiling_underside_at_inner_60mm":above.min() if not above.is_empty() else null,"actual_ceiling_underside_at_inner_100mm":more.min() if not more.is_empty() else null})
   rows[wt+"/"+ct]=rec
 var out={"scope":"Actual original native exact partition/ceiling and external facade rear head source mesh triangle probe, unchanged detached local fixture. All mixed LODs. No existing gate reinterpretation or room closure claim.","actual_mixed_tier_probes":rows}
 var ff=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);ff.store_string(JSON.stringify(out,"  "));ff.close();print("HEAD_RECEIVERS_ACTUAL ",rows.size());quit()
func _initialize()->void:call_deferred("run")
