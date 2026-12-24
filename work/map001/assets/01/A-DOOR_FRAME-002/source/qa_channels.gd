extends SceneTree
const FRAME=preload("res://assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn")
func _initialize()->void:call_deferred("run")
func run()->void:
 var i:Node=FRAME.instantiate();root.add_child(i);var mat:StandardMaterial3D=i.get_node('Near/Frame').material_override;var res:Dictionary={};var fails:=PackedStringArray();var a=[]
 for role in ['base','rough','normal']:
  var tex:Texture2D=mat.albedo_texture if role=='base' else (mat.roughness_texture if role=='rough' else mat.normal_texture);var im=tex.get_image();var fmt=im.get_format();var compressed=im.is_compressed();if compressed:im.decompress()
  var samples=PackedFloat32Array()
  for y in range(0,im.get_height(),2):
   for x in range(0,im.get_width(),2):
    var c:Color=im.get_pixel(x,y)
    if role=='normal':
     var xy:=Vector2(c.r*2-1,c.g*2-1);samples.append(rad_to_deg(atan(mat.normal_scale*xy.length()/sqrt(maxf(.001,1-xy.length_squared())))))
    else:samples.append(c.r)
  samples.sort();var mips=im.get_mipmap_count();var n=samples.size()
  res[role]={'name':tex.resource_path,'format_enum':int(fmt),'initially_compressed':compressed,'bytes_at_import':tex.get_image().get_data_size(),'size':[im.get_width(),im.get_height()],'mip_levels_excluding_base':mips,'p1':samples[int(.01*n)],'p50':samples[int(.5*n)],'p95':samples[int(.95*n)],'p99':samples[int(.99*n)]}
  if im.get_width()!=512 or im.get_height()!=512 or mips!=9:fails.append(role+' expected full 512 down to 1 mip chain')
 if res.rough.p1<.40 or res.rough.p99>.49:fails.append('roughness data unfaithful')
 if res.normal.p95<.28 or res.normal.p95>1.5:fails.append('encoded conditioned low-angle powder relief unfaithful')
 if res.base.p50<.28 or res.base.p50>.34:fails.append('pigmented frame base inconsistent')
 res['status']='PASS' if fails.is_empty() else 'FAIL';res['failures']=Array(fails);res['analysis']='Sampled 65536 texels/channel from actual imported Godot image, headless CPU readback. No GPU/timing or screen-space alias measurements.';res['native_scale']=mat.normal_scale
 var f:=FileAccess.open(OS.get_environment('FRAME_OUT')+'/native-material.json',FileAccess.WRITE);f.store_string(JSON.stringify(res,'  ')+'\n');print(JSON.stringify(res));i.free();quit(0 if fails.is_empty() else 5)
