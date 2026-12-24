extends SceneTree
# Optional receiving test. Supply the unchanged table wrapper (+ two GLBs + its existing script)
# at its original resource roots. It belongs to C-TABLE-001, not a second ledger deliverable.
const B="res://StudyFixtures/Casebound/C-BOOK_MAGAZINE-001.tscn"
const T="res://C-TABLE-001.tscn"
var revision="C-BOOK_MAGAZINE-001-R1"
func _initialize():call_deferred("run")
func verts(node):
 var all=PackedVector3Array()
 for n in [node]+node.find_children("*","MeshInstance3D",true,false):
  if not n is MeshInstance3D or n.mesh==null:continue
  for v in n.mesh.get_faces():all.push_back((n.global_transform*v)*1000.)
 return all
func sample(tr:TriangleMesh,x:float,z:float,y0:float,y1:float):
 var r=tr.intersect_segment(Vector3(x,y0,z),Vector3(x,y1,z));return null if r.is_empty() else r.position.y
func run():
 var t=load(T).instantiate();root.add_child(t);var b=load(B).instantiate();root.add_child(b)
 b.rotation.y=.31;b.position=Vector3(.121,.745,-.074)
 await physics_frame;await physics_frame
 var faces=verts(t.get_node("Near"));var g=TriangleMesh.new();g.create_from_faces(faces)
 var p=PhysicsRayQueryParameters3D.new();p.collision_mask=1;var ss=t.get_world_3d().direct_space_state
 var checks={};var render_y=[];var collision_y=[];var mm_xz=[];var delta=[]
 for point in [Vector2(-23,-16),Vector2(-23,56),Vector2(32,-16),Vector2(32,56)]:
  var w=b.global_transform*Vector3(point.x*.001,0,point.y*.001);mm_xz.append([w.x*1000.,w.z*1000.])
  var rr=sample(g,w.x*1000.,w.z*1000.,900.,680.);render_y.append(rr)
  p.from=Vector3(w.x,.9,w.z);p.to=Vector3(w.x,.68,w.z);var hh=ss.intersect_ray(p);collision_y.append(null if hh.is_empty() else hh.position.y*1000.)
 checks["actual_table_four_visual_supports"]=render_y.all(func(y):return y!=null and y>730 and y<760)
 checks["actual_table_four_Jolt_supports"]=collision_y.all(func(y):return y!=null and y>743.5 and y<746.5)
 var ordered=render_y.duplicate();ordered.sort();var target=.5*(ordered[1]+ordered[2])
 b.position.y=target/1000.;var ledger_mesh=TriangleMesh.new();ledger_mesh.create_from_faces(verts(b.get_node("Near")))
 for i in range(mm_xz.size()):
  var foot=sample(ledger_mesh,mm_xz[i][0],mm_xz[i][1],target-2.5,target+3.2);delta.append(null if foot==null else foot-render_y[i])
 checks["actual_book_board_seats_on_visual_table"]=delta.all(func(v):return v!=null and abs(v)<.30)
 var edge=sample(g,580.,175.,900.,680.);checks["outside_real_table_edge_rejects_support"]=edge==null
 var float_gaps=[];b.position.y+=.004;var lifted=TriangleMesh.new();lifted.create_from_faces(verts(b.get_node("Near")))
 for i in range(mm_xz.size()):float_gaps.append(sample(lifted,mm_xz[i][0],mm_xz[i][1],target-1.,target+7.5)-render_y[i])
 checks["wrong_floating_book_fails"]=float_gaps.all(func(y):return abs(y-4.0)<.30)
 var result={"asset":revision,"native_mode":"headless Godot 4.8/Jolt; actual C-TABLE-001 wrapper + exact meshes required","table_visual_triangle_count":faces.size()/3,"checks":checks,"world_xz_samples_mm":mm_xz,"render_surface_y_mm":render_y,"collision_top_y_mm":collision_y,"ledger_y_on_table_mm":target,"actual_board_gap_mm":delta,"deliberate_wrong_board_gap_mm":float_gaps,"excluded":"No claim about source art quality, live player movement, target graphical pixels, broad map placement or runtime performance."}
 print(JSON.stringify(result));var ok=checks.values().all(func(v):return v==true);b.free();t.free();quit(0 if ok else 1)
