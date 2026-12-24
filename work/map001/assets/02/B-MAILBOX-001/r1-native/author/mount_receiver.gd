extends SceneTree
# Execute inside the existing restored receiver project only. No wall or game edits.
const WALL="res://map001/architecture/A-WALL-002/A-WALL-002.tscn"
func _initialize():call_deferred("run")
func run():
 var packed=load(WALL);var wall=packed.instantiate();root.add_child(wall);await process_frame
 var centres=[Vector2(.75,1.22),Vector2(2.25,1.22)]
 var pts=[];var front=PackedFloat32Array();var counts=PackedInt32Array()
 # Actual four Fenside mount pads: full 24x38mm each. Samples: centre + four 8x13mm corner offsets.
 for o in centres:
  for px in [-.143,.143]:
   for py in [.059,.310]:
    for off in [Vector2.ZERO,Vector2(-.008,-.013),Vector2(-.008,.013),Vector2(.008,-.013),Vector2(.008,.013)]:
     pts.append(o+Vector2(px,py)+off);front.append(-2.);counts.append(0)
 for n in wall.get_node("Near").find_children("*","MeshInstance3D",true,false):
  var face:PackedVector3Array=n.mesh.get_faces()
  for i in range(0,face.size(),3):
   var p0:Vector3=n.global_transform*face[i];var p1:Vector3=n.global_transform*face[i+1];var p2:Vector3=n.global_transform*face[i+2]
   if maxf(maxf(p0.y,p1.y),p2.y)<1.25 or minf(minf(p0.y,p1.y),p2.y)>1.55:continue
   var a=Vector2(p0.x,p0.y);var b=Vector2(p1.x,p1.y)-a;var c=Vector2(p2.x,p2.y)-a;var det:float=b.cross(c)
   if abs(det)<.00000001:continue
   for j in range(pts.size()):
    var v:Vector2=pts[j]-a;var u=v.cross(c)/det;var vv=b.cross(v)/det
    if u<-.000001 or vv<-.000001 or u+vv>1.000001:continue
    var z=p0.z+(p1.z-p0.z)*u+(p2.z-p0.z)*vv;front[j]=maxf(z,front[j]);counts[j]+=1
 var out=[]
 for i in range(2):
  var d=front.slice(20*i,20*(i+1));var n=counts.slice(20*i,20*(i+1));var small=d[0];var large=d[0];var min_hit=n[0];var pts_mm=[]
  for k in range(20):small=minf(d[k],small);large=maxf(d[k],large);min_hit=mini(n[k],min_hit);pts_mm.append(d[k]*1000.)
  out.append({"receiver_origin_xy_m":str(centres[i]),"reference_seat_metres":large,"low_to_high_seat_spread_mm":1000*(large-small),"per_pad_frontmost_samples_mm":pts_mm,"minimum_native_triangle_crossings":min_hit,"scope_gate_spread_under_2mm":min_hit>0 and (large-small)<.002})
 print(JSON.stringify({"asset":"B-MAILBOX-001","receiver":"A-WALL-002 V7 held original wall actual near mesh","locations":out,"note":"20 true wall projections per placement against the measured four pad montage; visual fit guide only. Do not place at nominal z=0 or treat this as live map/collision/approved wall."}));wall.free();quit()
