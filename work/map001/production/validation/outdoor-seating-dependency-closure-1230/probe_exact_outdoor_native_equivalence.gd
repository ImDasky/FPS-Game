extends SceneTree
# Same native game art source and separate candidate; no optical or real physical function claim.
const ORIGINAL="res://civic-outdoor-seating-drafts/"
const CANDIDATE="res://civic-outdoor-seating-isolated-candidate/"
const SCENES=["PF_URB_EldwickSquareCafeTable.tscn","PF_URB_AmberleyBacklessStool.tscn"]
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func _initialize()->void:call_deferred("run")
func run()->void:
 var rec=[];var checks=0;var fails=[]
 for nm in SCENES:
  var a=load(ORIGINAL+nm).instantiate();var b=load(CANDIDATE+nm).instantiate()
  var ha=Node3D.new();var hb=Node3D.new();root.add_child(ha);root.add_child(hb);ha.add_child(a);hb.add_child(b)
  var ac:StaticBody3D=a.get_node("StaticOutdoorFurniture");var bc:StaticBody3D=b.get_node("StaticOutdoorFurniture")
  var ash:CollisionShape3D=ac.get_child(0);var bsh:CollisionShape3D=bc.get_child(0)
  var af:ConcavePolygonShape3D=ash.shape;var bf:ConcavePolygonShape3D=bsh.shape
  var coll_bad=bf.get_faces().duplicate();coll_bad[0]+=Vector3(.001,0,0)
  var local_checks={"node_root_name":a.name==b.name,"furnishing_enum":a.furnishing==b.furnishing,"old_export_landmark_value":a.landmark==b.landmark,"local_transform":a.transform==b.transform,"same_actual_collision_body_count":a.find_children("*","CollisionObject3D",true,false).size()==1 and b.find_children("*","CollisionObject3D",true,false).size()==1,"same_collision_shape":af.get_faces().to_byte_array()==bf.get_faces().to_byte_array() and af.backface_collision==bf.backface_collision,"collision_transform_layers":ac.transform==bc.transform and ash.transform==bsh.transform and ac.collision_layer==bc.collision_layer and ac.collision_mask==bc.collision_mask,"collision_faces_change_negative":af.get_faces().to_byte_array()!=coll_bad.to_byte_array(),"authored_records":a.actual_records==b.actual_records,"exact_compaction_records":a.exact_compaction==b.exact_compaction}
  var roles=[]
  for tier in ["Near","Far"]:
   var oa=a.get_node(tier);var ob=b.get_node(tier)
   local_checks[tier+"_exact_children_names"]=oa.get_children().map(func(n):return n.name)==ob.get_children().map(func(n):return n.name)
   for ma:MeshInstance3D in oa.get_children():
    var mb:MeshInstance3D=ob.get_node(str(ma.name))
    var aa=ma.mesh.surface_get_arrays(0);var ba=mb.mesh.surface_get_arrays(0)
    var asurf=ma.mesh.get("_surfaces")[0];var bsurf=mb.mesh.get("_surfaces")[0]
    var raw_fields={};var exact_fields=true
    for k in asurf:
     var same=bsurf.has(k) and asurf[k]==bsurf[k];exact_fields=exact_fields and same
     raw_fields[k]={"same":same,"old_variant_type":typeof(asurf[k]),"new_variant_type":typeof(bsurf[k]) if bsurf.has(k) else -1}
     if asurf[k] is PackedByteArray:raw_fields[k].merge({"old_bytes":asurf[k].size(),"old_sha256":sha(asurf[k]),"candidate_bytes":bsurf[k].size(),"candidate_sha256":sha(bsurf[k])})
    var decoded=[]
    for i in range(aa.size()):
     var x=var_to_bytes(aa[i]);var y=var_to_bytes(ba[i]);decoded.append({"slot":i,"same_type":typeof(aa[i])==typeof(ba[i]),"same_all_bytes":x==y,"sha256":sha(x),"bytes":x.size()})
    var unchanged=var_to_bytes(aa)==var_to_bytes(ba)
    var forced_bad=ba.duplicate(true);var verts:PackedVector3Array=forced_bad[Mesh.ARRAY_VERTEX]
    verts[0]+=Vector3(.001,0,0);forced_bad[Mesh.ARRAY_VERTEX]=verts
    var raw_bad=bsurf["vertex_data"].duplicate();raw_bad[0]=raw_bad[0]^1
    var rc={"surface_count":ma.mesh.get_surface_count()==mb.mesh.get_surface_count() and ma.mesh.get_surface_count()==1,"format":ma.mesh.surface_get_format(0)==mb.mesh.surface_get_format(0),"primitive":ma.mesh.surface_get_primitive_type(0)==mb.mesh.surface_get_primitive_type(0),"decoded_bytes":unchanged,"each_array_exact":decoded.all(func(d):return d.same_type and d.same_all_bytes),"all_encoded_raw_fields":exact_fields and asurf.size()==bsurf.size(),"surface_lods":asurf.get("lods",[])==bsurf.get("lods",[]),"raw_decoded_change_negative":var_to_bytes(aa)!=var_to_bytes(forced_bad),"raw_encoded_change_negative":asurf["vertex_data"]!=raw_bad,"same_material_object":ma.mesh.surface_get_material(0)==mb.mesh.surface_get_material(0),"exact_material_path":ma.mesh.surface_get_material(0).resource_path==mb.mesh.surface_get_material(0).resource_path and str(ma.name) in ["Stone","Zinc"],"same_visibility":ma.visibility_range_begin==mb.visibility_range_begin and ma.visibility_range_end==mb.visibility_range_end and ma.visibility_range_begin_margin==mb.visibility_range_begin_margin and ma.visibility_range_end_margin==mb.visibility_range_end_margin and ma.visibility_range_fade_mode==mb.visibility_range_fade_mode and ma.visible==mb.visible,"same_aabb":ma.custom_aabb==mb.custom_aabb and ma.mesh.get_aabb()==mb.mesh.get_aabb(),"same_gi_shadow_layers":ma.gi_mode==mb.gi_mode and ma.cast_shadow==mb.cast_shadow and ma.layers==mb.layers,"same_transform":ma.transform==mb.transform and ma.get_parent().transform==mb.get_parent().transform}
    for k in rc:
     checks+=1
     if not rc[k]:fails.append(nm+"/"+tier+"/"+str(ma.name)+"/"+k)
    roles.append({"tier":tier,"role":str(ma.name),"checks":rc,"exact_surface_fields":raw_fields,"decoded_array_witnesses":decoded})
  for k in local_checks:
   checks+=1
   if not local_checks[k]:fails.append(nm+"/"+k)
  rec.append({"scene":nm,"root_checks":local_checks,"actual_collision_faces_sha256":sha(af.get_faces().to_byte_array()),"actual_mesh_roles":roles})
  ha.free();hb.free()
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
 f.store_string(JSON.stringify({"scope":"Actual simultaneous same imported native environment original and isolated source candidate. No optically rendered or adopted work.","engine":Engine.get_version_info().string,"checks":checks,"failures":fails,"actual_records":rec},"\t")+"\n")
 f.close()
 print("STRICT OUTDOOR EXACT ",checks," checks ",fails.size()," failures")
 quit(int(not fails.is_empty()))
