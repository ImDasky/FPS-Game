extends SceneTree
const BASE="res://Map001/Props/C-PLATE_CUP_BOTTLE-001/"
var errors=[]
var rows=[]
func _initialize(): call_deferred("run")
func run():
 var packed:PackedScene=load(BASE+"C-PLATE_CUP_BOTTLE-001.tscn")
 var inst=packed.instantiate();root.add_child(inst)
 var mat=inst.get_node("Near").get_active_material(0)
 for entry in [
  ["BaseColor",mat.albedo_texture,Vector2i(473,246),Vector3i(179,188,163)],
  ["BaseColor",mat.albedo_texture,Vector2i(1002,192),Vector3i(141,108,81)],
  ["NormalGL",mat.normal_texture,Vector2i(968,160),Vector3i(126,110,254)],
  ["Roughness",mat.roughness_texture,Vector2i(948,205),Vector3i(212,212,212)]]:
   var path=BASE+"textures/RookMug_"+str(entry[0])+".png"
   if entry[1].resource_path!=path:errors.append("unexpected resolved role")
   var raw=Image.new();raw.load_png_from_buffer(FileAccess.get_file_as_bytes(path))
   var expected:Vector3i=entry[3];var p:Vector2i=entry[2];var c=raw.get_pixelv(p);var rgb=Vector3i(c.r8,c.g8,c.b8)
   if rgb!=expected:errors.append("wrong PNG bytes at "+str(p))
   var rec={"role":entry[0],"pixel":str(p),"source_png_rgb8":str(rgb),"bound_to_native_prefab":entry[1].resource_path==path}
   
   var conf=ConfigFile.new();conf.load(path+".import")
   var ref=conf.get_value("remap","path","");var imported_file=FileAccess.open(ref,FileAccess.READ)
   if not imported_file or imported_file.get_length()<1:errors.append("missing imported compressed resource")
   else:rec["compiled_import_present"]=true
   # Headless dummy backend can return a blank pixel image. Report support, never
   # substitute a source-file pixel for a decoded GPU/runtime image.
   var im:Image=entry[1].get_image()
   if im!=null:
    var dc=im.get_pixelv(p);var dr=Vector3i(dc.r8,dc.g8,dc.b8)
    rec["headless_texture_get_image_rgb8"]=str(dr)
    rec["decoded_rgb_matches_source"]=dr==rgb
    if dr!=rgb:errors.append("wrong decoded import color at "+str(p))
   else:
    rec["headless_texture_get_image_rgb8"]=null;errors.append("import cannot expose headless CPU image")
   rows.append(rec)
 print(JSON.stringify({"pass":errors.is_empty(),"errors":errors,"rows":rows,"scope":"Native material slot bindings + compiled lossless Godot import decoded on CPU, held against exact source PNG channel values, not GPU pixels."}))
 inst.free();quit(0 if errors.is_empty() else 1)
