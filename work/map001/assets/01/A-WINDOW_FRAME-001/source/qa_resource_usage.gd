extends SceneTree
const SC=preload("res://assets/map001/architecture/A-WINDOW_FRAME-001/PF_URB_Recessed_Four_Mitre_Window_001.tscn")
func _initialize()->void:call_deferred('run')
func run()->void:
 var w=SC.instantiate();root.add_child(w);var w2=SC.instantiate();root.add_child(w2);w2.position.x=2;await process_frame
 var ids={};var mats={};var sums={};var tex={};var ends={};var nc=0;var f=FileAccess.open(OS.get_environment('WINDOW_OUT')+'/resource-usage.json',FileAccess.WRITE);var err=[]
 for lv in ['Near','Far']:
  var tris=0;var slots=0;var stream_est=0
  for n in w.get_node(lv).get_children():
   var m:Mesh=n.mesh;var a=m.surface_get_arrays(0);var id=m.get_rid().get_id();var mat:StandardMaterial3D=n.material_override;var ba=0
   for cid in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
    ba+=a[cid].to_byte_array().size()
   if m.get_rid()!=w2.get_node(lv+'/'+String(n.name)).mesh.get_rid():err.append('cloned geometry')
   if mat.get_rid()!=w2.get_node(lv+'/'+String(n.name)).material_override.get_rid():err.append('cloned material')
   if not ids.has(id):ids[id]=ba
   tris+=a[Mesh.ARRAY_INDEX].size()/3;slots+=m.get_surface_count();stream_est+=ba;mats[mat.resource_path]=true
   var filters=[]
   for yy in ['albedo_texture','normal_texture','roughness_texture','ao_texture']:
    var tx:Texture2D=mat.get(yy)
    if tx!=null and not tex.has(tx.resource_path):
     var im=tx.get_image();tex[tx.resource_path]={'stored_w':im.get_width(),'stored_h':im.get_height(),'format':im.get_format(),'mips_after_base':im.get_mipmap_count(),'decoded_cpu_bytes':im.get_data_size()}
   if (lv=='Near' and n.visibility_range_end!=10.) or (lv=='Far' and n.visibility_range_begin!=10.):err.append('wrong LOD switch')
  sums[lv]={'triangles':tris,'surface_submissions_if_all_in_view_one_pass':slots,'CPU_readback_stream_bytes_including_indices':stream_est}
 var meshbytes=0;for v in ids.values():meshbytes+=v
 var texbytes=0;for v in tex.values():texbytes+=v.decoded_cpu_bytes
 var frags=0;for n in w.get_node('FrameOnly').get_children():if n is CollisionShape3D:nc+=1
 if nc!=12 or ids.size()!=12 or mats.size()!=2 or tex.size()!=3 or sums.Near.triangles!=5776 or sums.Far.triangles!=1280:err.append('resource counts')
 var r={'mode':'Native Godot actual resources, shared between two instances in 4.8 headless. Surface count is not a measured draw call. Original PNG/imported Images CPU readback only, not target GPU memory/frame time.','data':sums,'unique_mesh_resource_handles':ids.size(),'sum_unique_unpacked_position_normal_tangent_uv_index_bytes':meshbytes,'unique_actual_materials':mats.keys(),'original_textures':tex,'sum_unique_decoded_image_bytes_with_existing_import_mips':texbytes,'collision_box_count':nc,'audio_particles_fragments':0,'instances_share_mesh_and_material_handles':not err.has('cloned geometry') and not err.has('cloned material'),'target_GPU_ms':null,'measured_draw_calls':null,'warnings':['Only three original 512px native powder maps are bound. No glass plane, fracture, particle, light, sound or target GPU benchmark belongs to this frame.'],'errors':err,'pass':err.is_empty()}
 f.store_string(JSON.stringify(r,'  ')+'\n');f.close();print('NATIVE_RESOURCES ',r.pass,' ',sums,' unique bytes ',meshbytes,' ',err);quit(0 if err.is_empty() else 4)
