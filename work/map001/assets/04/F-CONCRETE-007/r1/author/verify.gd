extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
 checks.append({"name":n,"pass":b})
 if not b:failed.append(n)
func exact_segment(vs,ids,a,b):
 # Independent two-sided finite-segment Moller test on the actual native imported triangle arrays. The shape witness avoids TriangleMesh API sidedness; original sidewalk contact still uses Godot triangle BVH and real physics rays.
 var vec=b-a;var best=INF;var result={}
 for i in range(0,ids.size(),3):
  var o=vs[ids[i]];var e1=vs[ids[i+1]]-o;var e2=vs[ids[i+2]]-o;var p=vec.cross(e2);var det=e1.dot(p)
  if abs(det)<1e-15:continue
  var inv=1./det;var s=a-o;var u=s.dot(p)*inv
  if u<-.000001 or u>1.000001:continue
  var q=s.cross(e1);var v=vec.dot(q)*inv
  if v<-.000001 or u+v>1.000001:continue
  var t=e2.dot(q)*inv
  if t>=0. and t<=1. and t<best:best=t;result={"position":a+vec*t}
 return result
func cove(t):
 var l=.026;var r=.027;var a=r*PI*.5;var s=t*(l+a+.035)
 if s<l:return [Vector3(0,.0088,-.056+s),Vector3.UP]
 if s<l+a:
  var v=(s-l)/r;return [Vector3(0,.0088+r*(1.-cos(v)),-.056+l+r*sin(v)),Vector3(0,cos(v),-sin(v))]
 return [Vector3(0,.0088+r+s-l-a,-.056+l+r),Vector3(0,0,-1)]
