extends SceneTree
const FORMS=[
 {"id":"J-SKYLINE_LANDMARK-001","family":"skyline","form":0,"field":"landmark","scene":"res://civic-skyline-landmark-drafts/PF_URB_BelfordClockTower.tscn"},
 {"id":"J-SKYLINE_LANDMARK-002","family":"skyline","form":1,"field":"landmark","scene":"res://civic-skyline-landmark-drafts/PF_URB_AlderlineSteppedTower.tscn"},
 {"id":"J-DISTANT_BUILDING-002","family":"distant","form":0,"field":"building_form","scene":"res://civic-distant-building-drafts/PF_URB_WeldmereGabledTerrace.tscn"},
 {"id":"J-DISTANT_BUILDING-003","family":"distant","form":1,"field":"building_form","scene":"res://civic-distant-building-drafts/PF_URB_CairnwickSawtoothHall.tscn"}]
var pass_count=0
var failures=[]
var controls=[]
var all_nodes=[]
func _initialize()->void:call_deferred("_run")
func ck(ok:bool,name:String)->void:
 if ok:pass_count+=1
 else:failures.append(name);print("FAIL ",name)
func digest(x:Variant)->String:
 var c=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(var_to_bytes(x));return c.finish().hex_encode()
func wire(v:Variant)->Variant:
 if v is Resource:return {"resource_class":v.get_class(),"resource_path":v.resource_path,"same_process_instance_id":v.get_instance_id()}
 if v is Object:return {"object_type":v.get_class(),"same_process_instance_id":v.get_instance_id()}
 return v
func storage(node:Object,skip:Array)->Dictionary:
 var result={}
 for p in node.get_property_list():
  if (p.usage & PROPERTY_USAGE_STORAGE)!=0 and p.name not in skip:
   result[p.name]=digest(wire(node.get(p.name)))
 return result
func surface(m:ArrayMesh)->Dictionary:
 var entries=[]
 for i in range(m.get_surface_count()):
  var enc=RenderingServer.mesh_get_surface(m.get_rid(),i);var e={}
  for k in enc:
   if k!="material":e[k]=digest(enc[k])
  var mat=m.surface_get_material(i)
  var arr=m.surface_get_arrays(i)
  var lod_format={"surface_count":m.get_surface_count(),"array_len":m.surface_get_array_len(i),"array_index_len":m.surface_get_array_index_len(i),"surface_format":m.surface_get_format(i),"primitive":m.surface_get_primitive_type(i),"name":m.surface_get_name(i)}
  var mat_data={"path":mat.resource_path,"identity":mat.get_instance_id(),"server_rid":str(RenderingServer.mesh_surface_get_material(m.get_rid(),i)),"storage_prop_hashes":storage(mat,[])}
  # Material resources, including actual imported textures and their resource identity, are unchanged.
  entries.append({"encoded_all_fields_except_material_rid":e,"decoded_complete_arrays_sha256":digest(arr),"decoded_blend_shapes_sha256":digest(m.surface_get_blend_shape_arrays(i)),"server_decoded_complete_arrays_sha256":digest(RenderingServer.mesh_surface_get_arrays(m.get_rid(),i)),"format_and_surface":lod_format,"material":mat_data,"decoded_serialized_bytes":var_to_bytes(arr).size()})
 return {"surfaces":entries,"mesh_aabb_hash":digest(m.get_aabb()),"decoded_all_faces_sha256":digest(m.get_faces()),"mesh_surface_count":m.get_surface_count(),"blend_shape_count":m.get_blend_shape_count()}
func snapshot(p:Node3D)->Dictionary:
 var roles={};var tiers={};var ids={}
 for nm in ["Near","Far"]:
  var tier=p.get_node(nm) as Node3D
  tiers[nm]={"properties":storage(tier,["script"]),"name":str(tier.name),"owner_is_null":tier.owner==null,"child_order":[]}
  for n:MeshInstance3D in tier.get_children():
   var key=nm+"/"+str(n.name)
   tiers[nm].child_order.append(str(n.name))
   roles[key]={"node_name":str(n.name),"owner_is_null":n.owner==null,"stored_node_properties":storage(n,["mesh","script"]),"global_transform_sha256":digest(n.global_transform),"geometry":surface(n.mesh)}
   ids[key]=n.mesh.get_instance_id()
 return {"root_props":storage(p,["script"]),"root_name":str(p.name),"root_owner_is_null":p.owner==null,"collision_count":p.find_children("*","CollisionObject3D",true,false).size(),"light_count":p.find_children("*","Light3D",true,false).size(),"audio_count":p.find_children("*","AudioStreamPlayer3D",true,false).size(),"actual_records_sha256":digest(p.actual_records),"tier_records":tiers,"roles":roles,"mesh_ids":ids}
func truth(s:Dictionary)->Dictionary:
 var a=s.duplicate(true);a.erase("mesh_ids");return a
