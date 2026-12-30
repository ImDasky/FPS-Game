extends SceneTree
const A="res://work/map001/assets/03/"
const E="res://work/map001/production/validation/greystone-localized-dry-grime-draft-1230/"
func _initialize():call_deferred("run")
func run():
	var checks=[]
	for lod in ["Near","Far"]:
		var mesh=load(A+"K-CONCRETE-004/r1/production/SM_Greystone_Aggregate_0_0_"+lod+".obj") as Mesh
		var n=0;var err=0.0
		for s in range(mesh.get_surface_count()):
			var a=mesh.surface_get_arrays(s)
			var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
			for i in range(v.size()):
				err=maxf(err,Vector2(v[i].x*.5,v[i].z*.5).distance_to(uv[i]));n+=1
		checks.append({"check":lod+" native actual global meter source UV xz/2","pass":n>0 and err<=0.0001,"vertices":n,"max_coord_error":err})
	var im:Image=load(A+"L-DIRT_STAIN-002/draft01/native/TEX_URB_RegisteredNeutralDryDepositData_002.png").get_image()
	var all=im.get_data();var summaries=[]
	for l in range(im.get_mipmap_count()+1):
		var off=im.get_mipmap_offset(l)
		var en=all.size() if l==im.get_mipmap_count() else im.get_mipmap_offset(l+1)
		var w=maxi(im.get_width()>>l,1);var h=maxi(im.get_height()>>l,1)
		var v=Image.create_from_data(w,h,false,im.get_format(),all.slice(off,en))
		var nf=0;var rerr=0;var gerr=0;var bmax=0
		for y in range(h):
			for x in range(w):
				var c=v.get_pixel(x,y)
				bmax=maxi(bmax,roundi(c.b*255))
				if roundi(c.a*255)==0:
					nf+=1;rerr=maxi(rerr,absi(255-roundi(c.r*255)));gerr=maxi(gerr,absi(128-roundi(c.g*255)))
		summaries.append({"level":l,"size":[w,h],"alpha_zero_count":nf,"alpha_zero_transmittance_code_error_max":rerr,"alpha_zero_roughness_code_error_max":gerr,"reserved_B_max":bmax})
	var ok=true
	for sc in summaries:ok=ok and sc["reserved_B_max"]==0 and sc["alpha_zero_transmittance_code_error_max"]<=1 and sc["alpha_zero_roughness_code_error_max"]<=1
	checks.append({"check":"actual data mip chain alpha-zero premult neutral within one code; B reserved exactly all levels","pass":ok,"levels":summaries})
	var passed=0
	for c in checks:
		if c.pass:passed+=1
		else:print("FAIL ",c)
	var f=FileAccess.open(E+"actual-native-source-uv-and-data-mips.json",FileAccess.WRITE)
	f.store_string(JSON.stringify({"scope":"Actual native metric source UV mapping and actual lower data-mip code audit; no visible render.","passed":passed,"total":checks.size(),"checks":checks},"  "))
	print("NATIVE UV DATA MIPS ",passed,"/",checks.size())
	quit(0 if passed==checks.size() else 1)
