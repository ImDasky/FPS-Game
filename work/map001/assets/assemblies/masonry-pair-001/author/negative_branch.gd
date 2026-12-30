extends SceneTree
func _initialize():call_deferred('run')
func run():
 var p=JSON.parse_string(FileAccess.get_file_as_string('res://layout.json'));var out=[];var root_path='res://work/map001/assets/'
 for l in p.components:
  var base=(root_path+l.source_scene).get_base_dir();var refs=[base+'/meshes/'+l.mesh_prefix+'Near.obj',base+'/meshes/'+l.mesh_prefix+'Far.obj',base+'/materials/'+l.material]
  for k in ['BaseColor','NormalGL','Roughness','AO']:refs.append(base+'/maps/'+l.map_prefix+k+'.png')
  var present=[];var missing=[];var engine_exists_but_missing_raw=[];var raw_presence={}
  for r in refs:
   var actual=FileAccess.file_exists(r);var claimed=ResourceLoader.exists(r);raw_presence[r]={"raw_file_exists":actual,"resource_loader_exists":claimed}
   if actual:present.append(r)
   else:
    missing.append(r)
    if claimed:engine_exists_but_missing_raw.append(r)
  var pf=load(root_path+l.source_scene)as PackedScene;var inst=pf.instantiate()if pf!=null else null;var ready=inst!=null and inst.get_node_or_null('Near')!=null and inst.get_node_or_null('Far')!=null;var near_ready=false;var far_ready=false
  if ready:
   var nn=inst.get_node('Near');var ff=inst.get_node('Far');near_ready=nn.mesh!=null and nn.material_override!=null and nn.material_override.albedo_texture!=null;far_ready=ff.mesh!=null and ff.material_override!=null and ff.material_override.albedo_texture!=null
  out.append({'asset_id':l.asset_id,'missing_runtime_original_resource_paths':missing,'present_runtime_original_resource_paths':present,'raw_and_engine_presence':raw_presence,'resource_loader_exists_false_positive_without_source':engine_exists_but_missing_raw,'packedscene_returned':pf!=null,'near_required_resources_present':near_ready,'far_required_resources_present':far_ready,'actual_usable':ready and near_ready and far_ready and missing.is_empty()});if inst!=null:inst.free()
 print('MASONRY_NEGATIVE ',JSON.stringify({'pinned_branch_currently_missing_files_only_fixture':true,'actual_native_components':out,'expected_unusable':true}));quit(0)