func spawn(packed:PackedScene,form:Dictionary,idx:int,wrapper:Script=null)->Dictionary:
 var container=Node3D.new();root.add_child(container);all_nodes.append(container)
 var t=Time.get_ticks_usec();var n=packed.instantiate() as Node3D
 if wrapper!=null:
  var value=n.get(form.field);n.set_script(wrapper);n.set(form.field,value)
 n.position=Vector3(float(idx)*4.25,0.07*idx,-30.0-float(idx)*2.3)
 n.rotation.y=0.21*idx
 container.add_child(n)
 return {"node":n,"elapsed_usec":Time.get_ticks_usec()-t}
func control(name:String,ok:bool)->void:
 controls.append({"name":name,"rejected_or_isolated":ok});ck(ok,name)
func _run()->void:
 var a=OS.get_cmdline_user_args()
 var cache=load(a[0]);var skyline=load(a[1]) as Script;var distant=load(a[2]) as Script
 ck(cache!=null and skyline!=null and distant!=null,"actual candidate helper and wrapper scripts load")
 var t=Time.get_ticks_usec();ck(cache.preflight(),"exact frozen raw source graph preflight");var preflight_usec=Time.get_ticks_usec()-t
 cache.clear_for_new_test()
 var forms=[];var all_candidate_meshes={};var baseline_total_ids={};var cache_total_ids={}
 var all_candidate_nodes=[]
 for form in FORMS:
  var packet=load(form.scene) as PackedScene;var wrapper=skyline if form.family=="skyline" else distant
  var originals=[];var candidates=[];var original_states=[];var candidate_states=[];var baseline_times=[];var candidate_times=[]
  for i in range(3):
   var r=spawn(packet,form,i);originals.append(r.node);baseline_times.append(r.elapsed_usec);original_states.append(snapshot(r.node))
   var candidate_packet=load(a[4]+"/"+str(form.scene).get_file()) as PackedScene if a.size()>4 else packet
   var c=spawn(candidate_packet,form,i,null if a.size()>4 else wrapper);candidates.append(c.node);candidate_times.append(c.elapsed_usec);candidate_states.append(snapshot(c.node))
   ck(truth(original_states[i])==truth(candidate_states[i]),form.id+" instance "+str(i)+" all exact root/tier/mesh encoded+decoded/material/transforms/visibility state")
   ck(original_states[i].collision_count==0 and candidate_states[i].collision_count==0 and candidate_states[i].light_count==0 and candidate_states[i].audio_count==0,form.id+" instance "+str(i)+" inert nonplayable scene")
  all_candidate_nodes.append(candidates)
  var role_evidence={}
  for key in original_states[0].roles:
   var first=original_states[0].roles[key];var original_ids=[];var candidate_ids=[]
   for i in range(3):
    var o=original_states[i].roles[key];var c=candidate_states[i].roles[key]
    ck(o.geometry==first.geometry and c.geometry==first.geometry,form.id+" "+key+" exact encoded+decoded same-form geometry all instances "+str(i))
    original_ids.append(original_states[i].mesh_ids[key]);candidate_ids.append(candidate_states[i].mesh_ids[key])
    baseline_total_ids[original_ids[-1]]=true;cache_total_ids[candidate_ids[-1]]=true
   ck(original_ids[0]!=original_ids[1] and original_ids[0]!=original_ids[2] and original_ids[1]!=original_ids[2],form.id+" "+key+" baseline distinct mesh resources")
   ck(candidate_ids[0]==candidate_ids[1] and candidate_ids[0]==candidate_ids[2],form.id+" "+key+" true immutable cached mesh resource identity")
   ck(not all_candidate_meshes.has(candidate_ids[0]),form.id+" "+key+" cross-role/form resource nonalias")
   all_candidate_meshes[candidate_ids[0]]=form.id+"/"+key
   role_evidence[key]={"actual_full_encoded_decoded_surface_baseline_and_candidate":first.geometry,"stored_node_hashes":first.stored_node_properties,"original_instance_mesh_ids":original_ids,"candidate_instance_mesh_ids":candidate_ids}
  var first_node=candidates[0].get_node("Near").get_child(0) as MeshInstance3D
  var second_node=candidates[1].get_node("Near").get_child(0) as MeshInstance3D
  var base_truth=truth(candidate_states[0]);var second_truth=truth(candidate_states[1])
  first_node.visible=false
  control(form.id+" planted visibility mismatch detected and second instance untouched",truth(snapshot(candidates[0]))!=base_truth and truth(snapshot(candidates[1]))==second_truth)
  first_node.visible=true
  var x=first_node.position;first_node.position.x+=0.125
  control(form.id+" planted transform mismatch detected and second instance untouched",truth(snapshot(candidates[0]))!=base_truth and truth(snapshot(candidates[1]))==second_truth)
  first_node.position=x
  var bb=first_node.custom_aabb;first_node.custom_aabb=AABB(bb.position+Vector3(.001,0,0),bb.size)
  control(form.id+" planted AABB mismatch detected",truth(snapshot(candidates[0]))!=base_truth)
  first_node.custom_aabb=bb
  var role=first_node.name;var n=candidates[0].actual_records.Near.triangle_counts[role]
  candidates[0].actual_records.Near.triangle_counts[role]=n+1
  control(form.id+" per-instance original metadata independent",truth(snapshot(candidates[0]))!=base_truth and truth(snapshot(candidates[1]))==second_truth)
  candidates[0].actual_records.Near.triangle_counts[role]=n
  var oldmesh=first_node.mesh;var arr=oldmesh.surface_get_arrays(0).duplicate(true);var verts:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
  verts[0]+=Vector3(.002,0,0);arr[Mesh.ARRAY_VERTEX]=verts
  var wrong=ArrayMesh.new();wrong.add_surface_from_arrays(oldmesh.surface_get_primitive_type(0),arr);wrong.surface_set_material(0,oldmesh.surface_get_material(0));first_node.mesh=wrong
  var changed_geom=surface(wrong)
  control(form.id+" independent encoded and decoded altered-mesh control detected",changed_geom.surfaces[0].decoded_complete_arrays_sha256!=surface(oldmesh).surfaces[0].decoded_complete_arrays_sha256 and changed_geom.surfaces[0].encoded_all_fields_except_material_rid!=surface(oldmesh).surfaces[0].encoded_all_fields_except_material_rid)
  control(form.id+" original and second instance resources untouched by planted separate replacement",second_node.mesh==oldmesh and truth(snapshot(candidates[1]))==second_truth)
  first_node.mesh=oldmesh
  control(form.id+" all exact original invariant state restored",truth(snapshot(candidates[0]))==base_truth and truth(snapshot(candidates[1]))==second_truth)
  var bad=packet.instantiate();var value=bad.get(form.field);bad.set_script(wrapper);bad.set(form.field,value)
  var other=form.family+":"+str(1-int(form.form))
  control(form.id+" wrong same-family form restore rejected",not cache.restore_form(bad,other,cache.SOURCE_TOKEN) and bad.get_child_count()==0)
  var wrong_family=("distant" if form.family=="skyline" else "skyline")+":"+str(form.form)
  control(form.id+" wrong cross-family form restore rejected",not cache.restore_form(bad,wrong_family,cache.SOURCE_TOKEN) and bad.get_child_count()==0)
  bad.free()
  var bytes=0
  for k in role_evidence:
   for surf in role_evidence[k].actual_full_encoded_decoded_surface_baseline_and_candidate.surfaces:bytes+=surf.decoded_serialized_bytes
  forms.append({"asset_id":form.id,"original_scene":form.scene,"original_ready_setup_usec":baseline_times,"candidate_miss_then_hits_ready_setup_usec":candidate_times,"same_role_count":role_evidence.size(),"one_form_decoded_array_serialized_bytes":bytes,"actual_records_sha256":original_states[0].actual_records_sha256,"all_invariants_exact":true,"actual_role_evidence":role_evidence})
 control("stale source token rejected",not cache.contract_valid("skyline:0","stale-invalid-token"))
 control("unknown family/form key rejected",not cache.contract_valid("skyline:99",cache.SOURCE_TOKEN))
 ck(baseline_total_ids.size()==78 and cache_total_ids.size()==26,"actual resource identity cardinality 78 original vs 26 cached for 12 instances")
 # Same detached actual existing source 4m metric reference used by frozen prior native tests.
 var ref=load("res://D-SIDEWALK-001.tscn").instantiate();root.add_child(ref)
 var stock_scales=[]
 for tier in ["Near","Far"]:
  var lo=INF;var hi=-INF
  for m:MeshInstance3D in ref.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for v in m.mesh.get_faces():var z=m.to_global(v).z;lo=minf(lo,z);hi=maxf(hi,z)
  ck(absf(hi-lo-4.0)<0.00001,"native original stock metric receiver "+tier)
  stock_scales.append(hi-lo)
 var report={"scope":"Detached existing source immutable shared ArrayMesh native comparison; exact complete encoded/decoded attributes and same original resources. No GPU/export/live map/performance or full art claim.","engine":Engine.get_version_info().string,"actual_source_contract_preflight_usec":preflight_usec,"actual_native_pass_count":pass_count,"failures":failures,"controls":controls,"actual_original_same_form_mesh_ids":baseline_total_ids.size(),"actual_candidate_same_form_mesh_ids":cache_total_ids.size(),"actual_original_near_far_metric_receiver_m":stock_scales,"forms":forms}
 var file=FileAccess.open(a[3],FileAccess.WRITE);file.store_string(JSON.stringify(report));file.close()
 print("SCENERY_RESOURCE_REUSE ",pass_count," failures ",failures," source_preflight_usec ",preflight_usec)
 print("FORM_TIMINGS ",forms.map(func(f):return [f.asset_id,f.original_ready_setup_usec,f.candidate_miss_then_hits_ready_setup_usec]))
 cache.clear_for_new_test()
 quit(int(not failures.is_empty()))
