extends SceneTree
const P="res://work/map001/assets/03/L-RUST_STAIN-002/draft01/native/"
const T="res://work/map001/assets/03/K-CONCRETE-007/r1/production/"
const E="res://work/map001/production/validation/ochre-contact-patina-draft-1230/"
var checks=[]
var metrics=[]
func _initialize():call_deferred("run")
func gate(k:String,ok:bool,d:Variant=null):checks.append({"check":k,"pass":ok,"observed":d})
func digest(b:PackedByteArray)->String:
	var h=HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(b)
	return h.finish().hex_encode()
func mip(im:Image,l:int)->Image:
	var d=im.get_data();var off=im.get_mipmap_offset(l)
	var en=d.size() if l==im.get_mipmap_count() else im.get_mipmap_offset(l+1)
	return Image.create_from_data(maxi(1,im.get_width()>>l),maxi(1,im.get_height()>>l),false,im.get_format(),d.slice(off,en))
func run():
	var exp=JSON.parse_string(FileAccess.get_file_as_string(E+"actual-ochre-contact-source.json"))
	for role in ["LinearRatioMask","RoughnessDelta"]:
		var uri=P+"TEX_OchreContactPatina_"+role+".png"
		var tex=load(uri) as Texture2D
		var im=tex.get_image().duplicate() as Image
		var direct=Image.load_from_file(uri)
		direct.convert(im.get_format())
		var base=mip(im,0)
		var source_hash=String(exp["exact_data_rgba_sha256" if role=="LinearRatioMask" else "exact_rough_l8_sha256"])
		var code=base.duplicate() as Image
		code.convert(Image.FORMAT_RGBA8 if role=="LinearRatioMask" else Image.FORMAT_L8)
		gate(role+" actual native base exact source decoded codes and original SHA",base.get_data()==direct.get_data() and digest(code.get_data())==source_hash and base.get_size()==Vector2i(194,144),[str(base.get_size()),digest(code.get_data()),source_hash])
		var cfg=ConfigFile.new();cfg.load(uri+".import")
		gate(role+" actual native full mip chain with explicit data/normal lossless policy",im.get_mipmap_count()==7 and cfg.get_value("params","compress/normal_map")== 2 and cfg.get_value("params","compress/mode")==0 and cfg.get_value("params","mipmaps/generate")==true and cfg.get_value("params","process/fix_alpha_border")==false,[im.get_mipmap_count(),cfg.get_value("params","compress/normal_map")])
		direct.generate_mipmaps(false)
		for l in range(8):
			var actual=mip(im,l);var reference=mip(direct,l)
			gate(role+" actual mip "+str(l)+" exact independently generated direct source mip",actual.get_data()==reference.get_data(),[digest(actual.get_data()),digest(reference.get_data())])
		if role=="LinearRatioMask":
			var cnt=0;var border=0;var neutral=0
			for j in range(144):
				for i in range(194):
					var q=base.get_pixel(i,j)
					if q.a>0:cnt+=1
					if (j==0 or j==143 or i==0 or i==193) and q.a!=0:border+=1
					if q.a==0 and (roundi(q.r*255)!=255 or roundi(q.g*255)!=255 or roundi(q.b*255)!=255):neutral+=1
			gate("actual native data localized active support and exact neutral alpha0, no visible receiver code change outside",cnt==int(exp.mask_active_pixels) and border==0 and neutral==0,[cnt,border,neutral])
	var original=load(T+"PF_Tavernell_PhysicalSurfacePeriod.tscn").instantiate()
	var fixture=load(P+"PF_OchreContactPatina_TavernellReceiver.tscn").instantiate()
	gate("actual native source vertical fixture exact root and 8 sections",original.transform==fixture.transform and original.get_child_count()==8 and fixture.get_child_count()==8)
	var m=load(P+"MAT_OchreContactPatina_Tavernell.tres") as ShaderMaterial
	gate("actual native receiver material bound data and roughness resources",m.get_shader_parameter("patina_ratio_mask")==load(P+"TEX_OchreContactPatina_LinearRatioMask.png") and m.get_shader_parameter("patina_rough_delta")==load(P+"TEX_OchreContactPatina_RoughnessDelta.png") and m.get_shader_parameter("stamp_extent_m")==Vector2(0.033154296875,0.024609375) and is_equal_approx(float(m.get_shader_parameter("transfer_strength")),0.8))
	var uniforms=[]
	for u in m.shader.get_shader_uniform_list():uniforms.append(String(u.name))
	gate("actual native shader parameter contract",uniforms.has("stamp_center_uv") and uniforms.has("receiver_period_m") and uniforms.has("patina_ratio_mask") and uniforms.has("patina_rough_delta") and uniforms.has("transfer_strength"),uniforms)
	for n in original.get_children():
		var dst=fixture.get_node(NodePath(str(n.name)))
		var old=n.material_override
		gate(str(n.name)+" actual exact native mesh reference transform and LOD preserved",dst.mesh==n.mesh and dst.transform==n.transform and dst.visibility_range_begin==n.visibility_range_begin and dst.visibility_range_end==n.visibility_range_end)
		if str(n.name) not in ["Tile00Near","Tile00Far"]:
			gate(str(n.name)+" untouched original material",dst.material_override==old);continue
		gate(str(n.name)+" exact original native stock PBR alias plus only new local stamp",dst.material_override==m and m.get_shader_parameter("base_color")==old.albedo_texture and m.get_shader_parameter("base_normal")==old.normal_texture and m.get_shader_parameter("base_orm")==old.roughness_texture and m.get_shader_parameter("base_orm")==old.ao_texture)
		var arrays=n.mesh.surface_get_arrays(0)
		var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
		var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		var period=m.get_shader_parameter("receiver_period_m")
		var extent=m.get_shader_parameter("stamp_extent_m")
		var center=m.get_shader_parameter("stamp_center_uv")
		var lo=center-extent/(2.0*period);var hi=center+extent/(2.0*period)
		var tris=[]
		var metric_error=0.0
		for i in range(v.size()):
			metric_error=maxf(metric_error,(Vector2(v[i].x,v[i].z)-uv[i]*period).length())
		for i in range(0,ix.size(),3):
			var u=uv[ix[i]];var w=uv[ix[i+1]];var z=uv[ix[i+2]]
			var mn=u.min(w).min(z);var mx=u.max(w).max(z)
			if mn.x>hi.x or mn.y>hi.y or mx.x<lo.x or mx.y<lo.y:continue
			tris.append([u,w,z,v[ix[i]],v[ix[i+1]],v[ix[i+2]]])
		var sample_hits=0
		var min_h=INF;var max_h=-INF
		var source_metric_err=0.0
		for yy in range(9):
			for xx in range(9):
				var q=lo+(hi-lo)*Vector2((xx+0.5)/9.0,(yy+0.5)/9.0)
				for tri in tris:
					var a:Vector2=tri[0];var b:Vector2=tri[1]-a;var c:Vector2=tri[2]-a;var d=q-a
					var den=b.cross(c)
					if abs(den)<1e-12:continue
					var t=d.cross(c)/den;var u=b.cross(d)/den
					if t< -1e-5 or u< -1e-5 or t+u>1.00001:continue
					var pp=tri[3]*(1.0-t-u)+tri[4]*t+tri[5]*u
					min_h=minf(min_h,pp.y);max_h=maxf(max_h,pp.y)
					source_metric_err=maxf(source_metric_err,Vector2(pp.x,pp.z).distance_to(q*period))
					sample_hits+=1;break
		gate(str(n.name)+" actual native triangles cover all 81 local metric stamp probes, original physical geometry unchanged",sample_hits==81 and source_metric_err<.00008 and metric_error<.00008,[sample_hits,v.size(),ix.size()/3,metric_error,source_metric_err,tris.size(),min_h,max_h])
		metrics.append({"node":str(n.name),"vertices":v.size(),"triangles":ix.size()/3,"actual_samples_hit":sample_hits,"max_uv_metric_error_m":metric_error,"actual_sample_error_m":source_metric_err,"source_local_relief_range_m":[min_h,max_h]})
	for role in ["CastPanelAlbedo.jpg","ResidualNormalGL.png","ORM.png"]:
		var uri=T+"TEX_Tavernell_"+role
		var im=(load(uri) as Texture2D).get_image().duplicate() as Image
		var direct=Image.load_from_file(uri)
		direct.convert(im.get_format())
		gate(role+" original actual stock native mip0 unchanged exact",mip(im,0).get_data()==direct.get_data(),[str(im.get_size()),im.get_mipmap_count(),digest(mip(im,0).get_data())])
	original.free();fixture.free()
	var passed=0
	for c in checks:
		if c.pass:passed+=1
		else:print("FAIL ",c)
	var out=FileAccess.open(E+"actual-native-ochre-contact.json",FileAccess.WRITE)
	out.store_string(JSON.stringify({"scope":"Actual headless native data import/mips, shader resource binding, original 8 section physical receiver and local metric triangle sample coverage. No visual/GPU/actual chemical or contact installation claim.","engine":Engine.get_version_info(),"passed":passed,"total":checks.size(),"checks":checks,"actual_native_metrics":metrics},"  "))
	print("ACTUAL NATIVE OCHRE CONTACT ",passed,"/",checks.size())
	quit(0 if passed==checks.size()else 1)
