extends SceneTree
var checks=0
var failed=[]
func ck(t:bool,s:String):
 checks+=1
 if not t:failed.append(s)
func _initialize():call_deferred("run")
func runtime_tex(width_:int,start:Color,finish:Color)->GradientTexture1D:
 var g=Gradient.new();g.colors=PackedColorArray([start,finish]);g.offsets=PackedFloat32Array([0.,1.])
 var tex=GradientTexture1D.new();tex.width=width_;tex.use_hdr=true;tex.gradient=g
 return tex
func run():
 var dir=OS.get_environment("GRADE_DIR")
 var path=dir+"/LUT_URB_NeutralCourtyard_SDR_001.tres"
 var tex=load(path) as GradientTexture1D;var helper=load(dir+"/ApplySdrGradeToCopy.gd") as Script
 if tex==null or helper==null:push_error("Actual detached native LUT or helper missing");quit(2);return
 await process_frame
 ck(tex.width==512 and tex.use_hdr and tex.gradient.offsets.size()==65 and tex.gradient.colors.size()==65,"actual native authored 65-stop/512 texel fine precision config")
 ck(tex.gradient.interpolation_mode==Gradient.GRADIENT_INTERPOLATE_LINEAR and tex.gradient.interpolation_color_space==Gradient.GRADIENT_COLOR_SPACE_SRGB,"native sRGB code-domain—not linear-light—gradient interp")
 var im:Image=tex.get_image()
 if im==null or im.is_empty():push_error("Native gradient image not available on this host");quit(3);return
 ck(im.get_width()==512 and im.get_height()==1 and im.get_format()==Image.FORMAT_RGBAF and im.get_data().size()==8192,"actual native generated texture image RGBAF / 8192 bytes")
 var mono=true;var no_clip=true;var rgba=[];var minstep=1.;var maxstep=0.;var max_tint=0.;var exact_max_error=0.;var last=Color(0,0,0)
 for x in range(512):
  var pix=im.get_pixel(x,0);var sample=tex.gradient.sample(float(x)/511.)
  rgba.append([pix.r,pix.g,pix.b])
  for c in 3:
   exact_max_error=maxf(exact_max_error,abs(pix[c]-sample[c]))
   if x>0:
    var delta=pix[c]-last[c];minstep=minf(minstep,delta);maxstep=maxf(maxstep,delta);if delta<=0:mono=false
   if x>0 and x<511 and (pix[c]<=0. or pix[c]>=1.):no_clip=false
  if pix.a!=1.:no_clip=false
  max_tint=maxf(max_tint,maxf(pix.r,maxf(pix.g,pix.b))-minf(pix.r,minf(pix.g,pix.b)));last=pix
 ck(mono and minstep>.001 and maxstep<.0037 and no_clip,"all 1533 native channel intervals strictly increasing, no interior plateau/clipping or alpha leaks")
 ck(im.get_pixel(0,0)==Color.BLACK and im.get_pixel(511,0)==Color.WHITE,"exact endpoints remain black and white")
 ck(exact_max_error<.000003,"native generated image agrees with engine's original gradient sample at every texel")
 ck(max_tint>.003 and max_tint<.006,"small bounded native near-neutral chroma separation")
 var dark=im.get_pixel(36,0);var middle=im.get_pixel(255,0);var upper=im.get_pixel(405,0);var bright=im.get_pixel(470,0)
 ck(dark.b>dark.r and dark.r>36./511. and bright.r<470./511.,"real shadow lift and upper shoulder compression, not global brightness")
 ck(upper.r>upper.b and upper.r<405./511. and maxf(abs(middle.g-.5),abs(middle.b-.5))<.002,"warm upper-mid with shoulder compression, middle-neutral pivot")
 var inverted=runtime_tex(512,Color.WHITE,Color.BLACK)
 var tinted=runtime_tex(512,Color(0,0,.12),Color(1,.8,1))
 var neutral=runtime_tex(512,Color.BLACK,Color.WHITE);await process_frame
 ck(inverted.get_image().get_pixel(400,0).r<inverted.get_image().get_pixel(100,0).r and mono,"deliberate native reverse control fails monotonic criterion")
 ck(tinted.get_image().get_pixel(450,0).b-tinted.get_image().get_pixel(450,0).g>.15 and max_tint<.006,"deliberate bad cast fails tolerance")
 ck(abs(neutral.get_image().get_pixel(36,0).r-36./511.)<.00001 and dark.r-neutral.get_image().get_pixel(36,0).r>.005,"identity control does not create candidate shadow lift")
 var base=Environment.new();base.background_mode=Environment.BG_COLOR;base.background_color=Color(.11,.104,.092);base.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;base.ambient_light_color=Color(.54,.59,.63);base.ambient_light_energy=1.12;base.tonemap_mode=Environment.TONE_MAPPER_FILMIC;base.tonemap_exposure=1.08;base.fog_enabled=true;base.fog_density=.008
 base.adjustment_enabled=false;base.adjustment_brightness=1.64;base.adjustment_contrast=.70;base.adjustment_saturation=.21;base.adjustment_color_correction=tinted
 var world=WorldEnvironment.new();world.environment=base;root.add_child(world)
 var stored={};for prop in base.get_property_list():
  if (int(prop.usage)&PROPERTY_USAGE_STORAGE)!=0 and not String(prop.name).begins_with("resource_") and prop.name!="script" and prop.type!=TYPE_NIL:stored[String(prop.name)]=base.get(prop.name)
 var candidate=helper.call("variant_of",base,tex) as Environment
 ck(candidate!=null and candidate!=base and candidate.adjustment_color_correction==tex and candidate.adjustment_enabled,"detached clone binds exact native LUT and enables it")
 ck(candidate.adjustment_brightness==1 and candidate.adjustment_contrast==1 and candidate.adjustment_saturation==1,"does not accidentally activate dormant BCS state")
 var other=0;var modified=[];var original_changed=[]
 for k in stored.keys():
  if stored[k]!=base.get(k):original_changed.append(k)
  if not k.begins_with("adjustment_"):
   other+=1;if candidate.get(k)!=stored[k]:modified.append(k)
 ck(other>=85 and modified.is_empty() and original_changed.is_empty(),"all other saved Environment properties and original resource untouched")
 ck(world.environment==base and base.adjustment_color_correction==tinted and not base.adjustment_enabled,"installed world still original; dormant LUT stays in original")
 var live=base.duplicate() as Environment;live.adjustment_enabled=true;live.adjustment_color_correction=null
 var on=helper.call("variant_of",live,tex) as Environment
 ck(on!=null and on.adjustment_brightness==live.adjustment_brightness and on.adjustment_contrast==live.adjustment_contrast and on.adjustment_saturation==live.adjustment_saturation,"live BCS untouched")
 live.adjustment_color_correction=tinted
 ck(helper.call("variant_of",live,tex)==null,"won't destroy an existing active grade without opt-in")
 var replace=helper.call("variant_of",live,tex,true) as Environment
 ck(replace!=null and replace!=live and replace.adjustment_color_correction==tex and live.adjustment_color_correction==tinted,"explicit replacement returns separate variant; original preserved")
 var narrow=runtime_tex(8,Color.BLACK,Color.WHITE);var empty=GradientTexture1D.new();empty.gradient=null
 ck(helper.call("variant_of",base,narrow)==null and helper.call("variant_of",base,empty)==null,"narrow and empty controls rejected")
 ck(helper.call("variant_of",null,tex)==null and helper.call("variant_of",base,null)==null,"null inputs rejected")
 world.environment=candidate;var native_bound=world.environment.adjustment_color_correction==tex;world.environment=base
 ck(native_bound and world.environment==base and world.environment.tonemap_mode==Environment.TONE_MAPPER_FILMIC and world.environment.tonemap_exposure==base.tonemap_exposure,"test-only local binding/restoration; original filmic and exposure preserved")
 var p=OS.get_environment("GRADE_EVIDENCE");var lut=FileAccess.open(p+"-lut.json",FileAccess.WRITE);lut.store_string(JSON.stringify({"scope":"Actual Godot GradientTexture1D::get_image source data on Dummy, not a graphical framebuffer","texels_rgb":rgba})+"\n");lut.close()
 var digest=HashingContext.new();digest.start(HashingContext.HASH_SHA256);digest.update(im.get_data());var sha=digest.finish().hex_encode()
 var report={"asset":"O-COLOR_GRADE-001","result":"NATIVE_LUT_AND_COPY_PASS" if failed.is_empty() else "FAILED","checks":checks,"failed":failed,"godot":Engine.get_version_info().string,"display_driver":DisplayServer.get_name(),"grading_domain":"display-referred independent encoded SDR channel after scene tonemapping and sRGB encoding under GL Compatibility; no exposure or tonemapper edit","native_format":im.get_format(),"native_source_image_SHA256":sha,"rgba_float_image_bytes":im.get_data().size(),"monotone_channels":3,"samples_per_channel":512,"min_channel_step":minstep,"max_channel_step":maxstep,"max_neutral_spread":max_tint,"max_authored_sample_error":exact_max_error,"preserved_stored_nonadjustment_properties":other,"modified_nonadjustment":modified,"changed_on_original":original_changed,"no_target_game_or_GPU_pixel_evidence":true}
 var f=FileAccess.open(p+".json",FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close();print("GRADE_AUDIT ",JSON.stringify(report));world.queue_free();quit(0 if failed.is_empty() else 1)
