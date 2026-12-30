extends SceneTree
const A="res://work/map001/assets/03/"
const E="res://work/map001/production/validation/civic-original-harbor-heron-draft-1230/"
const P=A+"L-ORIGINAL_GRAFFITI-003/draft01/native/"
const S=A+"K-CONCRETE-007/r1/production/"
const PER=2.1023159
const C=Vector2(.64,.59033203125)
const SZ=Vector2(.4,.2)
var checks:Array=[]
var data:Array=[]
func gate(k:String,ok:bool,d:Variant=null):
	checks.append({"check":k,"pass":ok,"observed":d})
func _initialize():call_deferred("run")
func decode_svg(p:String)->Image:
	var im=Image.new();var err=im.load_svg_from_buffer(FileAccess.get_file_as_bytes(p),1.0)
	return im if err==OK else null
func rgb_data(im:Image,fmt:Image.Format)->PackedByteArray:
	var x=im.duplicate() as Image;x.clear_mipmaps();x.convert(fmt);return x.get_data()
func xz(v:Vector3)->Vector2:return Vector2(v.x,v.z)
func hit(tris:Array,p:Vector2)->Array:
	for arr in tris:
		var a=arr[0];var b=arr[1]-a;var c=arr[2]-a
		var den=b.cross(c)
		if absf(den)<1e-12:continue
		var d=p-a;var u=d.cross(c)/den;var v=b.cross(d)/den
		if u>=-.00001 and v>=-.00001 and u+v<=1.00001:return [true,arr[3]+u*(arr[4]-arr[3])+v*(arr[5]-arr[3])]
	return [false,0.0]
