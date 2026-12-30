extends SceneTree
var checks:Array=[]
var native_arrays:Dictionary={}
var records:Array=[]
func ck(n:String,ok:bool,v:Variant)->void:checks.append({"name":n,"pass":ok,"observed":v})
func arrays(m:Mesh)->Dictionary:
 var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if ix.is_empty():
  ix.resize(v.size())
  for i in range(v.size()):ix[i]=i
 return {"v":v,"i":ix,"uv":a[Mesh.ARRAY_TEX_UV],"n":a[Mesh.ARRAY_NORMAL],"t":a[Mesh.ARRAY_TANGENT]}
func hits(m:Dictionary,px:float,pz:float)->Array:
 var v=m.v;var ix=m.i;var out:Array=[]
 for i in range(0,ix.size(),3):
  var a=v[ix[i]];var b=v[ix[i+1]];var c=v[ix[i+2]]
  if px<minf(a.x,minf(b.x,c.x))-1e-7 or px>maxf(a.x,maxf(b.x,c.x))+1e-7 or pz<minf(a.z,minf(b.z,c.z))-1e-7 or pz>maxf(a.z,maxf(b.z,c.z))+1e-7:continue
  var ab=Vector2(b.x-a.x,b.z-a.z);var ac=Vector2(c.x-a.x,c.z-a.z);var aq=Vector2(px-a.x,pz-a.z);var den=ab.cross(ac)
  if absf(den)<1e-13:continue
  var u=aq.cross(ac)/den;var w=ab.cross(aq)/den
  if u>=-1e-6 and w>=-1e-6 and u+w<=1.000001:out.append(a.y+u*(b.y-a.y)+w*(c.y-a.y))
 out.sort();return out
func radial_hits(m:Dictionary,y:float,t:float)->Array:
 var v=m.v;var ix=m.i;var out:Array=[];var d=Vector2(cos(t),sin(t));var e=Vector2(-sin(t),cos(t))
 for i in range(0,ix.size(),3):
  var a=v[ix[i]];var b=v[ix[i+1]];var c=v[ix[i+2]]
  if y<minf(a.y,minf(b.y,c.y))-1e-7 or y>maxf(a.y,maxf(b.y,c.y))+1e-7:continue
  var a0=Vector2(a.y,Vector2(a.x,a.z).dot(e));var b0=Vector2(b.y,Vector2(b.x,b.z).dot(e));var c0=Vector2(c.y,Vector2(c.x,c.z).dot(e));var u=b0-a0;var w=c0-a0;var q=Vector2(y,0.)-a0;var den=u.cross(w)
  if absf(den)<1e-13:continue
  var uu=q.cross(w)/den;var ww=u.cross(q)/den
  if uu>=-1e-6 and ww>=-1e-6 and uu+ww<=1.000001:
   var p=a+uu*(b-a)+ww*(c-a);var r=Vector2(p.x,p.z).dot(d)
   if r>0:out.append(r)
 out.sort();return out
func guard(p:Vector2)->int:
 var x=p.x;var y=1.-p.y
 if x>=.920 and x<=.985 and y>=.25 and y<=.75:return 1
 if x>=.200 and x<=.315 and y>=.30 and y<=.57:return 2
 if x>=.630 and x<=.775 and y>=.06 and y<=.94:return 3
 return 0
