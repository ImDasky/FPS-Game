extends SceneTree
# Headless native resource and actual triangle proof. Does not claim a GPU image.
var errors=[];var checks=0
func req(value:bool,description:String)->void:
 checks+=1
 if not value:errors.append(description)
func save_data(path:String,bytes:PackedByteArray)->void:
 var file=FileAccess.open(path,FileAccess.WRITE);file.store_buffer(bytes);file.close()
# Godot OBJ importer quantizes x/y by up to several micrometres. Search bordering buckets,
# then enforce Euclidean source coordinate distance on the real XYZ records. Rounding alone
# straddles a bin without indicating a missing point; nearest may not match an arbitrary site.
func measured_match(points:Dictionary,f:Array)->Variant:
 var p=Vector2(f[0],f[1]);var k=Vector2i(roundi(p.x*100000.),roundi(p.y*100000.));var best=INF;var found=null
 for x in [-1,0,1]:
  for y in [-1,0,1]:
   var k2=k+Vector2i(x,y)
   if points.has(k2):
    var v:Vector3=points[k2];var dist=p.distance_to(Vector2(v.x,v.y))
    if dist<best and dist<.000010:best=dist;found=v
 return found
func _initialize():call_deferred("run")
func run():
 var direct="res://";var out="res://native-panels/";DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
 var spec=JSON.parse_string(FileAccess.get_file_as_string(direct+"authored-shape-and-normal.json"))
 var raw=load(direct+"MAT_URB_Corrugated_Iron_001.tres") as StandardMaterial3D;var shaped=load(direct+"MAT_URB_Corrugated_Iron_Shaped_001.tres") as StandardMaterial3D
 req(raw!=null and shaped!=null,"native resources load");req(raw.normal_texture!=shaped.normal_texture,"flat and physical routes must have distinct normal inputs")
 for prop in ["albedo_texture","roughness_texture","metallic_texture","ao_texture"]:req(raw.get(prop)==shaped.get(prop),"original shared input "+prop)
 var native_img=shaped.normal_texture.get_image();var src_img=Image.new();src_img.load_png_from_buffer(FileAccess.get_file_as_bytes(shaped.normal_texture.resource_path));native_img.clear_mipmaps();src_img.clear_mipmaps();native_img.convert(Image.FORMAT_RGB8);src_img.convert(Image.FORMAT_RGB8)
 req(native_img.get_width()==2048 and native_img.get_height()==2048 and native_img.get_data()==src_img.get_data(),"all native residual level-zero RGB bytes");var images_size=native_img.get_data_size()
 var p=load(direct+"PF_URB_Corrugated_FiveRib_Recovery.tscn") as PackedScene;req(p!=null,"native scene");var obj=p.instantiate();root.add_child(obj);var metrics=[]
 for paper in spec["meshes"]:
  var tier=paper["tier"];var ob=obj.get_node(tier);req(ob.mesh!=null and ob.mesh.get_surface_count()==2,tier+" surfaces");req(ob.get_active_material(0)==(raw if tier=="FlatControl" else shaped),tier+" material slot");req(ob.get_active_material(1) is BaseMaterial3D,tier+" cut material")
  var native_tris=0;var worst_uv=0.;var front={};var back={}
  for side in ob.mesh.get_surface_count():
   var a=ob.mesh.surface_get_arrays(side);var v=a[Mesh.ARRAY_VERTEX];var n=a[Mesh.ARRAY_NORMAL];var uv=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX];var t=a[Mesh.ARRAY_TANGENT]
   req(v.size()==n.size() and n.size()==uv.size() and t.size()==v.size()*4,tier+" native normals/uv/tangents/"+str(side))
   native_tris+=ix.size()/3;var stem=out+tier+"-"+str(side)
   for pair in [["xyz.f32",v],["norm.f32",n],["uv.f32",uv],["tri.i32",ix],["tan.f32",t]]:save_data(stem+"-"+pair[0],pair[1].to_byte_array())
   if side==0:
    for i in v.size():
     var expected_uv=Vector2((460.5+v[i].x/.000546875)/2048.,(1550.5-v[i].y/.000546875)/2048.);worst_uv=maxf(worst_uv,expected_uv.distance_to(uv[i]))
     var xy=Vector2i(roundi(v[i].x*100000.),roundi(v[i].y*100000.))
     if n[i].z>0.1:front[xy]=v[i]
     elif n[i].z<-.1:back[xy]=v[i]
  req(native_tris==int(paper["triangles"]),tier+" surviving native triangle count");req(worst_uv<.00057,tier+" scan-to-engine UV center")
  var max_err=0.;var minz=999.;var maxz=-999.;var xy_err=0.
  for pin in paper["pins"]:
   var f=pin["front_native_m"];var b=pin["back_native_m"]
   var fp=measured_match(front,f);var bp=measured_match(back,b);req(fp!=null and bp!=null,tier+" front and back meet measured XY tolerance")
   if fp!=null and bp!=null:
    max_err=maxf(max_err,maxf(absf(fp.z-f[2]),absf(bp.z-b[2])))
    xy_err=maxf(xy_err,maxf(Vector2(f[0],f[1]).distance_to(Vector2(fp.x,fp.y)),Vector2(b[0],b[1]).distance_to(Vector2(bp.x,bp.y))))
   var wrong=[f[0]+.00010,f[1],f[2]];req(measured_match(front,wrong)==null,tier+" false 0.10mm shifted registration rejected")
  for val in front.values():minz=minf(minz,val.z);maxz=maxf(maxz,val.z)
  req(max_err<.000021,tier+" displacement coordinates");req((maxz-minz<.00002) if tier=="FlatControl" else (maxz-minz>.017),tier+" relief vs flat rejection")
  metrics.append({"tier":tier,"triangles":native_tris,"distinct_native_front_xyz_locations":front.size(),"actual_native_front_range_m":[minz,maxz],"source_probe_sites":paper["pins"].size(),"maximum_registered_frontback_error_m":max_err,"maximum_native_uv_delta":worst_uv,"maximum_measured_xy_source_error_m":xy_err})
 var r={"actual_engine":Engine.get_version_info().string,"scope":"Cold Godot physical scan witness, labeled recovery revision, not original binary or live map/GPU result.","source_to_native_probe_records":metrics,"distinct_checks":checks,"full_native_residual_RGB8_level0_equal":true,"compared_bytes":images_size,"errors":errors}
 var ff=FileAccess.open(out+"native-proof.json",FileAccess.WRITE);ff.store_string(JSON.stringify(r,"\t")+"\n");ff.close();print("corrugated proof checks ",checks," errors ",errors.slice(0,5));quit(0 if errors.is_empty() else 1)
