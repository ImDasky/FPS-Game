extends SceneTree
const URI="res://Map001/Props/B-TRASH_CAN_DUMPSTER-002/"
var tests:Array[String]=[]
var fail:Array[String]=[]
func ck(v:bool,s:String):
 tests.append(s)
 if not v:fail.append(s)
func localdir(theta:float):return Vector3(sin(theta),0,cos(theta))
func hit(m:TriangleMesh,a:Vector3,b:Vector3):return m.intersect_segment(a*1000.,b*1000.)
func rr(space:PhysicsDirectSpaceState3D,a:Vector3,b:Vector3):
 var q=PhysicsRayQueryParameters3D.create(a,b,1);q.hit_back_faces=true;return space.intersect_ray(q)
func _initialize():call_deferred("run")
func run():
 var scene=load(URI+"PF_FenwickCivicReceptacle.tscn") as PackedScene
 if scene==null:quit(7);return
 var obj=scene.instantiate();root.add_child(obj)
 for t in range(5):await physics_frame
 var data={};ck(obj.get_meta("asset_id")=="B-TRASH_CAN_DUMPSTER-002","Native project asset ID")
 var d=obj.get_world_3d().direct_space_state
 for lv in ["Near","Far"]:
  var nf=0;var trees={};var samples=0
  for role in ["stone","enamel","zinc","liner","rubber","mark"]:
   var ob=obj.get_node(lv+"_"+role) as MeshInstance3D;var m=ob.mesh as ArrayMesh;var aa=m.surface_get_arrays(0);var vs:PackedVector3Array=aa[Mesh.ARRAY_VERTEX];var na:PackedVector3Array=aa[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=aa[Mesh.ARRAY_TEX_UV];var badnorm=0
   for n in na:if not n.is_finite() or absf(n.length_squared()-1.)>.035:badnorm+=1
   ck(m.resource_path==URI+"meshes/SM_Fenwick_"+role+"_"+lv+".obj" and m.get_surface_count()==1 and vs.size()==na.size() and vs.size()==uv.size() and vs.size()>2,lv+" valid physical OBJ+UV "+role)
   ck(badnorm==0,lv+" sane imported normals "+role)
   var mat=ob.material_override as StandardMaterial3D
   ck(mat!=null and mat.resource_path==URI+"materials/MAT_Fenwick_"+role+".tres" and (role=="mark" or mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null),lv+" registered material bindings "+role)
   ck(is_equal_approx(ob.visibility_range_begin,0. if lv=="Near" else 4.5) and is_equal_approx(ob.visibility_range_end,4.5 if lv=="Near" else 12.),lv+" runtime draw ranges "+role)
   var aa3=m.get_faces();nf+=aa3.size()/3;var scaled=PackedVector3Array();scaled.resize(aa3.size())
   for i in aa3.size():scaled[i]=aa3[i]*1000.
   var mt=TriangleMesh.new();mt.create_from_faces(scaled);trees[role]=mt
  ck(nf==(41196 if lv=="Near" else 13812),lv+" exact imported triangle count")
  var holes=0;var dividers=0;var buried=0;var depth=[]
  for k in 18:
   for ym in [.672,.702,.732]:
    var angle=k*TAU/18.+.095*(ym-.702)/.2228;var h=localdir(angle);var y=Vector3.UP*ym;var a=h*.26+y;var b=h*.211+y
    if hit(trees.enamel,a,b).is_empty():holes+=1
    h=localdir(angle+TAU/36.);if not hit(trees.enamel,y+h*.26,y+h*.210).is_empty():dividers+=1
    h=localdir(angle);var inside=hit(trees.liner,a,y+h*.14)
    if not inside.is_empty() and Vector2(inside.position.x,inside.position.z).length()<192.5 and Vector2(inside.position.x,inside.position.z).length()>182.0:buried+=1
  var rim_in=0;var rim_out=0
  for cell in 18:
   for corner in 4:
    var cx=1.2 if corner==0 or corner==3 else -1.2;var cy=33.5 if corner<2 else -33.5
    for phase in [.19,.46,.78]:
     var alpha=(corner+phase)*PI/2.
     for signv in [-1,1]:
      var r0=10.+signv*.34;var ym=cy+r0*sin(alpha);var xm=cx+r0*cos(alpha)+.095*ym;var hh=localdir(cell*TAU/18.+xm/222.8);var yy=Vector3.UP*(.702+ym*.001);var touch=hit(trees.enamel,hh*.231+yy,hh*.216+yy)
      if signv==-1 and touch.is_empty():rim_in+=1
      if signv==1 and not touch.is_empty():rim_out+=1
  ck(rim_in==216,lv+" all 216 .34mm-inset punch-radius stations remain real air openings")
  ck(rim_out==216,lv+" all 216 .34mm-outset punch-radius stations meet actual metal")
  ck(holes==54,lv+" 54 true holes through inclined slots; not opacity")
  ck(dividers==54,lv+" 54 adjacent real metal webs reject the same rays")
  ck(buried==54,lv+" all views penetrate crown first then meet separately recessed vessel wall")
  var floor_ok=0;var mouth_ok=0;var rim_ok=0
  for j in 37:
   var rad=(j%4)*.033;var radial=localdir(j*TAU/37.)*rad;var p=Vector3.UP*.9+radial;var endpoint=Vector3.UP*.001+radial
   var g=hit(trees.liner,p,endpoint)
   if not g.is_empty() and g.position.y>=73.9 and g.position.y<=77.25:floor_ok+=1
   if hit(trees.zinc,p,endpoint).is_empty():mouth_ok+=1
   var v=localdir(j*TAU/37.)*.178;var zz=hit(trees.zinc,Vector3.UP*.9+v,Vector3.UP*.66+v)
   if not zz.is_empty() and zz.position.y>770.0 and zz.position.y<785.0:rim_ok+=1
  ck(floor_ok==37 and mouth_ok==37,lv+" 37 unobstructed mouth rays contact true recessed liner floor far below rim")
  ck(rim_ok==37,lv+" 37 adjacent solid rim controls")
  # A 14-lobe witness: height 250mm is below the flattened front identification land.
  var flutes=[];var levels=0
  for j in 14:
   var rs=[]
   for z in 2:
    var h=localdir((j+.5*z)*TAU/14.);var g=hit(trees.stone,Vector3.UP*.250+h*.25,Vector3.UP*.250+h*.18)
    if not g.is_empty():rs.append(Vector2(g.position.x,g.position.z).length())
   if rs.size()==2:
    var delta=rs[1]-rs[0];flutes.append(delta)
    if ((j==0 and delta>3.9 and delta<4.5) or (j!=0 and delta>=5.9 and delta<7.5)):levels+=1
  ck(levels==14,lv+" 13 full flutes and one deliberately shorter relief below the front inlay measurable without textures")
  data[lv]={"triangles":nf,"slots":holes,"solid_controls":dividers,"setback_liner":buried,"radius_inset_open":rim_in,"radius_outset_metal":rim_out,"floor_rays":floor_ok,"rim_rays":rim_ok,"measured_flute_mm":flutes}
 var dist_count=0;var dist_roles=0
 for role in ["stone","enamel","zinc","liner","rubber"]:
  var inst=obj.get_node("Distant_"+role) as MeshInstance3D
  var geom=inst.mesh as ArrayMesh
  if inst and geom and inst.material_override and is_equal_approx(inst.visibility_range_begin,12.) and is_equal_approx(inst.visibility_range_end,32.):dist_roles+=1
  dist_count+=geom.get_faces().size()/3
 ck(dist_roles==5 and dist_count==4016 and not obj.has_node("Distant_mark"),"Dedicated longest-range 4,016-triangle tier with five draws and no subpixel icon")
 data["Distant"]={"triangles":dist_count,"native_mesh_nodes":dist_roles,"range_m":[12,32],"near_tris_retained_percent":100.*float(dist_count)/41196.}
 var p_gutter=0;var p_open=0;var p_solid=0;var native_feet=0;var p_basin=0;var p_edge=0
 for j in 54:
  var k=j%18;var ym=[.672,.702,.732][j/18];var y=Vector3.UP*ym;var a=k*TAU/18.+.095*(ym-.702)/.2228;var h=localdir(a)
  var g=rr(d,h*.26+y,h*.13+y)
  if not g.is_empty() and Vector2(g.position.x,g.position.z).length()<.193 and Vector2(g.position.x,g.position.z).length()>.182:p_open+=1
  h=localdir(a+TAU/36.);g=rr(d,h*.26+y,h*.13+y)
  if not g.is_empty() and Vector2(g.position.x,g.position.z).length()>.219:p_solid+=1
  h=localdir(j*TAU/54.);g=rr(d,h*.248+Vector3.UP*.13,h*.16+Vector3.UP*.13)
  if not g.is_empty() and Vector2(g.position.x,g.position.z).length()>.206:native_feet+=1
  g=rr(d,h*.083+Vector3.UP*.93,h*.083+Vector3.UP*.005)
  if not g.is_empty() and absf(g.position.y-.077)<.0015:p_basin+=1
  else:print("BASIN_MISS", j, g.get("position"))
  g=rr(d,h*.057+Vector3.UP*.92,h*.057+Vector3.UP*.005)
  if not g.is_empty() and g.position.y<=.0746 and g.position.y>=.0739:p_gutter+=1
  else:print("GUTTER_MISS", j, g.get("position"))
  g=rr(d,h*.182+Vector3.UP*.91,h*.182+Vector3.UP*.61)
  if not g.is_empty() and g.position.y>.767:p_edge+=1
 ck(p_open==54 and p_solid==54,"Native collision 54 rays through windows meet liner, all 54 adjacent webs stop earlier")
 ck(native_feet==54,"Actual base movement boundary sampled in 54 directions")
 ck(p_gutter==54,"54 pressed inner gutter negative controls: subfloor must not flatten this depression")
 ck(p_basin==54 and p_edge==54,"54 native mouth-to-floor contacts and crown-edge controls")
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":obj.get_meta("asset_id"),"native":Engine.get_version_info().string,"tests":tests,"failures":fail,"passed":fail.is_empty(),"observed":data,"physics":[p_open,p_solid,native_feet,p_basin,p_edge,p_gutter],"scope":"Fresh native OBJ/finish import, actual mesh and physics rays; separate from Cycles source captures and from full-level performance."},"  ")+"\n");f.close();print("FENWICK_NATIVE ",tests.size()," ",fail);obj.free();quit(0 if fail.is_empty() else 3)
