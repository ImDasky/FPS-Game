extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():call_deferred("run")
func tris(mm:MeshInstance3D)->Array:
 var result=[]
 for si in range(mm.mesh.get_surface_count()):
  var a=mm.mesh.surface_get_arrays(si);var v=a[Mesh.ARRAY_VERTEX];var idx=a[Mesh.ARRAY_INDEX]
  for i in range(0,idx.size(),3):result.append(PackedVector3Array([mm.global_transform*v[idx[i]],mm.global_transform*v[idx[i+1]],mm.global_transform*v[idx[i+2]]]))
 return result
func hit(tt:Array,x:float,z:float,dir:float,start:float):
 var best=null;var d=INF
 for t in tt:
  var v=Geometry3D.ray_intersects_triangle(Vector3(x,start,z),Vector3(0,dir,0),t[0],t[1],t[2])
  if v!=null and absf(v.y-start)<d:
   best=v.y;d=absf(v.y-start)
 return best
func run():
 var n=load("res://D-GRATE-001.tscn").instantiate();root.add_child(n)
 await process_frame
 need(n.find_children("*","CollisionObject3D",true,false).is_empty() and n.find_children("*","CollisionShape3D",true,false).is_empty() and n.find_children("*","NavigationRegion3D",true,false).is_empty(),"visual-only scene zero collision/nav nodes")
 var host=n.meshes(n.get_node("Host"))[0];var metal=n.meshes(n.get_node("OriginalMetal"));need(metal.size()==2,"exact two original meshes")
 var body:MeshInstance3D;var ring:MeshInstance3D
 for mm in metal:
  if "ring" in mm.name.to_lower():ring=mm
  else:body=mm
 var H=tris(host);var B=tris(body);var R=tris(ring);var all=H+B+R
 need(H.size()==44 and B.size()==2644 and R.size()==192,"exact authored triangles")
 var material=host.get_surface_override_material(0) as StandardMaterial3D
 need(material!=null and material.uv1_world_triplanar and material.normal_enabled and material.ao_enabled,"actual shared concrete PBR")
 var src=JSON.parse_string(FileAccess.get_file_as_string("res://donor_manifest.json"));var hits=0;var contacts=0;var native_seats=0;var wrong_hover=0;var solid_block=0
 var box=MeshInstance3D.new();var bm=BoxMesh.new();bm.size=Vector3(.137,.018,.508);box.mesh=bm;box.position=Vector3(.15,-.01,-2);root.add_child(box);var wrong=tris(box)
 for row in src.actual_aperture_rays:
  var x=.15+row.xy_m[0];var z=-2-row.xy_m[1];var v=hit(all,x,z,-1,.2)
  need(v!=null and absf(v+.116)<.00001,"actual new visual invert")
  if v!=null and absf(v+.116)<.00001:hits+=1
  var w=hit(wrong+all,x,z,-1,.2);if w!=null and w>-.02:solid_block+=1
 for sx in [-1,1]:
  for y in [-.24,-.12,0.,.12,.24]:
   var x=.15+sx*.081;var z=-2-y;var lo=hit(R,x,z,1,-.2);var hi=hit(H,x,z,-1,.2)
   need(lo!=null and hi!=null and absf(lo-hi)<.00001,"actual detached side seat");if lo!=null and hi!=null and absf(lo-hi)<.00001:contacts+=1
  for xx in [-.05,-.025,0.,.025,.05]:
   var x=.15+xx;var z=-2-sx*.268;var lo=hit(R,x,z,1,-.2);var hi=hit(H,x,z,-1,.2)
   need(lo!=null and hi!=null and absf(lo-hi)<.00001,"actual detached end seat");if lo!=null and hi!=null and absf(lo-hi)<.00001:contacts+=1
 body.position.y+=.026;var raised=tris(body);body.position.y-=.026
 for row in src.physical_seats:
  var x=.15+row.xy_m[0];var z=-2-row.xy_m[1];var lo=hit(B,x,z,1,-.2);var hi=hit(R,x,z,-1,.2);var w=hit(raised,x,z,1,-.2)
  need(lo!=null and hi!=null and absf(lo-hi)<.00001,"original metal seat")
  if lo!=null and hi!=null and absf(lo-hi)<.00001:native_seats+=1
  if w!=null and hi!=null and absf(w-hi-.026)<.00001:wrong_hover+=1
 need(hits==190 and contacts==20 and native_seats==52 and wrong_hover==52 and solid_block==190,"all real positives and diagnostic negative controls")
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"host_tris":H.size(),"metal_tris":[B.size(),R.size()],"open_invert_hits":hits,"new_host_ring_contacts":contacts,"original_metal_seats":native_seats,"wrong_float":wrong_hover,"wrong_solid_blocked":solid_block,"scope":"native detached actual art triangle rays not production collider/nav, no game graphics or real design"}))
 quit(0 if fails.is_empty() else 1)
