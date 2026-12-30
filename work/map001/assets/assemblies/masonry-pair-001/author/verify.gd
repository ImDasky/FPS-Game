extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
 checks.append({"name":n,"pass":b});if not b:failed.append(n)
func vec(a):return Vector3(a[0],a[1],a[2])
func arr(v):return [v.x,v.y,v.z]
func interval(h,axis):
 var lo=INF;var hi=-INF
 for v in h:
  var q=v.dot(axis);lo=min(lo,q);hi=max(hi,q)
 return Vector2(lo,hi)
func sep(a,b):
 var best=-INF
 for h in [a,b]:
  for j in range(h.size()-1):
   var ed=h[j+1]-h[j];if ed.length_squared()<1e-14:continue
   var n=Vector2(-ed.y,ed.x).normalized();var x=interval(a,n);var y=interval(b,n);best=max(best,max(x.x-y.y,y.x-x.y))
 return best
func hull(node):
 var m=node.mesh;var vs=m.surface_get_arrays(0)[Mesh.ARRAY_VERTEX];var q=PackedVector2Array()
 for v in vs:
  var p=node.to_global(v);q.append(Vector2(p.x,p.z))
 return Geometry2D.convex_hull(q)
func centroid(h):
 var a=Vector2.ZERO
 for i in range(h.size()-1):a+=h[i]
 return a/float(h.size()-1)
