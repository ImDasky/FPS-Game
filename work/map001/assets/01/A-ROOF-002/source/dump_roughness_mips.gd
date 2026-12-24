extends SceneTree
func _initialize()->void:
 var mat:StandardMaterial3D=load('res://MAT_URB_Concrete_Cast_001.tres');var out:=OS.get_environment('ROOF_OUT')
 var r={}
 for role in ['albedo','roughness','normal','ao']:
  var tx:Texture2D=mat.get(role+'_texture');var im:Image=tx.get_image();var data:=im.get_data();r[role]={'width':im.get_width(),'height':im.get_height(),'mips':im.get_mipmap_count(),'decoded_bytes_inc_mips':data.size()}
  # Only the actual roughness pyramid is used for roof-specific sampling. This uncompressed scratch is NOT a new asset/deliverable.
  if role=='roughness':
   if !im.has_mipmaps():quit(5);return
   for k in im.get_mipmap_count()+1:
    var offset:=im.get_mipmap_offset(k);var width:=maxi(1,im.get_width()>>k);var size:=width*width
    var f=FileAccess.open(out+'/rough-'+str(k)+'.raw',FileAccess.WRITE);f.store_buffer(data.slice(offset,offset+size))
 var f=FileAccess.open(out+'/native-import-physical.json',FileAccess.WRITE);f.store_string(JSON.stringify(r,'  ')+'\n');print(JSON.stringify(r));quit(0)
