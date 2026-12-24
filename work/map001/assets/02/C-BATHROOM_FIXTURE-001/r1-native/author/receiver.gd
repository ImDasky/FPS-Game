extends SceneTree
const W="res://map001/architecture/A-WALL-002/A-WALL-002.tscn"
func _initialize():call_deferred("run")
func run():
 var w=load(W).instantiate();root.add_child(w);await process_frame
 var centres=[Vector2(.75,.64),Vector2(1.49,.64),Vector2(2.25,.64),Vector2(3.2,.64)]
 var pp=[];var result=PackedFloat32Array();var counts=PackedInt32Array()
 for centre in centres:
  for dx in [-.117,.117]:
   for offx in [-.051,-.0255,0.,.0255,.051]:
    for offy in [-.016,0.,.016]:
     pp.append(centre+Vector2(dx+offx,.145+offy));result.append(-999.);counts.append(0)
 for mesh in w.get_node("Near").find_children("*","MeshInstance3D",true,false):
  var ff=mesh.mesh.get_faces()
  for i in range(0,ff.size(),3):
   var p0:Vector3=mesh.global_transform*ff[i];var p1:Vector3=mesh.global_transform*ff[i+1];var p2:Vector3=mesh.global_transform*ff[i+2]
   if maxf(maxf(p0.y,p1.y),p2.y)<.76 or minf(minf(p0.y,p1.y),p2.y)>.81:continue
   var a=Vector2(p0.x,p0.y);var b=Vector2(p1.x,p1.y)-a;var c=Vector2(p2.x,p2.y)-a;var det=b.cross(c)
   if abs(det)<.000000001:continue
   for j in range(pp.size()):
    var pt=pp[j]-a;var u=pt.cross(c)/det;var v=b.cross(pt)/det
    if u < -.000001 or v < -.000001 or u+v>1.000001:continue
    var z=p0.z+(p1.z-p0.z)*u+(p2.z-p0.z)*v;result[j]=maxf(result[j],z);counts[j]+=1
 var out=[]
 for i in range(centres.size()):
  var depths=result.slice(i*30,(i+1)*30);var hits=counts.slice(i*30,(i+1)*30);var lo=depths[0];var hi=depths[0];var min_hits=hits[0];for n in range(30):lo=minf(lo,depths[n]);hi=maxf(hi,depths[n]);min_hits=mini(min_hits,hits[n])
  out.append({"nominal_origin_xy_m":str(centres[i]),"native_minimum_hits":min_hits,"real_seating_z_m":hi,"under_pad_depth_mm":1000*(hi-lo),"near_surface_30_depths_m":Array(depths),"no_gap_over_2mm":min_hits>0 and hi-lo<.002})
 print(JSON.stringify({"asset":"C-BATHROOM_FIXTURE-001","receiver":"original held A-WALL-002 V7 near visual geometry, no changes","placements":out,"scope":"Two actual casting pad footprints at ordinary washbasin seating height. Reject seats with gaps exceeding 2 mm; detached placement guide, not gameplay or acceptance of wall."}));w.free();quit()
