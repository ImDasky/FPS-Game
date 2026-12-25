extends SceneTree
var count=0
var bad=[]
func ck(v:bool, label:String):
 count+=1
 if not v:bad.append(label)
func _initialize():call_deferred("inspect")
func front_hit(mi:MeshInstance3D, at:Vector2):
 var result=null
 for surface in mi.mesh.get_surface_count():
  var a=mi.mesh.surface_get_arrays(surface);var verts=a[Mesh.ARRAY_VERTEX];var tex=a[Mesh.ARRAY_TEX_UV];var ind=a[Mesh.ARRAY_INDEX]
  if ind==null or ind.is_empty():
   ind=range(verts.size())
  for i in range(0,ind.size(),3):
   var va=mi.global_transform*verts[ind[i]];var vb=mi.global_transform*verts[ind[i+1]];var vc=mi.global_transform*verts[ind[i+2]]
   var A=Vector2(va.x,va.y);var E=Vector2(vb.x,vb.y)-A;var F=Vector2(vc.x,vc.y)-A;var v=at-A;var det=E.cross(F)
   if abs(det)<1.e-10:continue
   var u=v.cross(F)/det;var w=E.cross(v)/det
   if min(u,w)<-.00001 or u+w>1.00001:continue
   var z=va.z+(vb.z-va.z)*u+(vc.z-va.z)*w
   if result!=null and z<=result[0]:continue
   var uv=Vector2.ZERO
   if tex!=null and not tex.is_empty():uv=tex[ind[i]]*(1.-u-w)+tex[ind[i+1]]*u+tex[ind[i+2]]*w
   result=[z,uv,mi.name]; 
 return result
func background_hit(plate:Node3D,p:Vector2):
 var nearest=null
 for mi in plate.get_children():
  var h=front_hit(mi,p)
  if h!=null and (nearest==null or h[0]>nearest[0]): nearest=h
 return nearest
