extends SceneTree
const M="res://%%PREFIX%%/"
var errs:Array[String]=[]
var ctr:=0
func req(v:bool,s:String)->void:
 ctr+=1
 if not v:errs.append(s)
func savej(n:String,r)->void:
 var f:=FileAccess.open("user://"+n,FileAccess.WRITE);f.store_line(JSON.stringify(r));f.close()
func _init()->void:call_deferred("verify")
func key3(p:Vector3)->String:return "%d,%d,%d"%[roundi(p.x*1e8),roundi(p.y*1e8),roundi(p.z*1e8)]
func verify()->void:
 var scene:PackedScene=load(M+"PF_URB_FarrowCement_003_Witness.tscn");var owner:MeshInstance3D=scene.instantiate();root.add_child(owner)
 var phy:StandardMaterial3D=load(M+"MAT_URB_FarrowCement_003_Physical.tres");var far:StandardMaterial3D=load(M+"MAT_URB_FarrowCement_003_Flat.tres")
 req(owner.mesh!=null and owner.mesh.get_surface_count()==2,"physical cut/native witness")
 req(phy.albedo_texture==far.albedo_texture and phy.normal_texture!=far.normal_texture and phy.ao_texture==phy.roughness_texture,"shared base/masks and separate scale normals")
 req(phy.roughness_texture_channel==1 and phy.ao_texture_channel==0 and phy.metallic==0 and phy.ao_light_affect==0.,"strict native channel roles")
 var texs=[["pigment",phy.albedo_texture],["roughness",phy.roughness_texture],["close normal",phy.normal_texture],["distant normal",far.normal_texture],["physical form",load(M+"Farrow_MeshHeight.png")]]
 var fields:=[];var bytes:=0
 for pair in texs:
  var t:Texture2D=pair[1];var im:=t.get_image();var dim:int=256 if pair[0]=="physical form" else 1536
  req(im.get_width()==dim and im.get_height()==dim,pair[0]+" correct resolution");req(im.has_mipmaps()==(dim==1536),pair[0]+" mip flag")
  var cb:=im.get_data_size();bytes+=cb;im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8)
  var org:=Image.load_from_file(t.resource_path);org.convert(Image.FORMAT_RGBA8);req(org.get_data()==im.get_data(),pair[0]+" decoded exact bytes")
  fields.append({"name":pair[0],"sha":FileAccess.get_sha256(t.resource_path),"path":t.resource_path,"native_bytes":cb,"rgba_base_bytes":im.get_data_size()})
 var meshes:=[];var patterns=[]
 for mode in [0,1]:
  var mesh:ArrayMesh=owner.mesh if mode==0 else owner.make_patch(1);var native_data=[];var wrong:=0;var deg:=0;var inconsistent:=0;var directed:Dictionary={}
  req(mesh.surface_get_material(0)==(phy if mode==0 else far),"correct face material per tier")
  var mi:=99.;var mx:=-99.
  for si in range(2):
   var a:=mesh.surface_get_arrays(si)
   var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX]
   var tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var px:=[];var nn:=[];var uv:=[];var tri:=[]
   var labels=[]
   for j in p.size():
    labels.append(key3(p[j]));px.append([p[j].x,p[j].y,p[j].z]);nn.append([n[j].x,n[j].y,n[j].z]);uv.append([u[j].x,u[j].y])
    if absf(n[j].dot(Vector3(tang[j*4],tang[j*4+1],tang[j*4+2])))>.006:inconsistent+=1
    if si==0:mi=minf(mi,p[j].z);mx=maxf(mx,p[j].z)
   for j in range(0,ii.size(),3):
    var ia:=ii[j];var ib:=ii[j+1];var ic:=ii[j+2];var normal:Vector3=(p[ib]-p[ia]).cross(p[ic]-p[ia]);tri.append([ia,ib,ic])
    if normal.length()<1e-11:deg+=1
    elif normal.dot(n[ia]+n[ib]+n[ic])>=0:wrong+=1
    for pair in [[ia,ib],[ib,ic],[ic,ia]]:
     var ka:String=labels[pair[0]];var kb:String=labels[pair[1]]
     var key=ka+";"+kb if ka<kb else kb+";"+ka
     directed[key]=int(directed.get(key,0))+(1 if ka<kb else -1)
   native_data.append({"p":px,"n":nn,"uv":uv,"indices":tri})
  var unmatched:=0
  for v in directed.values():
   if int(v)!=0:unmatched+=1
  req(wrong==0,"winding matches supplied normals");req(deg==0,"no degenerate faces");req(unmatched==0,"all oriented closed edges exact");req(inconsistent==0,"native tangent orthogonal")
  req((mi<-.00004 and mx>.00008 and (mx-mi)>.00016) if mode==0 else (absf(mi)<1e-9 and absf(mx)<1e-9),"physical vs flat heights")
  var ff:="near.json" if mode==0 else "far.json";savej(ff,native_data)
  meshes.append({"mode":mode,"sha256":FileAccess.get_sha256("user://"+ff),"triangles":native_data[0].indices.size()+native_data[1].indices.size(),"front_tris":native_data[0].indices.size(),"front_vertices":native_data[0].p.size(),"front_min_m":mi,"front_max_m":mx,"deg":deg,"wrong":wrong,"noncancel_edges":unmatched,"bad_tangent":inconsistent})
 req(owner.make_patch(-1)==null,"invalid tier rejects")
 var d:={"id":"K-PLASTER-003","revision":"R4 alternate, verified less-repeated source region; same 11 original physical tool fields","engine":Engine.get_version_info().string,"actual_native_checks":ctr,"errors":errs,"pass":errs.is_empty(),"scope":"Detached real import and native mesh/raster readback; no Godot framebuffer, map, target GPU or performance claim.","fields":fields,"native_texture_bytes_including_mips":bytes,"meshes":meshes}
 savej("native.json",d);print(JSON.stringify(d));owner.free();quit(0 if errs.is_empty() else 2)