func _initialize()->void:call_deferred("run")
func run()->void:
 var q=JSON.parse_string(FileAccess.get_file_as_string("res://ceramics-cfg.json"));var mat=load("res://Map001/Props/C-PLATE_CUP_BOTTLE-001/RookStoneware.tres")
 ck("Actual exact original authored ceramic native material",mat is StandardMaterial3D and mat.normal_enabled and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null,[mat.resource_path,mat.normal_scale,mat.metallic,mat.roughness])
 for t in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture]:
  var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var im=t.get_image()
  ck("Actual exact original native ceramic material source "+t.resource_path,e==OK and not im.is_empty()and im.get_width()==src.get_width()and im.get_height()==src.get_height(),[t.resource_path,im.get_width(),im.get_height(),im.get_mipmap_count()])
 var scene=load("res://Map001/Props/C-TABLE-006/PF_LintonShopBreakroomTable.tscn");var table:Node3D=scene.instantiate();root.add_child(table)
 var table_body:StaticBody3D=table.get_node("StaticCollision");table_body.collision_layer=2
 var table_mesh:MeshInstance3D=table.get_node("Near_laminate");var tm=arrays(table_mesh.mesh);var tbvh=table_mesh.mesh.generate_triangle_mesh()
 await physics_frame;await physics_frame
 var space=table.get_world_3d().direct_space_state;var hh=hits(tm,0.,0.);var ph=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(0,.90,0),Vector3(0,.65,0),2));var table_y=hh[-1]
 ck("Actual original Linton source native tabletop Near laminate and actual static source grade",absf(table_y-.7416)<.00005 and not ph.is_empty()and ph.collider==table_body and absf(ph.position.y-table_y)<.00005,[tm.i.size()/3,table_y,ph.get("position")])
 for cfg in q.assets:
  var id=cfg.asset_id;var n:Node3D=load("res://"+cfg.runtime_scene_path).instantiate();root.add_child(n);n.position=Vector3(cfg.selected_receiver_xz[0],table_y,cfg.selected_receiver_xz[1]);native_arrays[id]={};var actual={}
  ck(id+" actual static dressing intentionally purely visual per original Rook family, no collision or operation",n.get_child_count()==cfg.asset_parts.size()*2 and n.find_children("*","CollisionShape3D",true,false).is_empty(),n.get_child_count())
  for lod in ["Near","Far"]:
   native_arrays[id][lod]={};actual[lod]={}
   for r in cfg.actual_source_meshes:
    if r.lod!=lod:continue
    var part=r.part;var pref=id+"/"+lod+"/"+part+" ";var mi:MeshInstance3D=n.get_node(lod+"_"+part);var m=arrays(mi.mesh);actual[lod][part]=m;var md=mi.mesh
    ck(pref+" actual original exact source mesh/material, one surface, transforms",{ "ok":true }.ok and mi.material_override==mat and md.get_surface_count()==1 and mi.position==Vector3.ZERO and mi.rotation==Vector3.ZERO,[mi.material_override.resource_path,md.get_surface_count()])
    ck(pref+" exact native authored triangle count",m.i.size()/3==r.triangles,m.i.size()/3)
    var geom_bad=0;var uv_bad=0;var nf=0;var guard_bad=0;var mixed=0;var cap_count=0;var cap_bad=0;var groups={"1":0,"2":0,"3":0}
    for i in range(m.v.size()):
     if not m.v[i].is_finite() or not m.uv[i].is_finite() or not m.n[i].is_finite() or absf(m.n[i].length()-1.)>.005:nf+=1
    for f in m.t:
     if not is_finite(f):nf+=1
    for i in range(0,m.i.size(),3):
     var x=m.i[i];var y=m.i[i+1];var z=m.i[i+2]
     if (m.v[y]-m.v[x]).cross(m.v[z]-m.v[x]).length()<1e-10:geom_bad+=1
     if absf((m.uv[y]-m.uv[x]).cross(m.uv[z]-m.uv[x]))<1e-10:uv_bad+=1
     var g=[guard(m.uv[x]),guard(m.uv[y]),guard(m.uv[z])]
     if g.has(0):guard_bad+=1
     elif g[0]!=g[1] or g[0]!=g[2]:mixed+=1
     else:groups[str(g[0])]+=1
     if part=="Lid"and minf(m.v[x].y,minf(m.v[y].y,m.v[z].y))>=.1139:
      cap_count+=1
      if g!=[2,2,2]:cap_bad+=1
    ck(pref+" actual finite complete native positions/normals/tangents/UV and nondegenerate physical geometry",geom_bad==0 and uv_bad==0 and nf==0 and m.v.size()==m.uv.size() and m.v.size()==m.n.size() and m.t.size()==m.v.size()*4,[geom_bad,uv_bad,nf,m.v.size()])
    ck(pref+" actual original guarded role chart all native triangles, no mixed role",guard_bad==0 and mixed==0,[guard_bad,mixed,groups])
    if part=="Lid":ck(pref+" actual original exterior celadon crown-specific cap charts exact",cap_bad==0 and cap_count==r.actual_original_guarded_closed_knob_cap_faces,[cap_count,cap_bad])
    var bb=md.get_aabb();var want=r.bounds_m;var a=Vector3(want[0][0],want[0][1],want[0][2]);var b=Vector3(want[1][0],want[1][1],want[1][2]);ck(pref+" actual source bounds exact native",bb.position.distance_to(a)<.0000002 and bb.end.distance_to(b)<.0000002,[str(bb.position),str(bb.end)])
    var pp=r.actual_source_profile;ck(pref+" actual adjacent authored tier range",(absf(mi.visibility_range_end-float(pp.lod))<1e-5 if lod=="Near" else absf(mi.visibility_range_begin-float(pp.lod))<1e-5 and absf(mi.visibility_range_end-float(pp.cull))<1e-5),[mi.visibility_range_begin,mi.visibility_range_end])
    var vv=[];var ii=[];var uu=[]
    for x in m.v:vv.append([x.x,x.y,x.z])
    for x in m.uv:uu.append([x.x,x.y])
    for i in range(0,m.i.size(),3):ii.append([m.i[i],m.i[i+1],m.i[i+2]])
    native_arrays[id][lod][part]={"native_vertices":vv,"native_indices":ii,"native_uv":uu}
   var own=actual[lod]["Dish"] if id.ends_with("005")else actual[lod]["Body"];var seats:Array=[];var fails=0;var bvh_fail=0;var proxy_fail=0;var wrong_fail=0
   for j in range(24):
    var t=j*TAU/24.+.021;var rr=cfg.seat_probe_radius_m;var scale=cfg.receiver_plan_scale_xz;var x=rr*cos(t)*scale[0];var z=rr*sin(t)*scale[1]
    var ah=hits(own,x,z);var tx=cfg.selected_receiver_xz[0]+x;var tz=cfg.selected_receiver_xz[1]+z;var th=hits(tm,tx,tz);var p0=Vector3(tx,table_y,tz);var ray0=tbvh.intersect_segment(p0+Vector3.UP*.06,p0-Vector3.UP*.04);var ph0=space.intersect_ray(PhysicsRayQueryParameters3D.create(p0+Vector3.UP*.06,p0-Vector3.UP*.04,2))
    if ah.is_empty() or th.is_empty():fails+=1;continue
    var g=table_y+ah[0]-th[-1]
    if absf(ah[0])>.00015 or absf(g)>.00015:fails+=1
    if ray0.is_empty()or absf(ray0.position.y-table_y)>.00005:bvh_fail+=1
    if ph0.is_empty()or ph0.collider!=table_body or absf(ph0.position.y-table_y)>.00005:proxy_fail+=1
    if absf(g+.005)<=.00015:wrong_fail+=1
    seats.append({"local_xz_m":[x,z],"actual_original_native_source_foot_low_m":ah[0],"actual_original_native_table_top_m":th[-1],"actual_gap_m":g,"actual_original_table_BVH_top":ray0.get("position"),"actual_original_table_static_top":ph0.get("position"),"wrong_raised_gap_m":g+.005})
   ck(id+"/"+lod+" actual annular physical source foot and original native source/physics table contacts",fails==0 and bvh_fail==0 and proxy_fail==0 and seats.size()==24,[fails,bvh_fail,proxy_fail,seats.size()])
   ck(id+"/"+lod+" actual +5mm raised source foot negative rejected",wrong_fail==0 and seats.size()==24,wrong_fail)
   var cavity=[]
   for pt in [Vector2.ZERO,Vector2(.004,.003),Vector2(-.004,.003),Vector2(.004,-.003),Vector2(-.004,-.003)]:
    var a=hits(own,pt.x,pt.y);var expect=.0105
    cavity.append(a[-1] if not a.is_empty()else null);ck(id+"/"+lod+" real open ceramic shell cavity bottom native indexed ray "+str(pt),not a.is_empty() and absf(a[-1]-expect)<.00015,a)
   if id.ends_with("005"):
    var ownmesh=n.get_node(lod+"_Dish").mesh;var b=ownmesh.get_aabb();var ratio=b.size.x/b.size.z
    ck(id+"/"+lod+" true elongated physical oval with raised sculpted known rim",ratio>1.66 and ratio<1.72 and b.end.y>.0427 and b.end.y<.0433,[ratio,str(b.size)])
    var y0=hits(own,.133*1.35,0.);var y1=hits(own,0.,.133*.80)
    ck(id+"/"+lod+" actual independently physical peripheral oval rim profile on both axes",not y0.is_empty()and not y1.is_empty()and y0[-1]>.039 and y1[-1]>.039,[y0,y1])
   else:
    var lm=actual[lod]["Lid"];var h0=hits(lm,0,0);ck(id+"/"+lod+" actual separate closed lid crown and physically separate shell opening",not h0.is_empty()and absf(h0[-1]-.1145)<.00015 and h0[0]>.075 and h0[0]<.080,h0)
   records.append({"asset_id":id,"lod":lod,"actual_native_original_table_foot_samples":seats,"actual_open_cavity_source_bottoms":cavity})
  if id.ends_with("006"):
   for bt in ["Near","Far"]:
    for lt in ["Near","Far"]:
     var b=actual[bt]["Body"];var l=actual[lt]["Lid"];var rows:Array=[];var fail=0;var wrong=0;var clear_fail=0
     for j in range(24):
      var th=j*TAU/24.+.021;var r0=.0595;var x=r0*cos(th);var z=r0*sin(th);var hb=hits(b,x,z);var hl=hits(l,x,z)
      if hb.is_empty()or hl.is_empty():fail+=1;continue
      var gap=hl[0]-hb[-1];if absf(gap)>.00015 or absf(hb[-1]-.08)>.00015:fail+=1
      if absf(gap+.003)<.0029:wrong+=1
      var c=[]
      for yy in [.0768,.0785]:
       var br=radial_hits(b,yy,th);var lr=radial_hits(l,yy,th)
       if br.is_empty()or lr.is_empty():clear_fail+=1;continue
       var clear=br[0]-lr[-1]
       if clear<.0015 or clear>.005:clear_fail+=1
       c.append({"height_m":yy,"actual_body_inner_radius_m":br[0],"actual_lid_outer_radius_m":lr[-1],"actual_noninterference_gap_m":clear})
      rows.append({"angle":th,"actual_body_rim_top_m":hb[-1],"actual_lid_seat_bottom_m":hl[0],"actual_seat_gap_m":gap,"actual_wrong_lift_gap_m":gap+.003,"actual_radial_clearance":c})
     ck(id+"/"+bt+"/"+lt+" actual all mixed tier physical annular lid seat source contacts",fail==0 and rows.size()==24,[fail,rows.size()])
     ck(id+"/"+bt+"/"+lt+" actual +3mm separated lid wrong control",wrong==0,wrong)
     ck(id+"/"+bt+"/"+lt+" actual independent lower lip/source bowl radial noninterference",clear_fail==0,clear_fail)
     records.append({"asset_id":id,"body_lod":bt,"lid_lod":lt,"actual_native_lid_seating_and_radial_clearance":rows})
  n.queue_free();await process_frame;await physics_frame
 var out=FileAccess.open(OS.get_environment("CERAMIC_NATIVE_ARRAYS"),FileAccess.WRITE);out.store_string(JSON.stringify(native_arrays));out.close()
 var failed=checks.filter(func(x):return not x.pass);var report={"engine":Engine.get_version_info().string,"scope":"Actual original native ceramic source shapes, original shared material and original Linton tabletop visual/native physics source. Passive decorative only, no operation/visual/performance/game approval.","checks_total":checks.size(),"checks_failed":failed.size(),"checks":checks,"records":records}
 var f=FileAccess.open(OS.get_environment("CERAMIC_NATIVE_REPORT"),FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));f.close();print(JSON.stringify({"total":checks.size(),"failed":failed}));quit(0 if failed.is_empty()else 1)
