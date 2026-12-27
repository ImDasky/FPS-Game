extends SceneTree
func _initialize():run.call_deferred()
func run():
 var r={};var n="res://assets/map001/shared/materials/RowanParquet/";var raw:Array=["rectangular_parquet_diff_2k.jpg","rectangular_parquet_nor_gl_2k.png","rectangular_parquet_arm_2k.jpg"]
 for f in raw:
  var tex=load(n+f) as Texture2D;var img=tex.get_image();var source_format=img.get_format();if img.is_compressed():img.decompress()
  var base=img.get_region(Rect2i(0,0,img.get_width(),img.get_height()));base.clear_mipmaps();var data=base.get_data();assert(data.size()==2048*2048*3);var hc=HashingContext.new();hc.start(HashingContext.HASH_SHA256);hc.update(data)
  r[f]={"size":[img.get_width(),img.get_height()],"native_format":source_format,"base_decoded_format":base.get_format(),"decoded_base_bytes":data.size(),"decoded_base_SHA256":hc.finish().hex_encode(),"mips_below_level_zero":img.get_mipmap_count(),"has_mips":img.has_mipmaps()}
 var out=OS.get_environment("ROWAN_MIP");var ff=FileAccess.open(out,FileAccess.WRITE);ff.store_string(JSON.stringify(r,"  ")+"\n");ff.close();print("ROWAN actual mip chains: ",r.keys().map(func(k):return r[k].mips_below_level_zero));quit()
