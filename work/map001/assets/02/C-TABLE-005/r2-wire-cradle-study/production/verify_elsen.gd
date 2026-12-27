extends SceneTree
const URI="res://Map001/Props/C-TABLE-005/"
var tests:Array[String]=[]
var fail:Array[String]=[]
func check(w:bool,s:String):tests.append(s);if not w:fail.append(s)
func make(n:MeshInstance3D)->TriangleMesh:
 var a=n.mesh.get_faces();var b=PackedVector3Array();b.resize(a.size())
 for i in a.size():b[i]=a[i]*1000.
 var t=TriangleMesh.new();t.create_from_faces(b);return t
func legs(a:PackedVector3Array,x:float,y:float,z:float)->Array:
 var rs=[]
 for i in range(0,a.size(),3):
  var p=a[i]*1000.;var q=a[i+1]*1000.;var r=a[i+2]*1000.
  if y<minf(p.y,minf(q.y,r.y)) or y>maxf(p.y,maxf(q.y,r.y)) or z<minf(p.z,minf(q.z,r.z)) or z>maxf(p.z,maxf(q.z,r.z)):continue
  var e=q-p;var g=r-p;var de=e.y*g.z-e.z*g.y
  if absf(de)<.000001:continue
  var u=((y-p.y)*g.z-(z-p.z)*g.y)/de;var v=(e.y*(z-p.z)-e.z*(y-p.y))/de
  if u>=-.000001 and v>=-.000001 and u+v<=1.000001:
   var xx=p.x+u*e.x+v*g.x
   if absf(xx-x)<34.:rs.append(xx)
 rs.sort();var out=[]
 for v in rs:if out.is_empty() or v-out[-1]>.02:out.append(v)
 return out
func rr(d:PhysicsDirectSpaceState3D,a:Vector3,b:Vector3):
 var p=PhysicsRayQueryParameters3D.create(a,b,1);p.hit_back_faces=true;return d.intersect_ray(p)
