extends SceneTree
const T="res://Office/Inbox/Filing/C-BOX_CONTAINER-001/C-BOX_CONTAINER-001.tscn"
const B="res://Office/Books/Original/C-BOOK_MAGAZINE-001/C-BOOK_MAGAZINE-001.tscn"
var failures=[];var count=0
func ck(v:bool,r:String):count+=1;if not v:failures.append(r)
func phys(f:PackedVector3Array,at:Vector3)->TriangleMesh:
 var g=f.duplicate();for i in range(g.size()):g[i]=(g[i]+at)*1000.
 var result=TriangleMesh.new();ck(result.create_from_faces(g),"actual native receiving triangles");return result
func intersect(t:TriangleMesh,a:Vector3,b:Vector3,k:int)->float:
 var h=t.intersect_segment(a,b);return -999. if h.is_empty() else float(h.position[k])
func vy(t:TriangleMesh,x:float,z:float,a:float,b:float)->float:return intersect(t,Vector3(x,a,z),Vector3(x,b,z),1)
func _initialize():call_deferred("verify")
func verify():
 var world=Node3D.new();root.add_child(world);var tray=load(T).instantiate();var register=load(B).instantiate();world.add_child(tray);world.add_child(register);register.position=Vector3(0,.01258,0)
 var comp=tray.find_children("*","MeshInstance3D");var comp_book=register.find_children("*","MeshInstance3D");ck(comp.size()==2 and comp_book.size()==2,"two independently rooted original native assemblies actually instantiate")
 var hash={};var paths={"tray":T,"book":B};for k in paths:hash[k]=FileAccess.get_sha256(paths[k]);ck(hash[k].length()==64,"actual source SHA for "+k)
 var readings={}
 for tier in ["Near","Far"]:
  var tn=tray.get_node(tier);var bn=register.get_node(tier);var tv=tn.mesh.get_faces();var bv=bn.mesh.get_faces();var tg=phys(tv,Vector3.ZERO);var bg=phys(bv,register.position);var bad=phys(bv,register.position+Vector3(0,.004,0));var wrong=phys(bv,register.position+Vector3(.105,0,0));var gaps=[];var wrongg=[]
  for x in [-55.5,55.5]:
   for z in [-65.,65.]:
    var a=vy(tg,x,z,39.,-3.);var b=vy(bg,x,z,1.,18.);var u=vy(bad,x,z,1.,23.);gaps.append(b-a);wrongg.append(u-a)
  ck(gaps.all(func(d):return abs(d)<.06),"original 4 actual register bottom supports sit on true tray pressed bead elevations "+tier)
  ck(wrongg.all(func(d):return abs(d-4.)<.06),"4mm wrong hovering prop fails all four stations "+tier)
  var booka: AABB=bn.mesh.get_aabb();var tbox: AABB=tn.mesh.get_aabb();var left_gap=intersect(tg,Vector3(0,31.8,0),Vector3(-151,31.8,0),0);var right_gap=intersect(tg,Vector3(0,31.8,0),Vector3(151,31.8,0),0)
  var inside=[];var outside=[]
  for x in [-55.5,55.5]:
   for z in [-65.,65.]:inside.append(vy(bg,x,z,95.,0.));outside.append(vy(wrong,x,z,95.,0.))
  var bx=booka.position.x*1000.;var be=booka.end.x*1000.;ck(bx>-76.0 and be<76. and -left_gap>113. and right_gap>113. and (bx-left_gap)>36. and (right_gap-be)>36.,"both exact side wires remain clear of authored book at its actual bound page envelope "+tier)
  ck(inside.all(func(q):return q>15.0) and outside[0]==-999. and outside[1]==-999.,"incorrect laterally displaced receiver no longer bears on both original rails "+tier)
  var proof={"native_mesh_sha256":{"book":FileAccess.get_sha256(bn.mesh.resource_path),"tray":FileAccess.get_sha256(tn.mesh.resource_path)},"four_actual_signed_gaps_mm":gaps,"four_wrong_hover_gaps_mm":wrongg,"paper_supports_centered_then_wrong_lateral_y_mm":[inside,outside],"side_wire_x_mm":[left_gap,right_gap],"exact_book_aabb_mm":[str(booka.position*1000),str(booka.size*1000)]};readings[tier]=proof
 ck(world.find_children("*","CollisionShape3D").size()==0,"assembled two inert props no new gameplay collision")
 print(JSON.stringify({"asset":"C-BOX_CONTAINER-001","receiving_document":"C-BOOK_MAGAZINE-001 original independent R1", "placement_source_y_mm":12.58,"scene_source_sha256":hash,"checks":count,"pass":failures.is_empty(),"failures":failures,"readings":readings,"scope":"actual Godot 4.8 source/compiled native pairs in isolated receiving host, not target GPU, runtime attach interaction, or an assembled map."}));world.free();quit(0 if failures.is_empty() else 1)
