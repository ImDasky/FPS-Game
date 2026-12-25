extends SceneTree
## Shared detached native receiving test of two actual imported scenes, not renderer output.
const WALL="res://map001/architecture/A-WALL-002/A-WALL-002.tscn"
const CANOPY="res://ArchivalShop/Street/Test/B-AWNING-001/B-AWNING-001.tscn"
var checked:=0
var bad:Array=[]
func gate(p:bool,tag:String):
 checked+=1
 if not p:bad.append(tag)
func _initialize():call_deferred("run")
func wall_tris(node:Node3D)->TriangleMesh:
 var f=PackedVector3Array()
 for m in node.find_children("*","MeshInstance3D",true,false):
  for p in m.mesh.get_faces():f.append(1000.*(m.global_transform*p))
 var tree=TriangleMesh.new();gate(tree.create_from_faces(f),"wall tree")
 return tree
func canopy_tris(m:MeshInstance3D)->TriangleMesh:
 var f=PackedVector3Array()
 for p in m.mesh.get_faces():f.append(1000.*(m.global_transform*p))
 var tree=TriangleMesh.new();gate(tree.create_from_faces(f),"canopy tree")
 return tree
func run():
 var wp=load(WALL);var ap=load(CANOPY)
 gate(wp is PackedScene and ap is PackedScene,"actual independent props loaded")
 if not bad.is_empty():push_error(str(bad));quit(1);return
 var wall=wp.instantiate();var canopy=ap.instantiate();root.add_child(wall);root.add_child(canopy);await process_frame
 var pinned=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TALLO_DENSE_RECEIPT")))
 var seat=pinned.candidates[0];var cols=seat["true_basis_[x_y_z_columns]"];var basis=Basis(Vector3(cols[0][0],cols[0][1],cols[0][2]),Vector3(cols[1][0],cols[1][1],cols[1][2]),Vector3(cols[2][0],cols[2][1],cols[2][2]))
 var orig=Vector3(seat.nominal_xy_mm[0],seat.nominal_xy_mm[1],seat.no_penetration_origin_z_mm)*.001
 var datum=Transform3D(basis,orig);var wt=wall_tris(wall.get_node("Near"))
 var result={}
 for mode in ["exact","lifted_6mm","sunk_6mm"]:
  var at=datum;at.origin.z+=.006 if mode=="lifted_6mm" else (-.006 if mode=="sunk_6mm" else .0)
  canopy.transform=at
  var runs={}
  for tier in ["Near","Far"]:
   var ct=canopy_tris(canopy.get_node(tier));var gap=[];var depths=[];var miss=0;var by_pad=[]
   for off in [-1167.,-400.,400.,1167.]:
    var hits=[]
    for ix in range(11):
     for iy in range(33):
      var x=off-28.5+ix*57./10.;var y=103.+iy*381./32.;var anchor=1000.*(datum*Vector3(x/1000.,y/1000.,0.))
      var start=Vector3(anchor.x,anchor.y,120.);var end=Vector3(anchor.x,anchor.y,-170.)
      var w=wt.intersect_segment(start,end);var c=ct.intersect_segment(end,start)
      if w.is_empty() or c.is_empty():miss+=1;continue
      var d=c.position.z-w.position.z;hits.append(d);gap.append(d);depths.append(c.position.z-anchor.z)
    if not hits.is_empty():by_pad.append([hits.min(),hits.max()])
   gate(miss==0 and gap.size()==1452 and by_pad.size()==4,mode+tier+" all actual intersected")
   if gap.size()>0:
    if mode=="exact":gate(gap.min()>-.045 and gap.max()<2.045,mode+tier+" seat")
    if mode=="lifted_6mm":gate(gap.min()>5.955,mode+tier+" wrong hover rejected")
    if mode=="sunk_6mm":gate(gap.max()< -3.955,mode+tier+" wrong penetration rejected")
    runs[tier]={"probes":gap.size(),"misses":miss,"surface_to_surface_gap_mm":[gap.min(),gap.max()],"actual_backplane_minus_nominal_mm":[depths.min(),depths.max()],"per_pad_gap_min_max_mm":by_pad}
  result[mode]=runs
 var output={"asset":"B-AWNING-001","original_wall":"A-WALL-002 held V7","method":"Actual relocated native scenes in one fresh Godot host; opposed imported triangles, physical sampled backing/receiver. 4 x 11 x 33 staggered interior stations per tier per treatment; actual surface, not nominal envelope. No renderer or full-game claims.","godot":Engine.get_version_info().string,"checks":checked,"failures":bad,"pass":bad.is_empty(),"sha256":{"wall_native":FileAccess.get_sha256(WALL),"canopy_native":FileAccess.get_sha256(CANOPY)},"results":result};print(JSON.stringify(output));wall.free();canopy.free();quit(0 if bad.is_empty() else 1)
