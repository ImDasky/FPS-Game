extends SceneTree
const A="res://work/map001/assets/03/"
const P=A+"L-DIRT_STAIN-002/draft01/native/"
const S=A+"K-CONCRETE-004/r1/production/"
const E="res://work/map001/production/validation/greystone-localized-dry-grime-draft-1230/"
const CENTER=Vector2(.54,.56)
const EXTENT=Vector2(.1765625,.1898046875)
var checks:Array=[]
var data:Array=[]
func gate(k:String,ok:bool,d:Variant=null):
	checks.append({"check":k,"pass":ok,"observed":d})
func _initialize():call_deferred("run")
func decode(im:Image,fmt:Image.Format)->PackedByteArray:
	var x=im.duplicate() as Image
	x.clear_mipmaps();x.convert(fmt)
	return x.get_data()
func xz(v:Vector3)->Vector2:return Vector2(v.x,v.z)
func ray_height(tris:Array,p:Vector2)->Array:
	for arr in tris:
		var a=arr[0];var b=arr[1]-a;var c=arr[2]-a
		var den=b.cross(c)
		if absf(den)<1e-13:continue
		var d=p-a;var u=d.cross(c)/den;var v=b.cross(d)/den
		if u>=-.00001 and v>=-.00001 and u+v<=1.00001:return [true,arr[3]+u*(arr[4]-arr[3])+v*(arr[5]-arr[3])]
	return [false,0.0]
