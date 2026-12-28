extends SceneTree
var failures=[]
var detail={}
func put(ok:bool,key:String):
 if not ok:failures.append(key)
func _initialize():call_deferred("run")
func run():
 var movie=JSON.parse_string(FileAccess.get_file_as_string("res://project-index.json"));var game=Node3D.new();root.add_child(game)
 var asset_count=0;var mesh_count=0;var role_count=0;var actual_mesh={};var actual_mat={};var exercised=[];var textured=[];var missing=[]
 for e in movie.assets:
  var scene=e["scene"];var pack=load(scene) as PackedScene
  put(pack!=null and pack.can_instantiate(),"cannot open "+scene);if pack==null:continue
  var n=pack.instantiate();game.add_child(n);asset_count+=1;put(n.is_inside_tree(),scene+" root not entered")
  var okroles=0;var rcount=0;var tri=0
  for m in e.roles:
   var node=n.get_node_or_null(NodePath(m.node))
   put(node is MeshInstance3D,scene+" missing MeshInstance "+m.node);if node==null or not node is MeshInstance3D:continue
   var me=node.mesh;put(me is ArrayMesh,scene+" invalid ArrayMesh "+m.node);if me==null:continue
   put(me.get_surface_count()>0,scene+" no actual mesh surfaces "+m.node)
   var rowok=true
   if m.mesh!="":
    var expected=load(m.mesh);rowok=rowok and expected!=null and expected==me and me.resource_path.simplify_path()==m.mesh
   var mat=node.material_override if node.material_override!=null else node.get_active_material(0)
   put(mat!=null,scene+" no native material "+m.node)
   if m.material!="":
    var em=load(m.material);rowok=rowok and em!=null and em==mat and mat.resource_path.simplify_path()==m.material
   put(rowok,scene+" resource substitution "+m.node);if rowok:okroles+=1
   var count=me.surface_get_array_index_len(0)/3 if me.surface_get_array_index_len(0)>0 else me.surface_get_array_len(0)/3
   put(count>0,scene+" empty triangulation "+m.node)
   tri+=count;rcount+=1;mesh_count+=1;actual_mesh[me.get_instance_id()]=true
   if mat!=null:actual_mat[mat.get_instance_id()]=true
  role_count+=okroles;exercised.append({"scene":scene,"registered_id":str(n.get_meta("asset_id","<absent>")),"mesh_roles":rcount,"matching_explicit_resource_roles":okroles,"triangles_summed_across_tiers":tri})
 for path in movie.pngs:
  var tx=load(path) as Texture2D
  put(tx!=null,"missing texture "+path);if tx==null:continue
  var renderim=tx.get_image();var source=Image.new();var err=source.load_png_from_buffer(FileAccess.get_file_as_bytes(path))
  if renderim==null or err!=OK:put(false,"unreadable PNG "+path);continue
  var mips=renderim.get_mipmap_count()
  if renderim.is_compressed():
   var err2=renderim.decompress();if err2!=OK:put(false,"could not decode "+path);continue
  renderim.clear_mipmaps();renderim.convert(Image.FORMAT_RGBA8);source.convert(Image.FORMAT_RGBA8);var same=renderim.get_data()==source.get_data()
  textured.append({"path":path,"same_decoded_level0":same,"mips":mips,"width":tx.get_width(),"height":tx.get_height()})
  put(same,"decoded level0 changed "+path)
 for path in movie.referenced_paths:
  if not ResourceLoader.exists(path):missing.append(path)
 put(missing.is_empty(),"unresolved explicit dependencies "+str(missing))
 await physics_frame
 print("JOINT_NATIVE ",JSON.stringify({"scope":"Godot actual joint resource import and same-tree instantiation only, not game integration, Godot pixels or performance.","engine":Engine.get_version_info().string,"instantiated":asset_count,"mesh_role_total":mesh_count,"exact_explicit_resource_roles":role_count,"distinct_loaded_meshes":actual_mesh.size(),"distinct_loaded_materials":actual_mat.size(),"scenes":exercised,"actual_textures":textured,"missing_refs":missing,"failed":failures}))
 quit(0 if failures.is_empty() else 2)
