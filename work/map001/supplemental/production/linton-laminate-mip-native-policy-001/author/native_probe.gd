extends SceneTree
func _initialize()->void:call_deferred("run")
func run()->void:
 var mat=ResourceLoader.load("res://Map001/Props/C-TABLE-006/materials/MAT_Linton_laminate.tres")
 var table_scene=ResourceLoader.load("res://Map001/Props/C-TABLE-006/PF_LintonShopBreakroomTable.tscn")
 var counter_scene=ResourceLoader.load("res://Map001/Props/C-KITCHEN_COUNTER-001/C-KITCHEN_COUNTER-001.tscn")
 var table=table_scene.instantiate();var counter=counter_scene.instantiate();root.add_child(table);root.add_child(counter)
 var bound=[]
 for s in [table,counter]:
  var a=s.find_children("*","MeshInstance3D",true,false)
  var roles=[]
  for m in a:
   if m.material_override==mat:roles.append({"path":str(s.get_path_to(m)),"native_triangles":m.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3,"native_mesh":m.mesh.resource_path})
  bound.append({"original_scene":s.scene_file_path,"actual_same_material_mesh_nodes":roles})
 var tex={"base":mat.albedo_texture,"normal":mat.normal_texture,"roughness":mat.roughness_texture,"ao":mat.ao_texture}
 var rows={}
 var path=OS.get_environment("MIP_REPORT_DIR")
 for role in tex:
  var t=tex[role];var im=t.get_image();var src=Image.new();var se=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path))
  var sd=src.get_data();var id=im.get_data();var ni=im.get_mipmap_count()
  var lv=[];var w=im.get_width();var h=im.get_height()
  for n in range(ni+1):
   var off=im.get_mipmap_offset(n) if n>0 else 0;var end=im.get_mipmap_offset(n+1) if n<ni else id.size()
   lv.append({"level":n,"width":maxi(1,w>>n),"height":maxi(1,h>>n),"offset":off,"bytes":end-off})
  var f=FileAccess.open(path+"/"+role+"-native-raw.bin",FileAccess.WRITE);f.store_buffer(id);f.close()
  var srcfile=FileAccess.open(path+"/"+role+"-source-raw.bin",FileAccess.WRITE);srcfile.store_buffer(sd);srcfile.close()
  rows[role]={"runtime_path":t.resource_path,"native_format":im.get_format(),"source_format":src.get_format(),"source_load_ok":se==OK,"source_width":src.get_width(),"source_height":src.get_height(),"native_width":w,"native_height":h,"mipmap_count":ni,"native_total_image_bytes":id.size(),"source_level0_bytes":sd.size(),"actual_level0_equals_source_native_format":im.get_format()==src.get_format() and id.slice(0,sd.size())==sd,"levels":lv}
 var report={"engine":Engine.get_version_info().string,"actual_original_material":mat.resource_path,"original_native_shared_scene_bindings":bound,"material_values":{"normal_scale":mat.normal_scale,"normal_enabled":mat.normal_enabled,"roughness":mat.roughness,"metallic":mat.metallic,"ao_enabled":mat.ao_enabled,"texture_filter":mat.texture_filter},"textures":rows}
 var f=FileAccess.open(path+"/native.json",FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));f.close()
 print(JSON.stringify({"actual_binding_nodes":bound.map(func(x):return x.actual_same_material_mesh_nodes.size()),"native_mips":rows.keys().map(func(k):return [k,rows[k].mipmap_count]),"exact_level0":rows.keys().map(func(k):return [k,rows[k].actual_level0_equals_source_native_format])}))
 quit(0)
