extends SceneTree
func _initialize()->void:
 var dir="res://Map001/Shared/K-FABRIC-001/textures/"
 var p=[]
 var failed=0
 for tag in ["BaseColor","Roughness","NormalGL","AO"]:
  var path=dir+"TEX_URB_RoughLinen_001_"+tag+".png"
  var src=Image.new()
  var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(path))
  var tex=load(path)
  var native=tex.get_image()
  var level=src.get_width()*src.get_height()*3
  var mip_count=native.get_mipmap_count()
  src.convert(Image.FORMAT_RGB8)
  native.convert(Image.FORMAT_RGB8)
  var a=src.get_data()
  var b=native.get_data().slice(0,level)
  var match=e==OK and src.get_width()==2048 and src.get_height()==2052 and mip_count==11 and a==b and a.size()==level
  if not match:failed+=1
  p.append({"role":tag,"width":native.get_width(),"height":native.get_height(),"mip_count":mip_count,"source_level_zero_rgb_bytes":a.size(),"actual_native_level_zero_rgb_bytes":b.size(),"actual_level_zero_exact":a==b,"pass":match})
 var rec={"engine":Engine.get_version_info().string,"scope":"Actual native lossless original texture role binding after relative relocation; base RGB bytes and all mip count only. No GPU or visual parity claim.","checks_total":4,"checks_failed":failed,"roles":p}
 var f=FileAccess.open("res://linen-role-policy-receipt.json",FileAccess.WRITE);f.store_string(JSON.stringify(rec,"  "));f.close()
 print(JSON.stringify(rec))
 quit(0 if failed==0 else 1)
