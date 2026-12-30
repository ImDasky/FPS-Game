extends SceneTree
var gates=0
var fails=[]
func ck(ok:bool,l:String)->void:
 if ok:gates+=1
 else:fails.append(l)
func face_ray(m:MeshInstance3D,origin:Vector3,dir:Vector3)->Variant:
 var faces=m.mesh.get_faces()
 var best=10.
 var hit=null
 for i in range(0,faces.size(),3):
  var q=Geometry3D.ray_intersects_triangle(origin,dir,m.to_global(faces[i]),m.to_global(faces[i+1]),m.to_global(faces[i+2]))
  if q!=null and q.distance_to(origin)<best:best=q.distance_to(origin);hit=q
 return hit
func verify()->void:
 var scene=load("res://hawthornfold_r2/PF_Map001_HawthornfoldR2ActualReceiver.tscn").instantiate();root.add_child(scene);await process_frame;await physics_frame;await physics_frame
 var art=scene.get_node("Decoration");var wall=scene.get_node("ActualWallVisual0");var orig=scene.get_node("OriginalWallCollision")
 var reg=JSON.parse_string(FileAccess.get_file_as_string("res://hawthornfold/Hawthornfold-physical-register.json"))
 ck(orig.get_node("SplayedUpperBacking").shape is ConvexPolygonShape3D,"actual original native receiver unchanged")
 ck(art.find_children("*","CollisionObject3D",true,false).is_empty() and art.find_children("*","Light3D",true,false).is_empty(),"above-eye noninteracting inert closed artwork")
 var counts={}
 for tier in ["Near","Far"]:
  var meshes=art.get_node(tier).find_children("*","MeshInstance3D",true,false);ck(meshes.size()==3,"three native material roles "+tier);var alltri=0;var mount=null;var curve=null;var trim=null
  for m:MeshInstance3D in meshes:
   var key=""
   for i in ["DecorativeCurve","FormedJointAndEndEdges","MountingClipAndPads"]:
    if String(m.name).begins_with(i):key=i
   ck(not key.is_empty(),"expected role")
   if key=="MountingClipAndPads":mount=m
   if key=="DecorativeCurve":curve=m
   if key=="FormedJointAndEndEdges":trim=m
   var a=m.mesh.surface_get_arrays(0);var n=int(a[Mesh.ARRAY_INDEX].size()/3);alltri+=n
   var want=int(reg.actual_tiers[tier].roles[key if tier=="Near" else key+".001"])
   ck(n==want,"exact triangle count "+key+tier)
   ck(a[Mesh.ARRAY_VERTEX].size()==a[Mesh.ARRAY_NORMAL].size() and a[Mesh.ARRAY_TEX_UV].size()==a[Mesh.ARRAY_VERTEX].size() and a[Mesh.ARRAY_TEX_UV2].size()==a[Mesh.ARRAY_VERTEX].size() and a[Mesh.ARRAY_TANGENT].size()==a[Mesh.ARRAY_VERTEX].size()*4,"native real geometry attributes")
   ck(m.visibility_range_begin==(0. if tier=="Near"else 12.) and m.visibility_range_end==(12. if tier=="Near"else 0.),"matched LOD profile")
   var mat=m.get_surface_override_material(0)
   for img in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture,mat.metallic_texture,mat.ao_texture]:
    ck(img!=null and img.get_width()==768 and img.get_height()==384 and img.resource_path.begins_with("res://hawthornfold_r2/finish/Hawthornfold_R2_"),"native exact new 768x384 registered five coating channels")
   ck(mat.normal_enabled and mat.normal_scale>.90 and mat.normal_scale<=1.0 and mat.ao_enabled,"actual five-channel R2 material and revised exact role normal responses")
  counts[tier]=alltri
  for xp in [-.47,.055]:
   for dx in [-.014,-.005,.005,.014]:
    for y in [-.040,-.020,.020,.040]:
     var q=Vector3(xp+dx,y,-.03)+art.position
     var a=face_ray(mount,q,Vector3(0,0,1))
     var ww=face_ray(wall,Vector3(q.x,q.y,.7),Vector3(0,0,-1))
     ck(a!=null and ww!=null and absf(a.z-ww.z)<.00025,"actual original native visual seat "+tier)
     var query=PhysicsRayQueryParameters3D.create(Vector3(q.x,q.y,.75),Vector3(q.x,q.y,-.05),2)
     var native=scene.get_world_3d().direct_space_state.intersect_ray(query)
     ck(not native.is_empty() and absf(native.position.z-.25)<.00015,"unchanged original native collision receiver")
  for i in range(15):
   var ang=float(i)*PI/28.;var q=Vector3(.245+.165*sin(ang),.165*(1-cos(ang)),.22)+art.position
   var a=face_ray(curve,q,Vector3(0,0,-1));ck(a!=null and a.z-art.position.z>.092,"actual native curve arc surface "+tier)
  for x in [-.634,.20]:
   var q=Vector3(x,0,.25)+art.position;var a=face_ray(curve,q,-Vector3.BACK);var b=face_ray(trim,q,-Vector3.BACK)
   ck(a!=null and b!=null and b.z-a.z>.0006,"actual raised native decorative trim "+tier)
 var out={"engine":Engine.get_version_info().string,"status":"PASS" if fails.is_empty()else "FAIL","checks":gates,"failures":fails,"triangles":counts,"scope":"Native imported exact near/far render meshes and original receiver mesh + unchanged stock physical collision. No graphics/performance or actual equipment function. Above-eye fixed art deliberately has no collision."}
 var f=FileAccess.open("res://hawthornfold-r2-native.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "));print("HAWTHORNFOLD ",gates," ",fails.slice(0,8));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("verify")
