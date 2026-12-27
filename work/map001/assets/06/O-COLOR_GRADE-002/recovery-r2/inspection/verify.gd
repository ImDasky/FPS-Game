extends SceneTree
var failed=[]
var count=0
func ck(b:bool,n:String):
	count+=1
	if not b:failed.append(n)
func stored(obj):
	var r={}
	for v in obj.get_property_list():
		var k=String(v.name)
		if int(v.usage)&PROPERTY_USAGE_STORAGE and v.type!=TYPE_NIL and k!="script" and not k.begins_with("resource_") and not k.begins_with("metadata/"):
			r[k]=obj.get(k)
	return r
func _initialize():call_deferred("check")
func check():
	var base=OS.get_environment("KH_PATH")
	var tex=load(base+"/LUT_URB_KestrelHouse_PlasterDusk_002.tres") as GradientTexture1D
	var helper=load("res://old/ApplySdrGradeToCopy.gd")
	var pilot=load("res://fixture/relay_slice.tscn").instantiate()
	root.add_child(pilot)
	await process_frame
	var worlds=pilot.find_children("*","WorldEnvironment",true,false)
	var cams=pilot.find_children("*","Camera3D",true,false)
	if tex==null or helper==null or worlds.size()!=1 or cams.size()!=1:
		push_error("Missing actual LUT/helper or unique receiver world/camera");quit(2);return
	var real=worlds[0].environment
	var before=stored(real);var cam=stored(cams[0]);var clone=helper.variant_of(real,tex)
	ck(tex.width==512 and tex.use_hdr and tex.gradient.colors.size()==129,"native 512 float texture; 129 original editable knots")
	var im=tex.get_image()
	ck(im.get_width()==512 and im.get_height()==1 and im.get_format()==Image.FORMAT_RGBAF,"actual native 8192-byte float strip")
	ck(im.get_pixel(0,0)==Color.BLACK and im.get_pixel(511,0)==Color.WHITE,"preserves black and white endpoints")
	var monotone=0;var protected_max=0.;var mid_error=0.;var peak=0.;var no_clip=true;var rows=[]
	var prev=im.get_pixel(0,0)
	for i in 512:
		var p=im.get_pixel(i,0);var t=i/511.
		rows.append([p.r,p.g,p.b]);peak=maxf(peak,p.r-p.b)
		for c in 3:
			if i and p[c]>prev[c]:monotone+=1
			if i>0 and i<511 and (p[c]>=1 or p[c]<=0):no_clip=false
			if t<.055 or t>.9:protected_max=maxf(protected_max,absf(p[c]-t))
		mid_error=maxf(mid_error,absf((p.r*.2126+p.g*.7152+p.b*.0722)-t));prev=p
	ck(monotone==1533 and no_clip,"all channel intervals strictly increasing; no interior clipping")
	ck(protected_max<.000004,"toe and neutral highlights unchanged")
	ck(mid_error<.0016,"on neutral axis, encoded Rec.709 weighted code-value drift bounded; not exposure")
	var m=im.get_pixel(255,0)
	ck(m.r>m.g and m.g>m.b and peak>.033 and peak<.037,"defined amber midtones; no broad wash")
	ck(real.tonemap_mode==Environment.TONE_MAPPER_FILMIC and is_equal_approx(real.tonemap_exposure,1.),"verified original pilot's filmic unity setup")
	ck(clone!=null and clone!=real and clone.adjustment_color_correction==tex and clone.adjustment_enabled,"receiver on duplicated Environment; actual LUT now bound")
	var untouched=0;var altered=[]
	for k in before:
		if not k.begins_with("adjustment_"):
			untouched+=1
			if clone.get(k)!=before[k]:altered.append(k)
	ck(altered.is_empty() and untouched>=85 and stored(real)==before,"non-grading receiver fields and all source fields preserved")
	ck(helper.variant_of(clone,tex)==null and helper.variant_of(null,tex)==null,"refuses silently replacing active grade or missing receiver")
	worlds[0].environment=clone
	ck(worlds[0].environment.adjustment_color_correction==tex and stored(cams[0])==cam,"camera untouched while grade is bound")
	worlds[0].environment=real
	ck(worlds[0].environment==real and stored(real)==before,"installed pilot restored")
	var where=OS.get_environment("KH_OUT")
	var f=FileAccess.open(where+"-lut.json",FileAccess.WRITE);f.store_string(JSON.stringify(rows)+"\n");f.close()
	var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(im.get_data())
	var result={"asset":"O-COLOR_GRADE-002 recovery R2","original_R1_restored":false,"checks":count,"failures":failed,"engine":Engine.get_version_info().string,"display":DisplayServer.get_name(),"strictly_increasing_RGB_intervals":monotone,"untouched_nonadjustment_fields":untouched,"max_neutral_axis_encoded_luma_delta":mid_error,"max_R_minus_B":peak,"protected_max_error":protected_max,"native_RGBAF_sha256":ctx.finish().hex_encode(),"scope":"resource data and real pilot's local binding only; not rendered game pixels or target GPU"}
	f=FileAccess.open(where+"-native.json",FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close()
	print(JSON.stringify(result))
	pilot.queue_free();quit(0 if failed.is_empty() else 2)
