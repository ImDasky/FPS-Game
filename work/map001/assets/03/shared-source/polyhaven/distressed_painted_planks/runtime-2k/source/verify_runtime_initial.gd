extends SceneTree
const BASE="res://work/map001/assets/03/shared-source/polyhaven/distressed_painted_planks/runtime-2k/"
var failures: Array = []
var checks:Array = []
func _initialize():
 call_deferred("run")
func check(label:String,good:bool,details:Variant=null):
 checks.append({"test":label,"pass":good,"details":details})
 if not good: failures.append(label)
func sha(bytes:PackedByteArray)->String:
 var h=HashingContext.new()
 h.start(HashingContext.HASH_SHA256)
 h.update(bytes)
 return h.finish().hex_encode()
func flags(path:String)->Dictionary:
 var c=ConfigFile.new()
 var e=c.load(path+".import")
 var d={"load_error":e}
 if e==OK:
  for sec in c.get_sections():
   d[sec]={}
   for key in c.get_section_keys(sec):
    d[sec][key]=str(c.get_value(sec,key))
 return d
func get_img_info(i:Image)->Dictionary:
 if i==null or i.is_empty():return {"valid":false}
 var bytes=i.get_data()
 var base_size=i.get_mipmap_offset(1) if i.has_mipmaps() else bytes.size()
 return {"valid":true,"format":i.get_format(),"width":i.get_width(),"height":i.get_height(),"mipmaps":i.has_mipmaps(),"mip_count":i.get_mipmap_count(),"all_bytes":bytes.size(),"base_bytes":base_size,"base_sha256":sha(bytes.slice(0,base_size))}
func run():
 var args=OS.get_cmdline_user_args()
 if args.size()!=1:
  quit(4);return
 var cfg=JSON.parse_string(FileAccess.get_file_as_string(BASE+"conversion.json"))
 var results=[]
 for r in cfg["roles"]:
  var role:String=r["role"]
  var p=BASE+r["runtime_filename"]
  var img=Image.new()
  var e=img.load(ProjectSettings.globalize_path(p))
  var d=get_img_info(img)
  var f=flags(p)
  var tex=load(p) if ResourceLoader.exists(p) else null
  var t:Image=tex.get_image() if tex is Texture2D else null
  var n=get_img_info(t)
  check(role+" direct supported decoded",e==OK and d["valid"] and d.get("width",0)==2048 and d.get("height",0)==2048,d)
  check(role+" imported actual resource",tex is Texture2D and n["valid"] and n.get("width",0)==2048 and n.get("height",0)==2048,n)
  var params:Dictionary=f.get("params",{})
  check(role+" explicit lossless source data flags",params.get("compress/mode")=="0" and params.get("detect_3d/compress_to")=="0" and params.get("process/normal_map_invert_y")=="false" and params.get("process/size_limit")=="0" and params.get("process/hdr_as_srgb")=="false" and params.get("process/fix_alpha_border")=="false",params)
  check(role+" correct normal map setting",params.get("compress/normal_map")==("1" if role=="nor_gl" else "2"))
  check(role+" correct mip policy",params.get("mipmaps/generate")==("false" if role=="disp" else "true") and n.get("mipmaps",false)==(role!="disp"),n)
  if role!="disp" and d["valid"] and n["valid"]:
   # All runtime files are native RGB8 or L8. Godot may internally hold RGBA8;
   # compare exact logical base codes without permitting a changed color/normal field.
   var target_format=Image.FORMAT_RGB8 if role in ["diff","nor_gl"] else Image.FORMAT_L8
   var direct_base:Image=img.get_region(Rect2i(0,0,2048,2048))
   var import_base:Image=t.get_region(Rect2i(0,0,2048,2048))
   direct_base.convert(target_format)
   import_base.convert(target_format)
   var ds=sha(direct_base.get_data())
   var ns=sha(import_base.get_data())
   check(role+" full 2048² lossless direct code array",ds==r["expected_native_base_codes_sha256"],ds)
   check(role+" full 2048² native imported base codes",ns==r["expected_native_base_codes_sha256"],ns)
  if role=="disp":
   check(role+" source-only not assumed 16-bit-native",r["png_bit_depth"]==16 and not n.get("mipmaps",false),{"direct_native_format":d.get("format"),"imported_native_format":n.get("format"),"original_source16_not_bound":true})
  results.append({"role":role,"source_file":p,"source_decoder_error":e,"direct":d,"native":n,"flags":f})
 var report={"scope":"Isolated native Godot actual direct and imported texture base bytes, role flags and mip policy; no GPU, material bound or gameplay. Height source-only 16bit PNG; do not infer native 16-bit from file.","engine":Engine.get_version_info(),"checks":checks,"failures":failures,"count":checks.size(),"pass_count":checks.size()-failures.size(),"roles":results}
 var file=FileAccess.open(args[0],FileAccess.WRITE);file.store_string(JSON.stringify(report,"  ")+"\n")
 quit(0 if failures.is_empty() else 3)