func _initialize():call_deferred("verify")
func verify():
 var desc=load(URI+"PF_ElsenWritingTable.tscn") as PackedScene
 if desc==null:quit(7);return
 var o=desc.instantiate();get_root().add_child(o)
 for _t in range(4):await physics_frame
 var store={};var d=o.get_world_3d().direct_space_state;var roots={}
 check(o.get_meta("asset_id")=="C-TABLE-005","existing legitimate C manifest slot, original native desk")
 for lv in ["Near","Far"]:
  var tris=0;var soups={};var nt={}
  for kind in ["wood","edge","top","paint","polymer","zinc"]:
   var ob=o.get_node(lv+"_"+kind) as MeshInstance3D;var m=ob.mesh as ArrayMesh;var a=m.surface_get_arrays(0);var vv:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var er=false
   for n in ns:if not n.is_finite() or n.length_squared()<.96 or n.length_squared()>1.04:er=true;break
   check(m.resource_path==URI+"meshes/SM_Elsen_"+kind+"_"+lv+".obj" and m.get_surface_count()==1 and vv.size()==ns.size() and vv.size()==uv.size() and not er,"actual imported mesh/primary coordinates/unit normals "+lv+"/"+kind)
   check(ob.material_override!=null,"real material loaded "+lv+"/"+kind)
   if lv=="Near":
    check(is_equal_approx(ob.visibility_range_end,5.) and is_equal_approx(o.get_node("Far_"+kind).visibility_range_begin,5.),"matching physical lod threshold "+kind)
   var tc=m.get_faces().size()/3;tris+=tc;nt[kind]=tc;soups[kind]=make(ob)
  check(tris==(36860 if lv=="Near" else 13478),"signed authored total triangles entirely retained "+lv)
  var openings=0;var wrong=0;var flange=0;var open_anchors=0
  for i in range(32):
   var ang=(i+.371)*TAU/32.;var p=Vector3(345.+25.*cos(ang),750,-207.+13.25*sin(ang));var blind=false
   for z in soups.values():
    if not z.intersect_segment(p,p-Vector3.UP*150.).is_empty():blind=true
   if not blind:openings+=1
   var r=Vector3(345.+30.8*cos(ang),750.,-207.+17.4*sin(ang));var bp=soups.polymer.intersect_segment(r,r-Vector3.UP*58.)
   if not bp.is_empty() and bp.position.y>735.3 and soups.top.intersect_segment(r,r-Vector3.UP*58.).is_empty() and soups.wood.intersect_segment(r,r-Vector3.UP*58.).is_empty():flange+=1
   var near=Vector3(345.+43.2*cos(ang),750,-207.+29.0*sin(ang))
   if not soups.wood.intersect_segment(near,near-Vector3.UP*100.).is_empty() and not soups.top.intersect_segment(near,near-Vector3.UP*100.).is_empty():wrong+=1
  check(openings==32,"32 real free-through physical cable-bore rays "+lv)
  check(wrong==32,"parent worktop and actual core block all surrounding control positions "+lv)
  check(flange==32,"true separately seated rim over the bore with no fake texture opening "+lv)
  var legs_ok=0;var minwide=999.;var maxwide=0.
  var f=o.get_node(lv+"_paint").mesh.get_faces()
  for side in [-1,1]:
   for toward in [-1,1]:
    for h in [121.73,254.12,395.28]:
     var xc=side*(406.+13.*(1.-(h-7.)/682.));var z=toward*(230.-(h-7.)*28./630.)
     var s=legs(f,xc,h,z)
     if s.size()==4:
      var shell=minf(s[1]-s[0],s[3]-s[2]);minwide=minf(minwide,shell);maxwide=maxf(maxwide,shell);if shell>1.3 and shell<1.9:legs_ok+=1
  check(legs_ok==12,"12 paired shell/open interior/shell sections on true hollow trestles "+lv)
  var pads=0
  for xs in [-1,1]:
   for zs in [-1,1]:
    var x=xs*419.;var z=zs*230.
    for xy in [Vector2.ZERO,Vector2(6.2,4.1),Vector2(-6.2,4.1),Vector2(6.2,-4.1),Vector2(-6.2,-4.1)]:
     var q=Vector3(x+xy.x,-3,z+xy.y);var contact=soups.polymer.intersect_segment(q,q+Vector3.UP*6.);if not contact.is_empty() and absf(contact.position.y)<.04:pads+=1
  check(pads==20,"all four real fitted floor pads have a horizontal actual sole "+lv)
  var plane=soups.top.intersect_segment(Vector3(-170.,760.,71.),Vector3(-170.,650.,71.));var open_below=soups.wood.intersect_segment(Vector3(-170.,690.,71.),Vector3(-170.,732.,71.))
  check(not plane.is_empty() and absf(plane.position.y-735.)<.08 and not open_below.is_empty() and absf(open_below.position.y-710.)<.08,"work surface and exposed underside at dimensional targets "+lv)
  var lip=0
  for x in [-412.71,-263.23,-17.89,192.51,363.19]:
   var p=Vector3(x,724.2,340.);var eh=soups.edge.intersect_segment(p,p-Vector3.BACK*58.)
   if not eh.is_empty() and absf(eh.position.z-320.)<.25:lip+=1
  check(lip==5,"five stations on the physical front edge band rather than a painted edge "+lv)
  store[lv]={"triangles":tris,"by_role":nt,"true_bore_rays":openings,"surrounding_positive_controls":wrong,"detached_bushing_witnesses":flange,"hollow_trestle_sections":legs_ok,"trestle_wall_mm_minmax":[minwide,maxwide],"actual_sole_contacts":pads,"true_edge_sites":lip}
 var top=o.get_node("Near_top").material_override as StandardMaterial3D
 check(top!=null and top.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and top.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED and top.normal_enabled and top.metallic==0.,"true authored nonmetal roughness/normal/cavity channels")
 for tn in ["albedo_texture","normal_texture","roughness_texture"]:
  var tex=top.get(tn) as Texture2D;var im=tex.get_image();check(im.get_width()==1024 and im.get_height()==1024 and im.get_mipmap_count()==10 and not im.is_compressed(),"actual 1024 ten-mip native finish "+tn)
 var phys_clear=0;var phys_control=0
 for j in range(24):
  var theta=(j+.23)*TAU/24.;var q=Vector3(.345+.023*cos(theta),.84,-.207+.012*sin(theta))
  if rr(d,q,q-Vector3.UP*.30).is_empty():phys_clear+=1
  q=Vector3(.345+.045*cos(theta),.84,-.207+.033*sin(theta));if not rr(d,q,q-Vector3.UP*.30).is_empty():phys_control+=1
 check(phys_clear==24 and phys_control==24,"native movement collision keeps the real bore open, retaining every adjacent positive control")
 var capsule=BoxShape3D.new();capsule.size=Vector3(.40,.46,.36);var pr=PhysicsShapeQueryParameters3D.new();pr.shape=capsule;pr.collision_mask=1;var clear=0
 for i in range(17):
  pr.transform=Transform3D(Basis.IDENTITY,Vector3(0,.39,.03+i*.021));if d.intersect_shape(pr,8).is_empty():clear+=1
 check(clear==17,"17 clearance positions into the actual open knee space")
 pr.transform=Transform3D(Basis.IDENTITY,Vector3(.414,.39,.20));check(not d.intersect_shape(pr,8).is_empty(),"moved knee probe collides with right metal trestle")
 var result={"asset":"C-TABLE-005 Elsen","scope":"Original static item, Godot actual native import, material bindings, geometric rays and physical open aperture/clearances. No renderer output, target hardware or full playable-level claim.","engine":Engine.get_version_info().string,"checks":tests,"failures":fail,"passed":fail.is_empty(),"measured":store,"collision_bore":[phys_clear,phys_control],"knee_clearances":clear}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("ELSEN_NATIVE ",tests.size()," ",fail);o.free();quit(0 if fail.is_empty() else 3)
