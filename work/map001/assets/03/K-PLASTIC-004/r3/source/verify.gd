extends SceneTree
const P="res://%%MOUNT%%/"
var errs:Array[String]=[]
var checks:int=0
func ck(v:bool,s:String)->void:
	checks+=1
	if not v:errs.append(s)
func savej(n:String,r)->void:
	var f:=FileAccess.open("user://"+n,FileAccess.WRITE);f.store_line(JSON.stringify(r));f.close()
func _init()->void:call_deferred("run")
func dump(key:String,mesh:Mesh)->Dictionary:
	var s=[];var tris:=0;var bad:=0;var reversed:=0;var nt:=0
	for j in mesh.get_surface_count():
		var a=mesh.surface_get_arrays(j);var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var faces:PackedInt32Array=a[Mesh.ARRAY_INDEX];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
		var q=[];var nn=[];var tt=[];var idx=[];var tg=[]
		for i in p.size():
			q.append([p[i].x,p[i].y,p[i].z]);nn.append([n[i].x,n[i].y,n[i].z]);tt.append([u[i].x,u[i].y]);tg.append([tan[i*4],tan[i*4+1],tan[i*4+2],tan[i*4+3]])
			if absf(n[i].dot(Vector3(tan[i*4],tan[i*4+1],tan[i*4+2])))>.018:nt+=1
		for k in range(0,faces.size(),3):
			var ia:=faces[k];var ib:=faces[k+1];var ic:=faces[k+2];var cr:Vector3=(p[ib]-p[ia]).cross(p[ic]-p[ia])
			if cr.length()<1.e-13:bad+=1
			elif cr.dot(n[ia]+n[ib]+n[ic])>=0:reversed+=1
			idx.append([ia,ib,ic])
		tris+=idx.size();var mat:Material=mesh.surface_get_material(j);s.append({"p":q,"n":nn,"uv":tt,"tangents":tg,"indices":idx,"actual_bound_material":mat.resource_name if mat else ""})
	var bb:=mesh.get_aabb();var nd=key+"-native.json";savej(nd,s)
	ck(bad==0 and reversed==0,key+" valid outward normals and non-degenerate");ck(nt==0,key+" orthogonal tangents")
	return {"name":key,"sha":FileAccess.get_sha256("user://"+nd),"surfaces":s.size(),"triangles":tris,"degenerate":bad,"winding_violations":reversed,"tangent_violations":nt,"bounds":[[bb.position.x,bb.position.y,bb.position.z],[bb.end.x,bb.end.y,bb.end.z]]}
func clean_metric_primitive(original:Mesh,mat:Material,factor:Vector2)->ArrayMesh:
	var a=original.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var cleaned:=PackedInt32Array()
	for i in uv.size():uv[i]*=factor
	for i in range(0,ids.size(),3):
		var ia:=ids[i];var ib:=ids[i+1];var ic:=ids[i+2]
		if (v[ib]-v[ia]).cross(v[ic]-v[ia]).length()>1.0e-13:cleaned.append_array(PackedInt32Array([ia,ib,ic]))
	a[Mesh.ARRAY_TEX_UV]=uv;a[Mesh.ARRAY_INDEX]=cleaned
	var nm:=ArrayMesh.new();nm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a);nm.surface_set_material(0,mat);return nm
func run()->void:
	var runner=load(P+"RibbedInsert.gd");var packed:PackedScene=load(P+"PF_URB_RibbedGraphite_004_Witness.tscn");var ob:MeshInstance3D=packed.instantiate();root.add_child(ob)
	ck(ob.mesh!=null and ob.mesh.get_surface_count()==2,"genuine receiver loaded")
	var nom:StandardMaterial3D=load(P+"MAT_URB_RibbedGraphite_004_Physical.tres");var distal:StandardMaterial3D=load(P+"MAT_URB_RibbedGraphite_004_Far.tres");ck(ob.get_active_material(0)==nom and nom.albedo_texture==distal.albedo_texture and nom.roughness_texture==distal.roughness_texture,"shared native resources");ck(nom.normal_texture!=distal.normal_texture and is_equal_approx(nom.normal_scale,.4) and is_equal_approx(distal.normal_scale,1.),"near skin vs far full-profile slopes")
	ck(nom.metallic==0. and nom.roughness_texture_channel==1 and nom.ao_texture_channel==0 and nom.ao_light_affect==0.,"strict dielectric AO roughness roles")
	var all:=[["BaseColor",nom.albedo_texture],["Surface",nom.roughness_texture],["NormalGL_Micro",nom.normal_texture],["NormalGL_Far",distal.normal_texture]];var fields:=[];var total:=0
	for w in all:
		var tx:Texture2D=w[1];var im:Image=tx.get_image();var nB:=im.get_data_size();total+=nB;var mips:=im.get_mipmap_count();var dim:=im.get_size()
		ck(dim==(Vector2i(288,192) if w[0]=="BaseColor" else Vector2i(1152,192) if w[0]=="Surface" else Vector2i(1152,96)),"dimensions "+str(w[0]));ck(mips==(8 if w[0]=="BaseColor" else 10),"mip count "+str(w[0]))
		if im.is_compressed():im.decompress()
		im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);var src:=Image.load_from_file(tx.resource_path);src.convert(Image.FORMAT_RGBA8);ck(im.get_data()==src.get_data(),"all native bytes equal "+str(w[0]))
		fields.append({"role":w[0],"path":tx.resource_path,"sha":FileAccess.get_sha256(tx.resource_path),"base_rgba_bytes":im.get_data_size(),"mips":mips,"decoded_bytes_with_mips":nB})
	var actors:=[]
	actors.append(dump("near",ob.mesh));var far:Mesh=runner.make_insert(12,.144,true);ck(far.surface_get_material(0)==distal,"far native one face full normal"); actors.append(dump("far",far))
	var s:SphereMesh=SphereMesh.new();s.radius=.025;s.height=.05;s.radial_segments=64;s.rings=32;s.material=distal;actors.append(dump("sphere",clean_metric_primitive(s,distal,Vector2(.025*TAU/.072,.025*PI/.048))))
	var plane:PlaneMesh=PlaneMesh.new();plane.size=Vector2(.144,.096);plane.material=distal;actors.append(dump("flat",clean_metric_primitive(plane,distal,Vector2(2.,2.))))
	ck(runner.make_insert(0,.2)==null and runner.make_insert(1,NAN)==null,"invalid extent null");ck(ob.mesh.get_aabb().size.y>.00299 and ob.mesh.get_aabb().size.y<.00307,"2.1mm body + .935mm physical profile");var flat_points:PackedVector3Array=far.surface_get_arrays(0)[Mesh.ARRAY_VERTEX];var any_rise:=false
	for pt in flat_points:
		if absf(pt.y)>1.0e-8:any_rise=true
	ck(not any_rise,"far top vertices genuinely flat, not an inflated epsilon AABB test")
	ob.free();var r={"id":"K-PLASTIC-004","engine":Engine.get_version_info().string,"checked":checks,"errors":errs,"pass":errs.is_empty(),"scope":"Actual native Godot CPU resource import/get-active-material, raw meshes/pixels only, GPU/target performance not claimed.","fields":fields,"total_native_image_payload_bytes_with_mips":total,"native":actors};savej("native.json",r);print(JSON.stringify(r));quit(0 if errs.is_empty() else 2)