func run():
	var old=load(S+"PF_Greystone_PhysicalSurface2m.tscn").instantiate()
	var f=load(P+"PF_URB_GreystoneRegisteredDryDeposit_002.tscn").instantiate()
	var m=load(P+"MAT_URB_GreystoneRegisteredDryDeposit_002.tres")
	root.add_child(old);root.add_child(f)
	gate("actual physical Greystone exact fixture 8 source mesh nodes and new material",old.get_child_count()==8 and f.get_child_count()==8 and m is ShaderMaterial)
	gate("actual local metric center and source crop extent",m.get_shader_parameter("center_local_m")==CENTER and m.get_shader_parameter("extent_m")==EXTENT and is_equal_approx(m.get_shader_parameter("stamp_strength"),1.0))
	for source in old.get_children():
		var n=f.get_node(NodePath(String(source.name)))
		gate(String(n.name)+" original exact native mesh local transform and LOD",n.mesh==source.mesh and n.transform==source.transform and n.visibility_range_begin==source.visibility_range_begin and n.visibility_range_end==source.visibility_range_end)
		if String(n.name) in ["Tile00Near","Tile00Far"]:
			var stock=source.material_override
			gate(String(n.name)+" original receiver source material exact three texture role references",n.material_override==m and m.get_shader_parameter("base_color")==stock.albedo_texture and m.get_shader_parameter("base_normal")==stock.normal_texture and m.get_shader_parameter("base_orm")==stock.roughness_texture and m.get_shader_parameter("base_orm")==stock.ao_texture)
			var tris:Array=[];var total_tris=0
			for i in range(n.mesh.get_surface_count()):
				var a=n.mesh.surface_get_arrays(i)
				var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
				var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
				total_tris+=ix.size()/3
				for j in range(0,ix.size(),3):
					var va=v[ix[j]];var vb=v[ix[j+1]];var vc=v[ix[j+2]]
					if minf(va.x,minf(vb.x,vc.x))>CENTER.x+EXTENT.x*.5 or maxf(va.x,maxf(vb.x,vc.x))<CENTER.x-EXTENT.x*.5 or minf(va.z,minf(vb.z,vc.z))>CENTER.y+EXTENT.y*.5 or maxf(va.z,maxf(vb.z,vc.z))<CENTER.y-EXTENT.y*.5:continue
					tris.append([xz(va),xz(vb),xz(vc),va.y,vb.y,vc.y])
			var hits=0;var points:Array=[];var ymin=1e5;var ymax=-1e5
			for y in range(13):
				for x in range(11):
					var q=Vector2((x+.5)/11.0,(y+.5)/13.0)
					var p=CENTER+(q-Vector2(.5,.5))*EXTENT
					var r=ray_height(tris,p)
					if r[0]:
						hits+=1;ymin=minf(ymin,r[1]);ymax=maxf(ymax,r[1]);points.append(Vector3(p.x,r[1],p.y))
			gate(String(n.name)+" actual native physical mesh continuous over original source footprint grid",hits==143,[hits,tris.size(),ymin,ymax])
			for t in [Transform3D.IDENTITY,Transform3D(Basis.IDENTITY,Vector3(8,0,-3)),Transform3D(Basis(Vector3.UP,PI/2),Vector3(-4,2,7))]:
				f.transform=t
				var err=0.0
				for x in points:err=maxf(err,n.to_local(n.to_global(x)).distance_to(x))
				gate(String(n.name)+" actual rigid placement mesh-local footprint stable within 10um",err<=.00001,err)
			f.transform=Transform3D.IDENTITY
			data.append({"lod":n.name,"triangles":total_tris,"physical_sample_hits":hits,"native_local_height_range_m":[ymin,ymax]})
		else:
			gate(String(n.name)+" source material untouched",n.material_override==source.material_override)
	var mask:Texture2D=m.get_shader_parameter("soil_data")
	var im:Image=mask.get_image().duplicate() as Image
	var src=Image.load_from_file(mask.resource_path)
	var exact=decode(im,Image.FORMAT_RGBA8)==decode(src,Image.FORMAT_RGBA8)
	gate("actual source-derived RGBA data exact native mip0 and seven lower mips",exact and im.get_size()==Vector2i(160,172) and im.get_mipmap_count()==7,[exact,str(im.get_size()),im.get_mipmap_count()])
	var olda=Image.load_from_file(A+"K-CERAMIC_TILE-002/r12/production/TEX_Bramridge_ActualScan_OpticalStainRepairCrop_RGBA.png")
	var alpha_equal=0;var nz=0;var core=0;var inactive_exact=0;var border=0
	for y in range(172):
		for x in range(160):
			var c=im.get_pixel(x,y);var alpha=roundi(c.a*255)
			if alpha==roundi(olda.get_pixel(x,y).a*255):alpha_equal+=1
			if alpha>0:nz+=1
			else:
				if roundi(c.r*255)==255 and roundi(c.g*255)==128 and roundi(c.b*255)==0:inactive_exact+=1
			if alpha>=220:core+=1
			if (x==0 or x==159 or y==0 or y==171) and alpha!=0:border+=1
	gate("actual native exact original photo-derived spatial alpha and zero border",alpha_equal==27520 and nz==14247 and core==4626 and border==0,[alpha_equal,nz,core,border])
	gate("actual native invariant inactive data zero-opacity samples neutral",inactive_exact==27520-nz,inactive_exact)
	var cfg=ConfigFile.new();cfg.load(mask.resource_path+".import")
	gate("actual data import lossless, non-normal role, mipmaps, no forced alpha bleed",cfg.get_value("params","compress/mode")==0 and cfg.get_value("params","compress/normal_map")==2 and cfg.get_value("params","mipmaps/generate")==true and cfg.get_value("params","process/fix_alpha_border")==false and cfg.get_value("params","detect_3d/compress_to")==0)
	for role in ["base_color","base_normal","base_orm"]:
		var t:Texture2D=m.get_shader_parameter(role)
		var native:Image=t.get_image()
		var direct=Image.load_from_file(t.resource_path)
		gate(role+" actual original imported source code exact, stock mip chain present",decode(native,Image.FORMAT_RGB8)==decode(direct,Image.FORMAT_RGB8) and native.has_mipmaps(),[str(native.get_size()),native.get_mipmap_count()])
	gate("native detached physical source fixture adds no collider",f.find_children("*","CollisionObject3D",true,false).is_empty())
	old.free();f.free()
	var passed=0
	for c in checks:
		if c.pass:passed+=1
		else:print("FAIL ",c)
	var out=FileAccess.open(E+"actual-native-greystone-dry-deposit.json",FileAccess.WRITE)
	out.store_string(JSON.stringify({"scope":"Actual native source geometry and data texture readback; local physical fit and rigid transform arithmetic; no actual GPU rendering or visual approval.","engine":Engine.get_version_info(),"passed":passed,"total":checks.size(),"checks":checks,"actual_receivers":data},"  "))
	print("ACTUAL NATIVE GREYSTONE DRY DEPOSIT ",passed,"/",checks.size())
	quit(0 if passed==checks.size()else 1)