func inspect():
 var pre=OS.get_environment("ETCH_ROOT")
 if pre=="":pre="res://"
 else:pre=pre.trim_suffix("/")+"/"
 var src=load(pre+"material/MAT_URB_EtchedIvoryInfill_003.tres") as ShaderMaterial
 if src==null:quit(1);return
 var shader=src.shader;var names=[]
 for p in shader.get_shader_uniform_list():names.append(p.name)
 for nm in ["relief_chart","chart_size_m","diffusion_radius_m","max_mip","infill_gain","porcelain","frost_body","ivory"]:ck(nm in names,"parsed shader uniform "+nm)
 ck(not ("opaque_scene" in names),"built-in screen buffer supplied by renderer, not an editable ShaderMaterial sampler")
 ck(shader.code.contains("hint_screen_texture, repeat_disable, filter_linear_mipmap;") and shader.code.contains("textureLod(opaque_scene, SCREEN_UV, filter_lod)"),"bounds-checked mip opaque screen sample, no artificial view offset")
 ck(shader.code.contains("vec3 transmitted_light = transmitted_view * property.b * EXPOSURE;") and shader.code.contains("EMISSION = transmitted_light + self_light;") and shader.code.contains("ivory.rgb * property.r * infill_gain"),"independent local-light and filtered-background branches; text, not native pixels")
 ck(shader.code.contains("dFdx(surface_m)") and shader.code.contains("dFdy(surface_m)") and shader.code.contains("ALPHA = 1.0;") and not shader.code.contains("TIME"),"footprint-aware, composed once, no animation")
 var preset=src.get_shader_parameter("infill_gain");var sz=src.get_shader_parameter("chart_size_m")
 ck(is_equal_approx(preset,.27) and is_equal_approx(src.get_shader_parameter("max_mip"),3.6) and sz.is_equal_approx(Vector2(.256,.128)) and is_equal_approx(src.get_shader_parameter("diffusion_radius_m"),.0028),"actual intended optical parameters")
 var tx=src.get_shader_parameter("relief_chart") as Texture2D;var img=tx.get_image();var raw=Image.new()
 ck(tx.resource_path==pre+"material/TX_URB_Etched_IvoryInfill_Mask.png","actual original imported texture at relative package path")
 ck(raw.load_png_from_buffer(FileAccess.get_file_as_bytes(tx.resource_path))==OK,"original PNG native decoder")
 if img.is_compressed():img.decompress()
 var mips=img.get_mipmap_count();var widest=img.get_width();var highest=img.get_height();var tail_offset=img.get_mipmap_offset(mips);var md=img.get_data();var smallest=[md[tail_offset],md[tail_offset+1],md[tail_offset+2]]
 ck(widest==512 and highest==256 and mips==9,"native full chain to 1x1")
 img.clear_mipmaps();img.convert(Image.FORMAT_RGB8);raw.convert(Image.FORMAT_RGB8);var bytes=img.get_data()
 ck(bytes.size()==393216 and bytes==raw.get_data(),"all 393216 native original packed RGB8 base bytes unchanged")
 var surround=0;var clear_pixels=0;var dense=0;var sums=[0,0,0]
 for i in range(0,bytes.size(),3):
  var v=Vector3(bytes[i],bytes[i+1],bytes[i+2]);sums[0]+=bytes[i];sums[1]+=bytes[i+1];sums[2]+=bytes[i+2]
  if v==Vector3.ZERO:surround+=1
  if v.x==0. and v.z>0.:clear_pixels+=1
  if v.y>128.:dense+=1
 var mean=Vector3(sums[0],sums[1],sums[2])/float(widest*highest)
 ck(surround==9156 and clear_pixels==54304 and dense==53589,"real nonemitting closed surround, separate clear region, derived frosted count")
 ck((mean-Vector3(smallest[0],smallest[1],smallest[2])).length()<4.8,"smallest imported mip approximates full original RGB mean")
 var stage=load(pre+"inspection/inspection.tscn").instantiate();root.add_child(stage)
 var panel=stage.get_node("PhysicalInfill") as MeshInstance3D;var a=panel.mesh.surface_get_arrays(0)
 ck(panel.mesh.get_aabb().size.is_equal_approx(Vector3(.256,.128,.006)) and a[Mesh.ARRAY_INDEX].size()==1344,"actual finite-thickness 256x128x6mm 448-triangle inspection witness")
 ck(panel.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and stage.find_children("*","CollisionShape3D",true,false).is_empty(),"local visual inspection only, no fake panel occlusion of opaque donor / no collision")
 ck(panel.material_override!=src and panel.material_override.shader==src.shader and panel.material_override.get_shader_parameter("relief_chart")==tx,"inspection owns private clone; same native shader and actual original indices")
 stage.show_gain(0.);ck(panel.material_override.get_shader_parameter("infill_gain")==0 and is_equal_approx(src.get_shader_parameter("infill_gain"),.27),"off does not mutate library")
 stage.show_gain(2.2);ck(is_equal_approx(panel.material_override.get_shader_parameter("infill_gain"),2.2) and is_equal_approx(src.get_shader_parameter("infill_gain"),.27),"overbright negative control isolated from source")
 stage.show_gain(preset);stage.show_alternate(true);ck(not stage.get_node("BackingA").visible and stage.get_node("BackingB").visible and panel.visible,"actual second backing independent of preset")
 stage.show_alternate(false);ck(stage.get_node("BackingA").visible and not stage.get_node("BackingB").visible and is_equal_approx(panel.material_override.get_shader_parameter("infill_gain"),.27),"default real background restored, source unchanged")
 for L in ["A","B"]:
  var grp=stage.get_node("Backing"+L);var plate=grp.get_node("OpaqueBoard");var fold=grp.get_node("Fold00");var fs=fold.mesh.surface_get_arrays(0)
  ck(grp.get_child_count()==(14 if L=="A" else 10) and fs[Mesh.ARRAY_INDEX].size()==168,"real count and 56-triangle closed folded witness per backing "+L)
  ck(plate.material_override is StandardMaterial3D and fold.material_override is StandardMaterial3D and plate.material_override.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and fold.material_override.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"opaque donors: no unsupported transparent stacking claim "+L)
 var points=[[2,130],[11,130],[256,55],[256,182],[256,190],[128,146],[420,172],[255,110]]
 var rows=[]
 for px in points:
  var uv=(Vector2(px[0],px[1])+Vector2(.5,.5))/Vector2(512,256);var p=Vector2((uv.x-.5)*.256,(.5-uv.y)*.128)
  var h=front_hit(panel,p);ck(h!=null,"real native XY receiver hit for "+str(px))
  if h==null:continue
  var actual:Vector2=h[1];var ix=clampi(floori(actual.x*512),0,511);var iy=clampi(floori(actual.y*256),0,255);var n=(iy*512+ix)*3
  ck(abs(h[0])<.000003 and actual.distance_to(uv)<.0001,"native 3D front face actual UV correspondence "+str(px))
  rows.append({"xy_m":[p.x,p.y],"actual_uv":[actual.x,actual.y],"rgb8":[bytes[n],bytes[n+1],bytes[n+2]]})
 if rows.size()==8:
  ck(rows[0].rgb8==[0,0,0] and rows[1].rgb8==[0,0,209] and rows[2].rgb8==[0,26,200],"actual grounded blocked ceramic vs polished margin vs clear slightly frosted aperture")
  ck(rows[3].rgb8[0]>210 and rows[3].rgb8[1]>210 and rows[3].rgb8[2]<150 and rows[7].rgb8[0]>0 and rows[7].rgb8[0]<90,"native front samples define physically localised clear-to-etched transition")
 # Real independent opaque-background placement test. Three elevations and 59 Xs; classify nearest visible surface, not colors in a mock image.
 var flip_count=0;var hitsA={};var hitsB={};var folded_height=[INF,-INF];var missing=0
 for yy in [-.042,-.0007,.039]:
  for it in 59:
   var p=Vector2(-.112+float(it)*.0038,yy)
   var HA=background_hit(stage.get_node("BackingA"),p);var HB=background_hit(stage.get_node("BackingB"),p)
   if HA==null or HB==null:missing+=1;continue
   var af=String(HA[2]).begins_with("Fold");var bf=String(HB[2]).begins_with("Fold");if af!=bf:flip_count+=1
   for h in [HA,HB]:
    if String(h[2]).begins_with("Fold"):folded_height=[min(folded_height[0],h[0]),max(folded_height[1],h[0])]
   hitsA[str(HA[2])]=hitsA.get(str(HA[2]),0)+1;hitsB[str(HB[2])]=hitsB.get(str(HB[2]),0)+1
 ck(missing==0 and flip_count>65 and hitsA.size()>7 and hitsB.size()>6,"actual new 177 native background rays; alternate opaque objects genuinely occupy different stations")
 ck(folded_height[0]>-.034 and folded_height[1]<-.014 and is_equal_approx(stage.get_node("BackingA/OpaqueBoard").position.z,-.052),"actual opaque depth separation and panel in front")
 var result={"asset":"O-EMISSIVE_PRESET-003","checks":count,"failed":bad,"result":"PASS_NATIVE_MATERIAL_AND_GEOMETRY" if bad.is_empty() else "FAIL","native_engine":Engine.get_version_info().string,"source_png_base_bytes":bytes.size(),"mipmap_levels_below_base":mips,"last_mip_rgb8":smallest,"mean_rgb8":[mean.x,mean.y,mean.z],"full_zero_surround_texels":surround,"nonzero_transmission_zero_emission_texels":clear_pixels,"high_frost_texels":dense,"actual_front_points":rows,"actual_alternate_occluder_changed":flip_count,"grounded_background_rays":177-missing,"nearest_actual_backing_part_A":hitsA,"nearest_actual_backing_part_B":hitsB,"actual_fold_hit_z_band_m":folded_height,"native_shader_uniforms":names,"actual_optical_output_not_evaluated_in_dummy_driver":true}
 var f=FileAccess.open(OS.get_environment("ETCH_EVIDENCE"),FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close()
 print("ETCH_NATIVE ",result.result," checks=",count," issues=",bad);stage.free();quit(0 if bad.is_empty() else 1)