func run():
	var newart:Texture2D=load(P+"TEX_URB_HarborHeron_OriginalPaintedEmblem_003.svg")
	var direct=decode_svg(newart.resource_path)
	var actual=newart.get_image()
	var same=rgb_data(actual,Image.FORMAT_RGBA8)==rgb_data(direct,Image.FORMAT_RGBA8)
	gate("actual authored SVG native decoded RGBA8 exact with 9 lower mips",same and actual.get_size()==Vector2i(560,280) and actual.get_mipmap_count()==9,[same,str(actual.get_size()),actual.get_mipmap_count()])
	var a0=decode_svg(A+"L-ORIGINAL_GRAFFITI-001/draft01/native/TEX_URB_GrowHere_OriginalStencil_001.svg")
	var a1=decode_svg(A+"L-ORIGINAL_GRAFFITI-002/draft01/native/TEX_URB_RiverRemembers_OriginalMark_002.svg")
	var nonzero=0;var border=0;var colors={};var n0=0;var u0=0;var n1=0;var u1=0;var strong=0
	for y in range(280):
		for x in range(560):
			var v=actual.get_pixel(x,y)
			var nz=v.a>.001
			if nz:
				nonzero+=1
				if x==0 or x==559 or y==0 or y==279:border+=1
			if v.a>=.8:
				strong+=1
				var c=Color(v.r,v.g,v.b,1.0).to_html(false)
				colors[c]=colors.get(c,0)+1
			var p0=a0.get_pixel(x,y).a>.001;var p1=a1.get_pixel(x,y).a>.001
			if nz and p0:n0+=1
			if nz or p0:u0+=1
			if nz and p1:n1+=1
			if nz or p1:u1+=1
	var frac=float(nonzero)/(560.0*280.0)
	gate("actual vector-derived opaque motif occupancy and transparent outside border",frac>=.07 and frac<=.5 and border==0,[nonzero,frac,border])
	var main_colors=[]
	for c in colors:
		if colors[c]>=150:main_colors.append([c,colors[c]])
	gate("actual independent authored paint at least three substantial RGB code colors",main_colors.size()>=3,main_colors)
	var io0=float(n0)/float(u0);var io1=float(n1)/float(u1)
	gate("actual prior original same-size vector source alpha overlaps distinct <.55",io0<.55 and io1<.55,[io0,io1])
	var cfg=ConfigFile.new();cfg.load(newart.resource_path+".import")
	gate("actual authored original SVG explicit lossless mips alpha border no modification",cfg.get_value("params","compress/mode")==0 and cfg.get_value("params","compress/normal_map")==2 and cfg.get_value("params","mipmaps/generate")==true and cfg.get_value("params","process/fix_alpha_border")==false and cfg.get_value("params","detect_3d/compress_to")==0)
	var f=load(P+"PF_URB_HarborHeronPaintedEmblem_DraftFixture.tscn").instantiate()
	var old=load(S+"PF_Tavernell_PhysicalSurfacePeriod.tscn").instantiate()
	var m=load(P+"MAT_URB_HarborHeronPaintedEmblem_003.tres")
	root.add_child(f);root.add_child(old)
	var bound=f.get_node("OriginalReceiver")
	gate("actual native material and source receiver 8 mesh nodes, stock root pose retained",bound.get_child_count()==8 and old.get_child_count()==8 and bound.transform==old.transform and m is ShaderMaterial)
	gate("actual new original vector material center and measured source metric extent",m.get_shader_parameter("overlay_art")==newart and m.get_shader_parameter("center_uv")==C and m.get_shader_parameter("extent_m")==SZ and m.get_shader_parameter("receiver_period_m").distance_to(Vector2(PER,PER))<.000001)
	var q0=C*PER
	for x in old.get_children():
		var y=bound.get_node(NodePath(String(x.name)))
		gate(String(y.name)+" exact original actual native mesh pose/LOD and source materials",y.mesh==x.mesh and y.transform==x.transform and y.visibility_range_begin==x.visibility_range_begin and y.visibility_range_end==x.visibility_range_end and y.material_override==m and m.get_shader_parameter("base_color")==x.material_override.albedo_texture and m.get_shader_parameter("base_normal")==x.material_override.normal_texture and m.get_shader_parameter("base_orm")==x.material_override.roughness_texture)
		if String(y.name) in ["Tile11Near","Tile11Far"]:
			var tris:Array=[];var count=0;var err=0.0;var mesh=y.mesh
			for i in range(mesh.get_surface_count()):
				var arr=mesh.surface_get_arrays(i);var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
				for j in range(v.size()):
					count+=1;err=maxf(err,xz(v[j]).distance_to(uv[j]*PER))
				for j in range(0,ix.size(),3):
					var a=v[ix[j]];var b=v[ix[j+1]];var c=v[ix[j+2]]
					if minf(a.x,minf(b.x,c.x))>q0.x+SZ.x*.5 or maxf(a.x,maxf(b.x,c.x))<q0.x-SZ.x*.5 or minf(a.z,minf(b.z,c.z))>q0.y+SZ.y*.5 or maxf(a.z,maxf(b.z,c.z))<q0.y-SZ.y*.5:continue
					tris.append([xz(a),xz(b),xz(c),a.y,b.y,c.y])
			gate(String(y.name)+" actual native meter UV correspondence all vertices within .2mm",err<=.0002,[count,err])
			var hits=0;var miny=1e5;var maxy=-1e5
			for yi in range(9):
				for xi in range(13):
					var pt=q0+(Vector2((xi+.5)/13.,(yi+.5)/9.)-Vector2(.5,.5))*SZ
					var res=hit(tris,pt)
					if res[0]:hits+=1;miny=minf(miny,res[1]);maxy=maxf(maxy,res[1])
			gate(String(y.name)+" actual original physical receiver covers full 117 sample artwork extent",hits==117,[hits,miny,maxy,tris.size()])
			data.append({"lod":y.name,"actual_native_uv_count":count,"max_metric_uv_error":err,"actual_physical_footprint_hits":hits,"relief_range_m":[miny,maxy]})
	for role in ["base_color","base_normal","base_orm"]:
		var t:Texture2D=m.get_shader_parameter(role)
		var native=t.get_image();var direct0=Image.load_from_file(t.resource_path)
		gate(role+" actual original native source texture RGB8 byte exact and actual mips",rgb_data(native,Image.FORMAT_RGB8)==rgb_data(direct0,Image.FORMAT_RGB8) and native.has_mipmaps(),[str(native.get_size()),native.get_mipmap_count()])
	gate("actual detached receiver introduces no new collision",f.find_children("*","CollisionObject3D",true,false).is_empty())
	old.free();f.free()
	var passed=0
	for c in checks:
		if c.pass:passed+=1
		else:print("FAIL ",c)
	var out=FileAccess.open(E+"actual-native-original-harbor-heron-emblem.json",FileAccess.WRITE)
	out.store_string(JSON.stringify({"scope":"Actual native authored SVG direct raster codes and actual stock physical source native mesh/UV/material bindings. No image preview or GPU/visual approval.","engine":Engine.get_version_info(),"passed":passed,"total":checks.size(),"checks":checks,"actual_motif":{"nonzero_alpha":nonzero,"fraction":frac,"major_colors":main_colors,"old_growhere_IoU":io0,"old_river_IoU":io1},"actual_physical_footprint":data},"  "))
	print("ACTUAL NATIVE HARBOR HERON ",passed,"/",checks.size())
	quit(0 if passed==checks.size()else 1)
