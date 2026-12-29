extends SceneTree
func _initialize():call_deferred("go")
func go():
 var v=load("res://Map001/Props/B-STREETLIGHT-001/PF_ThornmerePassageStreetLight.tscn").instantiate();root.add_child(v);for i in 5:await physics_frame
 var m=v.get_node("Near_enamel").mesh;var q=m.get_faces();var verts=PackedVector3Array();verts.resize(q.size());for i in q.size():verts[i]=q[i]*1000.
 var tri=TriangleMesh.new();tri.create_from_faces(verts);var sp=v.get_world_3d().direct_space_state;var hits=[]
 for j in 32:
  var a=(j+.231)*TAU/32.;var p=Vector3(.13*cos(a),1.66,.13*sin(a));var t=Vector3(0,1.66,0);var vhit=tri.intersect_segment(p*1000.,t*1000.);var ph=sp.intersect_ray(PhysicsRayQueryParameters3D.create(p,t));hits.append([j,ph.get("position",Vector3(-1,-1,-1)),vhit.get("position",Vector3(-1,-1,-1))*.001, ph.position.distance_to(vhit.position*.001)*1000. if not ph.is_empty() and not vhit.is_empty() else 999]);
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(hits,"  ")+"\n");f.close();print("PROBE_SHAFT ",hits);v.free();quit()