func sha_raw(data):
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(data);return h.finish().hex_encode()
func _initialize():call_deferred("run")
func run():
 var pre=OS.get_environment('MASONRY_ASSET_ROOT');var path=OS.get_environment('MASONRY_ASSEMBLY');var use=OS.get_environment('MASONRY_RECEIVER')=='1';var cfg=JSON.parse_string(FileAccess.get_file_as_string('res://layout.json'));var h=Node3D.new();root.add_child(h);var pf=load(path+'/PF_Map001_SupplementaryMasonryPair_001.tscn')as PackedScene;ck('actual original PackedScene loads',pf!=null);if pf==null:quit(7);return
 var o=pf.instantiate();h.add_child(o);ck('actual support fixture contains exactly two nonblocking original components and explicitly no baseline count',o.get_child_count()==2 and o.get_meta('counts_toward_baseline')==false and o.find_children('*','CollisionObject3D').is_empty());var floor;var surface
 if use:
  floor=(load('res://host/D-SIDEWALK-003.tscn')as PackedScene).instantiate();h.add_child(floor);surface=floor.get_node('Near').mesh.generate_triangle_mesh();o.position=vec(cfg.receiver_pivot_m)
 else:
  floor=StaticBody3D.new();h.add_child(floor);var c=CollisionShape3D.new();floor.add_child(c);var bb=BoxShape3D.new();bb.size=Vector3(1,.1,1);c.shape=bb;c.position.y=-.05
 await physics_frame;await physics_frame
 var space=h.get_world_3d().direct_space_state;var result={};var overall=AABB();var initial=true;var exported=[]
 for l in cfg.components:
  var node=o.get_node(l.name);var direct=pre+'/'+l.source_scene;var orig=node.transform;var basepath=direct.get_base_dir();ck(l.name+' original source scene exact native path',node.scene_file_path==direct);ck(l.name+' true authored transform/rotation and unit scale',node.position.distance_to(vec(l.local_position_m))<.000001 and node.scale.distance_to(Vector3.ONE)<.000001 and abs(rad_to_deg(node.rotation.y)-float(l.yaw_deg))<.001);ck(l.name+' original native two LOD no collider',node.get_child_count()==2 and node.find_children('*','CollisionObject3D').is_empty());var mat=node.get_node('Near').material_override as StandardMaterial3D;ck(l.name+' exact original material path and bindings',mat!=null and mat.resource_path==basepath+'/materials/'+l.material and mat==node.get_node('Far').material_override and mat.normal_enabled and mat.ao_enabled and mat.roughness_texture!=null)
  var channels={};var tmap={'BaseColor':mat.albedo_texture,'NormalGL':mat.normal_texture,'Roughness':mat.roughness_texture,'AO':mat.ao_texture}
  for key in tmap:
   var tex=tmap[key]as Texture2D;var exactpath=basepath+'/maps/'+l.map_prefix+key+'.png';ck(l.name+' '+key+' actual original native texture binding',tex!=null and tex.resource_path==exactpath);var raw=Image.load_from_file(exactpath);var imported=tex.get_image();raw.clear_mipmaps();imported.clear_mipmaps();raw.convert(Image.FORMAT_RGBA8);imported.convert(Image.FORMAT_RGBA8);var eq=raw.get_size()==imported.get_size()and raw.get_data()==imported.get_data();ck(l.name+' '+key+' decoded native exact original texture pixel bytes',eq);channels[key]={"width":raw.get_width(),"height":raw.get_height(),"raw_rgba8_sha256":sha_raw(raw.get_data()),"imported_rgba8_sha256":sha_raw(imported.get_data()),"exact_rgba8":eq}
  var trs={};
  for idx in 2:
   var tier='Near'if idx==0 else'Far';var n=node.get_node(tier)as MeshInstance3D;var m=n.mesh;var q=m.surface_get_arrays(0);var vs=q[Mesh.ARRAY_VERTEX];var nu=q[Mesh.ARRAY_NORMAL];var uv=q[Mesh.ARRAY_TEX_UV];var ids=q[Mesh.ARRAY_INDEX];
   if tier=='Near' and OS.get_environment('MASONRY_EXPORT_NATIVE')=='1':
    var pv=[];var normals=[];var texuv=[];var triangles=[]
    for j in vs.size():pv.append(arr(n.to_global(vs[j])-o.position));normals.append(arr((n.global_basis*nu[j]).normalized()));texuv.append([uv[j].x,uv[j].y])
    for ii in ids:triangles.append(ii)
    exported.append({'name':l.name,'v':pv,'normal':normals,'uv':texuv,'indices':triangles,'actual_source_mesh':n.mesh.resource_path,'world_receiver_offset_subtracted_m':arr(o.position)})
   ck(l.name+' '+tier+' original actual triangle body path and count',m.resource_path==basepath+'/meshes/'+l.mesh_prefix+tier+'.obj'and m.get_surface_count()==1 and ids.size()/3==int(l.triangles[idx]));ck(l.name+' '+tier+' original native LOD thresholds',abs(n.visibility_range_begin-(0. if idx==0 else 2.2))<.00001 and abs(n.visibility_range_end-(2.2 if idx==0 else 13.))<.00001);ck(l.name+' '+tier+' actual UV/normal arrays complete',vs.size()==nu.size() and vs.size()==uv.size());var unique={};var bad=0
   for i in vs.size():
    if not vs[i].is_finite()or not nu[i].is_finite()or not uv[i].is_finite()or abs(nu[i].length()-1.)>.001:bad+=1
    unique[str(vs[i])]=vs[i]
   ck(l.name+' '+tier+' original imported actual finite unit normals and UV',bad==0);var contacts=[];var misses=0;var under=0;var min_mm=INF;var max_mm=-INF
   for v in unique.values():
    var gp=n.to_global(v);var level=0.
    if use:
     var hit=surface.intersect_segment(gp+Vector3.UP*.15,gp-Vector3.UP*.15)
     if hit.is_empty():misses+=1;continue
     level=hit.position.y
    var dt=(gp.y-level)*1000.;min_mm=min(min_mm,dt);max_mm=max(max_mm,dt);if dt<-.025:under+=1
    if abs(dt)<=.075:contacts.append(v)
   ck(l.name+' '+tier+' all actual geometry vertices safely supported by grade, no missing floor or penetration',under==0 and misses==0 and contacts.size()>100)
   var moves=[]
   for offset in [0.,4.,-2.,0.]:
    node.transform=orig;node.position.y+=offset*.001;node.force_update_transform();n.force_update_transform();var acc=0;var lifted=0;var sunk=0;var miss=0
    for v in contacts:
     var gp=n.to_global(v);var r=space.intersect_ray(PhysicsRayQueryParameters3D.create(gp+Vector3.UP*.12,gp-Vector3.UP*.12));var level2=0.
     if r.is_empty():miss+=1;continue
     if use:
      var hit=surface.intersect_segment(gp+Vector3.UP*.15,gp-Vector3.UP*.15)
      if hit.is_empty():miss+=1;continue
      level2=hit.position.y
     var dg=(gp.y-level2)*1000.;var dp=(gp.y-r.position.y)*1000.
     if abs(dg)<=.075 and abs(dp)<.12:acc+=1
     if dg>3.9 and dp>3.85:lifted+=1
     if dg< -1.9 and dp< -1.85:sunk+=1
    ck(l.name+' '+tier+' actual moved native physical contact classification '+str(offset)+'mm',miss==0 and ((offset==0. and acc==contacts.size())or(offset==4. and lifted==contacts.size()and acc==0)or(offset== -2. and sunk==contacts.size()and acc==0)))
    moves.append({"offset_mm":offset,"supported":acc,"lifted":lifted,"sunk":sunk,"miss":miss})
   node.transform=orig;node.force_update_transform();n.force_update_transform();var bb=n.global_transform*m.get_aabb();if initial:overall=bb;initial=false
   else:overall=overall.merge(bb)
   trs[tier]={"actual_unique_vertices":unique.size(),"triangles":ids.size()/3,"actual_foot_vertices":contacts.size(),"grade_misses":misses,"under":under,"floor_clearance_range_mm":[min_mm,max_mm],"actual_native_move_control":moves}
  result[l.name]={"native_material_path":mat.resource_path,"actual_original_imported_PBR_texture_body_pixels":channels,"actual_meshes":trs}
 var pairs={};var n0=o.get_node(cfg.components[0].name);var n1=o.get_node(cfg.components[1].name);var snap=n1.transform
 for a in ['Near','Far']:
  for b in ['Near','Far']:
   var x=n0.get_node(a);var y=n1.get_node(b);var hp=hull(x);var hq=hull(y);var d=sep(hp,hq)*1000.;var before=Geometry2D.intersect_polygons(hp,hq);var delta=centroid(hp)-centroid(hq);n1.global_position+=Vector3(delta.x,0,delta.y);n1.force_update_transform();y.force_update_transform();var wrong=Geometry2D.intersect_polygons(hp,hull(y));n1.transform=snap;n1.force_update_transform();y.force_update_transform();var after=Geometry2D.intersect_polygons(hp,hull(y));var k=a+'/'+b;ck(k+' actual mixed LOD projected original mesh bodies separated',d>1. and before.is_empty());ck(k+' physically moved original subtree gives overlap wrong control',not wrong.is_empty());ck(k+' restored original mixed LOD source separated',after.is_empty());pairs[k]={"separation_lower_bound_mm":d,"before_polygon_intersections":before.size(),"moved_polygon_intersections":wrong.size(),"restored_polygon_intersections":after.size()}
 if OS.get_environment('MASONRY_EXPORT_NATIVE')=='1':
  var ex=FileAccess.open(OS.get_environment('MASONRY_EXPORT_PATH'),FileAccess.WRITE);ex.store_string(JSON.stringify(exported));ex.close()
 var report={"support_id":cfg.support_id,"new_baseline_count":0,"count":checks.size(),"failed":failed,"checks":checks,"original_receiver":use,"source":"Exact original archived bytes, actual native headless Godot 4.8 source texture+mesh import, original real sidewalk or grade reference and explicit negative controls. No graphical performance or art approval.","engine":Engine.get_version_info().string,"world_aabb_m":{"min":arr(overall.position),"max":arr(overall.end)},"original_native_components":result,"actual_mixed_lod_pairs":pairs};print('MASONRY_RESULT ',JSON.stringify(report));quit(0 if failed.is_empty()else 5)
