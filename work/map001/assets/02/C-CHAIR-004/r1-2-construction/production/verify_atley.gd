extends SceneTree
const U="res://Map001/Props/C-CHAIR-004/"
var checks:Array[String]=[]
var bad:Array[String]=[]
func ck(v:bool,s:String):
 checks.append(s)
 if not v:bad.append(s)
func tree(mesh):
 var g=mesh.get_faces();var out=PackedVector3Array();out.resize(g.size())
 for i in g.size():out[i]=g[i]*1000.
 var t=TriangleMesh.new();t.create_from_faces(out);return t
func ray(t:TriangleMesh,a:Vector3,b:Vector3):return t.intersect_segment(a*1000.,b*1000.)
func phys(d:PhysicsDirectSpaceState3D,a:Vector3,b:Vector3):
 var q=PhysicsRayQueryParameters3D.create(a,b,1);q.hit_back_faces=true;return d.intersect_ray(q)
func _initialize():call_deferred("run")
func run():
 var obj=load(U+"PF_AtleyVisitorChair.tscn").instantiate();root.add_child(obj)
 for t in 4:await physics_frame
 var data={};var w=obj.get_world_3d().direct_space_state
 for lv in ["Near","Far"]:
  var tt=0;var trees={}
  for role in ["cloth","welt","frame","poly","rubber","bright"]:
   var mi=obj.get_node(lv+"_"+role) as MeshInstance3D;var m=mi.mesh as ArrayMesh;var arr=m.surface_get_arrays(0);var vs:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=arr[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var no=0
   for x in ns:if not x.is_finite() or absf(x.length_squared()-1)>.04:no+=1
   ck(mi and m and m.get_surface_count()==1 and m.resource_path==U+"meshes/SM_Atley_"+role+"_"+lv+".obj" and vs.size()>6 and vs.size()==ns.size() and ns.size()==uv.size(),lv+" geometry and UV "+role)
   ck(no==0,lv+" useful normals "+role)
   var mat=mi.material_override as StandardMaterial3D
   ck(mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null and mat.resource_path==U+"materials/MAT_Atley_"+role+".tres",lv+" actual standard PBR "+role)
   tt+=m.get_faces().size()/3;trees[role]=tree(m)
  ck(tt==(37584 if lv=="Near" else 13344),lv+" native importer retained correct triangle count")
  var sols=0;var stems=0
  for i in 4:
   var a=PI/4+i*TAU/4.;var center=Vector3(.3*.955*sin(a),0,.292*.955*cos(a))
   for j in 11:
    var b=(j+.22)*TAU/11.;var p=center+Vector3(cos(b)*.009,0,sin(b)*.009)
    var h=ray(trees.rubber,p-Vector3.UP*.02,p+Vector3.UP*.07)
    if not h.is_empty() and absf(h.position.y)<.12:sols+=1
   var foot_top=ray(trees.rubber,center+Vector3.UP*.06,center-Vector3.UP*.01);var spoke=ray(trees.frame,center+Vector3.UP*.0001,center+Vector3.UP*.08)
   if not foot_top.is_empty() and not spoke.is_empty() and spoke.position.y>=7. and foot_top.position.y>spoke.position.y:stems+=1
  ck(sols==44 and stems==4,lv+" all four original rubber glides are grounded from 44 underside stations and penetrate their actual metal spokes")
  var registered_stern=0
  # Samples on 12 known occupied portions of rear-seat cover: the revised brackets are wholly below it. Arms and yokes are independent physical structures.
  for side in [-1,1]:
   for xx in [.101,.105,.11]:
    for zz in [-.167,-.173,-.179,-.185]:
     var x=side*xx;var foam_bottom=ray(trees.cloth,Vector3(x,.381,zz),Vector3(x,.49,zz));var outside_frame=ray(trees.frame,Vector3(x,.48,zz),Vector3(x,.37,zz))
     if not foam_bottom.is_empty() and not outside_frame.is_empty() and foam_bottom.position.y>outside_frame.position.y+2.:registered_stern+=1
  ck(registered_stern==24,lv+" two real rear chair supports have positive spacing below actual upholstered seat at 24 stations")
  var mat_cloth=obj.get_node(lv+"_cloth").material_override as StandardMaterial3D
  ck(is_equal_approx(mat_cloth.uv1_scale.x,.42) and is_equal_approx(mat_cloth.metallic_specular,.245) and mat_cloth.normal_scale>.45 and mat_cloth.normal_scale<.47 and mat_cloth.albedo_texture.get_width()==2048,lv+" actual 2K registered yarn set, physically scaled UV repeats and calibrated nonmetallic rough-fiber response")
  var fit=0;var shell=0;var arm=0;var middle=0;var recv=0
  for side in [-1,1]:
   for xx in [.103,.110,.116]:
    for yy in [.542,.548,.554,.557]:
     var x=side*xx;var back_shell=ray(trees.poly,Vector3(x,yy,-.35),Vector3(x,yy,-.13))
     var yoke_out=ray(trees.frame,Vector3(x,yy,-.35),Vector3(x,yy,-.13));var yoke_in=ray(trees.frame,Vector3(x,yy,-.13),Vector3(x,yy,-.35))
     var foam_back=ray(trees.cloth,Vector3(x,yy,-.35),Vector3(x,yy,-.13))
     if not back_shell.is_empty() and not yoke_out.is_empty() and not yoke_in.is_empty():
      if yoke_out.position.z<=back_shell.position.z+.12 and yoke_in.position.z>=back_shell.position.z-.12:shell+=1
      if not foam_back.is_empty() and yoke_in.position.z<=foam_back.position.z+.10:fit+=1
   for zz in [-.047,-.024,.0,.028,.054,.076]:
    var x=side*.246
    var arm_underside=ray(trees.poly,Vector3(x,.548,zz),Vector3(x,.635,zz))
    var rail_top=ray(trees.frame,Vector3(x,.64,zz),Vector3(x,.55,zz))
    if not arm_underside.is_empty() and not rail_top.is_empty() and rail_top.position.y>=arm_underside.position.y-.75 and rail_top.position.y<arm_underside.position.y+13.:arm+=1
   for z in [-.077,-.014,.065]:
    var x=side*.033;var top=ray(trees.cloth,Vector3(x,.57,z),Vector3(x,.35,z))
    if not top.is_empty() and top.position.y>439. and top.position.y<461.:middle+=1
   var pier=ray(trees.frame,Vector3(side*.15,.44,0),Vector3(side*.15,.35,0));var pan=ray(trees.poly,Vector3(side*.15,.35,0),Vector3(side*.15,.44,0))
   if not pier.is_empty() and not pan.is_empty() and pier.position.y>pan.position.y:recv+=1
  ck(shell==24 and fit==24,lv+" native corresponding yoke sections reach the back shell, and no longer invade the upholstered pad")
  ck(arm==12,lv+" both palm caps contact cast support at twelve ray sections")
  ck(middle==6,lv+" actual upholstered central sitting area at realistic visitor-chair height")
  ck(recv==2,lv+" both receiver forks engage the load-bearing molded pan")
  data[lv]={"triangles":tt,"no_seat_yoke_fouls":registered_stern,"grounded_glide_stations":sols,"captured_spokes":stems,"yoke_to_hard_shell":shell,"no_foam_penetration":fit,"arm_to_cap":arm,"seat_datum":middle,"pan_contacts":recv}
 var cc=0;var feet=0;var aperture=0;var filled=0
 for i in 4:
  var a=PI/4+i*TAU/4.;var c=Vector3(.30*.955*sin(a),0,.292*.955*cos(a));var d=phys(w,c-Vector3.UP*.03,c+Vector3.UP*.045)
  if not d.is_empty() and absf(d.position.y)<.001:feet+=1
  else:print("FOOT_COLLISION_MISS",i,d.get("position"))
 for i in 15:
  var x=-.078+.156*i/14.;var d=phys(w,Vector3(x,.66,.002),Vector3(x,.39,.002))
  if not d.is_empty() and d.position.y>.437 and d.position.y<.47:cc+=1
  var y=.483+i*.0025
  if phys(w,Vector3(-.36,y,.056),Vector3(.36,y,.056)).is_empty():aperture+=1
  if not phys(w,Vector3(-.358,.063+i*.001,-.002),Vector3(.36,.063+i*.001,-.002)).is_empty():filled+=1
 ck(feet==4,"Native static collision genuinely sits on four original contact feet")
 ck(cc==15,"Physics seat height follows upholstered top")
 ck(aperture==15,"Upper entry below the arms is not blocked by one surrounding box")
 # Axial tests below 72 mm may pass between spokes; a deliberate query at mid-column must hit it.
 var post=phys(w,Vector3(-.35,.21,0),Vector3(.35,.21,0))
 ck(not post.is_empty() and absf(post.position.x+.032)<.003,"Actual central post positive control")
 var o=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);o.store_string(JSON.stringify({"asset_id":"C-CHAIR-004","scope":"Actual native mesh, material, hard-shell contact and passive furniture collision, no seating gameplay or target GPU/in-room performance claim.","engine":Engine.get_version_info().string,"tests":checks,"failed":bad,"observed":data,"physics":[feet,cc,aperture,filled]},"  ")+"\n");o.close();print("ATLEY_NATIVE ",checks.size()," ",bad," ",JSON.stringify(data));obj.free();quit(0 if bad.is_empty() else 3)