func _initialize():call_deferred("run")
func arr(v):return [v.x,v.y,v.z]
func run():
 var path=OS.get_environment("ELDERMERE_PATH");var use=OS.get_environment("ELDERMERE_RECEIVER")=="1"
 var h=Node3D.new();root.add_child(h);var asset=(load(path+"/F-CONCRETE-007.tscn")as PackedScene).instantiate();h.add_child(asset)
 var floor;var geom
 if use:
  floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();h.add_child(floor);geom=floor.get_node('Near').mesh.generate_triangle_mesh();asset.position=Vector3(1.646,.1,-1.563)
 else:
  floor=StaticBody3D.new();h.add_child(floor);var c=CollisionShape3D.new();floor.add_child(c);var b=BoxShape3D.new();b.size=Vector3(1,.1,1);c.shape=b;c.position.y=-.05
 await physics_frame;await physics_frame
 var space=h.get_world_3d().direct_space_state;ck('actual static decorative two-tier scene; no collider',asset.get_child_count()==2 and asset.find_children('*','CollisionObject3D').is_empty());var reports={};var mat=asset.get_node('Near').material_override
 ck('exact native shared shader no new textures',mat is ShaderMaterial and mat.shader.resource_path.ends_with('/Eldermere_Tactile.gdshader') and mat==asset.get_node('Far').material_override)
 for key in ['original_color','original_normal','original_rough','original_ao']:
  var tx=mat.get_shader_parameter(key);ck('original shared donor '+key,tx is Texture2D and tx.resource_path.contains('/03/'))
 for i in 2:
  var tier='Near' if i==0 else 'Far';var n=asset.get_node(tier)as MeshInstance3D;var m=n.mesh;var q=m.surface_get_arrays(0);var vs=q[Mesh.ARRAY_VERTEX];var nor=q[Mesh.ARRAY_NORMAL];var ids=q[Mesh.ARRAY_INDEX];var uv=q[Mesh.ARRAY_TEX_UV];var foot=[];var all={};var normal_fail=0
  ck(tier+' real imported original triangles',m.get_surface_count()==1 and ids.size()/3==[9088,3520][i] and n.mesh.resource_path.ends_with('Eldermere_'+tier+'.obj'))
  ck(tier+' explicit expected LOD range',abs(n.visibility_range_begin-[0.,2.5][i])<.00001 and abs(n.visibility_range_end-[2.5,13.][i])<.00001)
  ck(tier+' UV+normal channels present',nor.size()==vs.size() and uv.size()==vs.size())
  for k in vs.size():
   var v=vs[k];all[str(v)]=v
   if not v.is_finite()or not nor[k].is_finite() or abs(nor[k].length()-1.)>.001 or not uv[k].is_finite():normal_fail+=1
  ck(tier+' finite unit normals and UV data',normal_fail==0)
  ck(tier+' actual meter silhouette dimensions',abs(m.get_aabb().size.x-.1674)<.0006 and abs(m.get_aabb().size.z-.1447)<.0008 and abs(m.get_aabb().size.y-.0410)<.0006)
  # Independent source triangle probes at all actual physical dome crowns/valleys and the fractured partial dome: no normal-map-only test.
  var profile=[]
  for pt in [Vector2(-.054,-.031),Vector2(0.,-.031),Vector2(.054,-.031),Vector2(-.054,.025),Vector2(0.,.025)]:
   var hi=exact_segment(vs,ids,Vector3(pt.x,.2,pt.y),Vector3(pt.x,-.2,pt.y));var lo=exact_segment(vs,ids,Vector3(pt.x,-.2,pt.y),Vector3(pt.x,.2,pt.y));var height=-999.;if not hi.is_empty():height=hi.position.y*1000.
   ck(tier+' real molded crown actual triangle at '+str(pt),not hi.is_empty() and not lo.is_empty() and height>38.4 and height<42.5 and abs(lo.position.y)<.0001);profile.append({"site":"crown","xz_m":[pt.x,pt.y],"physical_y_mm":height})
  for pt in [Vector2(-.028,-.031),Vector2(.027,-.031),Vector2(-.026,.025),Vector2(0.,-.003)]:
   var hi=exact_segment(vs,ids,Vector3(pt.x,.2,pt.y),Vector3(pt.x,-.2,pt.y));var height=-999.;if not hi.is_empty():height=hi.position.y*1000.
   ck(tier+' actual adjacent low physical surface '+str(pt),not hi.is_empty() and height>32.5 and height<36.8);profile.append({"site":"valley","xz_m":[pt.x,pt.y],"physical_y_mm":height})
  var cut=exact_segment(vs,ids,Vector3(.054,.2,.025),Vector3(.054,-.2,.025));var partial=exact_segment(vs,ids,Vector3(.043,.2,.025),Vector3(.043,-.2,.025));var hp=-999.;if not partial.is_empty():hp=partial.position.y*1000.
  ck(tier+' actual clipped sixth crown center absent at fractured boundary',cut.is_empty());ck(tier+' actual surviving shoulder of fractured dome',not partial.is_empty() and hp>35.7);profile.append({"site":"partial dome shoulder","xz_m":[.043,.025],"physical_y_mm":hp,"original_center_is_absent":cut.is_empty()})
  var min_d=INF;var max_d=-INF;var below=0;var miss=0
  for v in all.values():
   var gp=n.to_global(v);var level=0.
   if use:
    var hit=geom.intersect_segment(gp+Vector3.UP*.15,gp-Vector3.UP*.15)
    if hit.is_empty():miss+=1;continue
    level=hit.position.y
   var dt=(gp.y-level)*1000.;min_d=min(min_d,dt);max_d=max(max_d,dt);if dt<-.025:below+=1
   if abs(dt)<.075:foot.append(v)
  ck(tier+' near/far real receiver all vertices no penetration',below==0 and miss==0 and foot.size()>=40)
  var original=asset.position;var states=[]
  for offset in [0.,4.,-2.,0.]:
   asset.position=original+Vector3.UP*offset*.001;asset.force_update_transform();n.force_update_transform();var actual=0;var lifted=0;var sunk=0;var misses=0
   for v in foot:
    var gp=n.to_global(v);var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(gp+Vector3.UP*.12,gp-Vector3.UP*.12));var val=0.
    if hit.is_empty():misses+=1;continue
    if use:
     var hit2=geom.intersect_segment(gp+Vector3.UP*.15,gp-Vector3.UP*.15)
     if hit2.is_empty():misses+=1;continue
     val=(gp.y-hit2.position.y)*1000.
    else:val=gp.y*1000.
    var physical=(gp.y-hit.position.y)*1000.
    if abs(val)<=.075 and abs(physical)<.12:actual+=1
    if val>3.9 and physical>3.85:lifted+=1
    if val< -1.9 and physical< -1.85:sunk+=1
   ck(tier+' actually moved +'+str(offset)+'mm expected foot support, lift or sink',misses==0 and ((offset==0. and actual==foot.size())or(offset==4. and lifted==foot.size() and actual==0)or(offset== -2. and sunk==foot.size() and actual==0)))
   states.append({"native_offset_mm":offset,"contact":actual,"lifted":lifted,"sunk":sunk,"miss":misses})
  asset.position=original;asset.force_update_transform();n.force_update_transform()
  reports[tier]={"triangles":ids.size()/3,"unique_vertices":all.size(),"contacts":foot.size(),"below":below,"miss":miss,"relative_actual_receiver_clearance_mm":[min_d,max_d],"actual_move_restore":states,"physical_profile":profile,"mesh":n.mesh.resource_path}
 var report={"asset":"F-CONCRETE-007","engine":Engine.get_version_info().string,"original_receiver":use,"count":checks.size(),"failed":failed,"checks":checks,"actual":reports,"scope":"Native actual source, four clean hosts, physical raised and sunk negative controls; headless graphical/performance gate open."}
 print("ELDERMERE_RESULT ",JSON.stringify(report));quit(0 if failed.is_empty()else 5)
