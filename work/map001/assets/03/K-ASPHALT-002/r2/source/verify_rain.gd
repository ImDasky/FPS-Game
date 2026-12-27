extends SceneTree
const D="res://Map001/Materials/K-ASPHALT-002-R2/"
var er=[];var tests=0;var max_snap_microns=0.0
const NEAR_PITCH=2.5/1024.0
func chk(c,msg):
 tests+=1
 if not c:er.append(msg)
func dump(path,buf):
 var out=FileAccess.open(path,FileAccess.WRITE);out.store_buffer(buf);out.close()
func _initialize():call_deferred("go")
func go():
 var dry=load(D+"PF_URB_Serein_ExposedBedControl.tscn").instantiate();var wet=load(D+"PF_URB_Serein_RetainedRain.tscn").instantiate();root.add_child(dry);root.add_child(wet)
 var kmap={"WetNear":wet.get_node("Near"),"WetFar":wet.get_node("Far"),"ExposedBed":dry.get_node("Near")};var raw={};var meshstats={};var pixels={}
 DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://captures"))
 for k in kmap:
  var m=kmap[k] as MeshInstance3D;var mat=m.get_active_material(0) as ShaderMaterial;chk(mat!=null and mat.shader!=null,k+" native material");chk(mat.get_shader_parameter("horizontal_displaced_witness")==true,k+" physical basis");chk(is_equal_approx(mat.get_shader_parameter("after_rain"),0. if k=="ExposedBed" else 1.),k+" actual state")
  var uni={};for u in mat.shader.get_shader_uniform_list():uni[u.name]=true
  for u in ["captured_pigment","captured_dry_normal","captured_roughness","captured_occlusion","scanned_and_liquid_normal","rain_retention"]:
   chk(uni.has(u),k+" native shader parameter "+u);var tex=mat.get_shader_parameter(u) as Texture2D;chk(tex!=null and tex.get_width()==2048 and tex.get_height()==2048,k+" texture extent "+u)
   if not pixels.has(u):
    var im=tex.get_image();chk(im!=null and not im.is_empty(),"readable "+u);pixels[u]={"role":tex.resource_path,"mip_levels":im.get_mipmap_count(),"original_size":str(im.get_size()),"format":im.get_format()}
  chk(m.mesh.get_surface_count()==2,k+" visual faces and true cut return");var total=0;var pos_data={}
  for s in range(2):
   var ar=m.mesh.surface_get_arrays(s);var xyz=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var normal=ar[Mesh.ARRAY_NORMAL];var faces=ar[Mesh.ARRAY_INDEX];chk(xyz.size()==uv.size() and xyz.size()==normal.size() and faces.size()%3==0,k+" UV normals "+str(s))
   var stem="res://captures/"+k+"-"+str(s)+"-";dump(stem+"xyz.f32",xyz.to_byte_array());dump(stem+"uv.f32",uv.to_byte_array());dump(stem+"norm.f32",normal.to_byte_array());dump(stem+"tri.i32",faces.to_byte_array());total+=int(faces.size()/3)
   if s==0: 
    for v in xyz:
     var key=Vector2i(roundi(v.x/NEAR_PITCH),roundi(v.z/NEAR_PITCH));var err=maxf(absf(v.x-key.x*NEAR_PITCH),absf(v.z-key.y*NEAR_PITCH));max_snap_microns=maxf(max_snap_microns,err*1000000.);pos_data[key]=v.y
  raw[k]=pos_data;chk(total==(4044 if k=="WetFar" else 60546),k+" actual native triangle count "+str(total));meshstats[k]={"tris":total,"unique_top_xy":pos_data.size(),"mesh":m.mesh.resource_path}
 chk(wet.get_node("Near").visibility_range_end==wet.get_node("Far").visibility_range_begin and wet.get_node("Near").visibility_range_end>1., "range agreement")
 var flat=load(D+"MAT_URB_Serein_Rain.tres");chk(flat.get_shader_parameter("horizontal_displaced_witness")==false,"default flat tangent receiver");var ctl=load(D+"MAT_URB_Serein_NoRain.tres");chk(ctl.get_shader_parameter("after_rain")==0.,"off control")
 var fx=FileAccess.open("res://known-native-stations.tsv",FileAccess.READ);var checks=0;var maxw=0.;var maxd=0.;var wrong=0;var changes=0;var maxrise=0.;var minrise=0.
 while not fx.eof_reached():
  var l=fx.get_line().strip_edges();if l.is_empty():continue
  var zz=l.split("\t");var point=Vector2i(roundi(float(zz[0])/NEAR_PITCH),roundi(float(zz[1])/NEAR_PITCH))
  if not raw.WetNear.has(point) or not raw.ExposedBed.has(point):er.append("missing genuine native registration "+str(point));continue
  var wy=raw.WetNear[point];var dy=raw.ExposedBed[point];maxw=maxf(maxw,1000.*absf(wy-float(zz[2])));maxd=maxf(maxd,1000.*absf(dy-float(zz[3])));wrong+=int(1000*absf(wy+.001-float(zz[2]))>.5);checks+=1
 for key in raw.WetNear:
  var vv=1000*(raw.WetNear[key]-raw.ExposedBed[key]);maxrise=maxf(maxrise,vv);minrise=minf(minrise,vv);changes+=int(vv>.02)
 chk(max_snap_microns<.3 and checks==361 and wrong==checks and maxw<.002 and maxd<.002,"registered water and bed native heights");chk(raw.WetNear.size()==29929 and minrise>-.002 and changes>1500 and maxrise>1.1,"water above retained bed where equivalent native source says so")
 var idmap=load(D+"Serein_BasinID.png") as Texture2D;var ids=idmap.get_image();var pin=JSON.parse_string(FileAccess.get_file_as_string("res://hydrostatic-stages.json"));var mxy=Vector2i(int(pin.witness_origin_px[0]),int(pin.witness_origin_px[1]));var grouped={};var wors=0.;var rejected=0;var sampled=0;var no_water_below=0;var expected=0
 for station in pin.matched_groups:expected+=int(station.native_expected_sites)
 for key in raw.WetNear:
  var id=roundi(ids.get_pixelv(mxy+2*key).r*255)
  if id==0:continue
  var k=str(id);var stage=float(pin.stage_by_id[k]);var v=1000.*raw.WetNear[key];var base=1000.*raw.ExposedBed[key];var delta=absf(v-stage);wors=maxf(wors,delta);rejected+=int(absf(v+.5-stage)>.42);sampled+=1;no_water_below+=int(base<=v+.00021)
  if not grouped.has(k):grouped[k]={"count":0,"expected_world_y_mm":stage,"observed_min_mm":v,"observed_max_mm":v}
  var obj=grouped[k];obj.count+=1;obj.observed_min_mm=minf(obj.observed_min_mm,v);obj.observed_max_mm=maxf(obj.observed_max_mm,v);grouped[k]=obj
 chk(sampled==expected and sampled>1500 and sampled==rejected and sampled==no_water_below and wors<.00025,"true enclosed water level, negative +0.5mm grading and dry bed below")
 var occupied={"native_vertices_in_registered_fullres_groups":sampled,"authored_source_expected":expected,"groups":grouped,"max_native_error_to_one_world_head_mm":wors,"deliberate_wrong_0p5mm_level_rejected":rejected,"dry_substrate_below_surface":no_water_below}
 var res={"engine":Engine.get_version_info().string,"headless_native_data_only":true,"constant_gravitational_head_native":occupied,"checks":tests,"errors":er,"mesh":meshstats,"source_textures":pixels,"deduped_native_top_stations":raw.WetNear.size(),"registered_source_stations":checks,"max_native_xz_lattice_error_microns":max_snap_microns,"one_mm_wrong_water_rejected":wrong,"max_native_source_error_mm":[maxw,maxd],"stations_raised_gt_.02mm":changes,"native_water_rise_mm":[minrise,maxrise],"assets_integrated":0}
 var out=FileAccess.open("res://native-retained-rain.json",FileAccess.WRITE);out.store_string(JSON.stringify(res,"\t")+"\n");out.close();print("Native rain ",tests," failures ",er," sampled ",checks," raised ",changes," mm ",maxrise);quit(0 if er.is_empty() else 1)
