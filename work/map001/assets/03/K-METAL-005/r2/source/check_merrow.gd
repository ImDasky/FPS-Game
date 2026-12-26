extends SceneTree
const P="res://work/map001/assets/03/K-METAL-005/r2/production/"
var checks={}
func need(k:String,b:bool):checks[k]=b
func jw(n:String,d):
 var f=FileAccess.open("user://"+n,FileAccess.WRITE);f.store_string(JSON.stringify(d,"",false,true)+"\n");f.close()
func _init():call_deferred("go")
func go():
 var scene:PackedScene=load(P+"PF_URB_MerrowIron_005.tscn");need("production scene loads",scene!=null)
 if scene==null:quit(8);return
 var inst=scene.instantiate();root.add_child(inst)
 var master=load(P+"MAT_URB_Merrow_SharedIron.tres") as ShaderMaterial;var face=inst.roles["AccessibleFace"];var back=inst.roles["ProtectedReturn"]
 need("native shader resource shared, no new graph per part",master.shader==face.shader and face.shader==back.shader)
 var specs:={};var native_textures=[];var maps={"Merrow_Skin_BaseColor.png":Vector2i(768,768),"Merrow_Skin_AO_Rough_Metal.png":Vector2i(1024,1024),"Merrow_Skin_NormalGL.png":Vector2i(2048,2048),"Merrow_Local_Crest_Shelter.png":Vector2i(768,512)}
 for k in maps:
  var t=load(P+k) as Texture2D
  if not t:need("loaded "+k,false);continue
  var im=t.get_image();var mips:int=im.get_mipmap_count();var bytes_with_mips=im.get_data_size();need("native size "+k,im.get_size()==maps[k]);need("true cold mip chain "+k,mips>=8)
  im.clear_mipmaps();
  if im.is_compressed():im.decompress()
  im.convert(Image.FORMAT_RGB8);var orig=Image.load_from_file(ProjectSettings.globalize_path(t.resource_path));orig.convert(Image.FORMAT_RGB8);need("native decoded equals original RGB "+k,im.get_data()==orig.get_data())
  native_textures.append({"name":k,"source_sha":FileAccess.get_sha256(t.resource_path),"width":im.get_width(),"height":im.get_height(),"bytes_with_mips":bytes_with_mips,"base_RGB_bytes":im.get_data_size(),"mips":mips})
 var uniform_names=[]
 for info in master.shader.get_shader_uniform_list():uniform_names.append(str(info.name))
 need("shader includes explicit edge restraint and registered channels",uniform_names.has("oxide_pigment") and uniform_names.has("ao_rough_metal") and uniform_names.has("molding_normal") and uniform_names.has("local_crest_mask") and uniform_names.has("use_local_crest"))
 for role in ["SharedIron","AccessibleFace","ProtectedReturn"]:
  var m:ShaderMaterial=master if role=="SharedIron" else inst.roles[role];var tex=[];var pnames=["oxide_pigment","ao_rough_metal","molding_normal"]
  for pname in pnames:
   var t=m.get_shader_parameter(pname) as Texture2D;need(role+" valid production handle "+pname,t!=null and t==master.get_shader_parameter(pname));tex.append(t.resource_path.get_file() if t else "")
  var a:bool=m.get_shader_parameter("use_local_crest");var cre=m.get_shader_parameter("local_crest_mask") as Texture2D
  need(role+" wear mask only on accessible original geometry",a==(role=="AccessibleFace") and (cre!=null)==a)
  var mul:Vector2=m.get_shader_parameter("tiles_per_uv");var F0:Vector3=m.get_shader_parameter("exposed_iron_linear")
  need(role+" hue and micrometric scale correct",mul.is_equal_approx(Vector2(1.203125,.828125) if a else Vector2.ONE) and F0.distance_to(Vector3(.51,.49,.46))<.00001)
  specs[role]={"tiles_per_uv":[mul.x,mul.y],"use_local_crest":a,"textures":tex,"local_crest":cre.resource_path.get_file() if cre else "","exposed_iron_linear":[F0.x,F0.y,F0.z],"exposure_gain":m.get_shader_parameter("exposure_gain")}
 var scales=[];var topologies=[]
 for key in ["near","far","filled_control"]:
  var file="SM_URB_MerrowCasting_"+key+".obj";var m=load(P+file) as ArrayMesh;need(key+" returns two original surfaces",m!=null and m.get_surface_count()==2)
  if not m:quit(9);return
  var faces=[];var tris=0;var flags={"degenerate":0,"uv_collapsed":0,"nonunit":0,"opposing_normal_count":0};var nms=[]
  for si in m.get_surface_count():
   var role=inst.identify(m,si);nms.append(role);var A=m.surface_get_arrays(si);var v:PackedVector3Array=A[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=A[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=A[Mesh.ARRAY_TEX_UV];var ids:PackedInt32Array=A[Mesh.ARRAY_INDEX];var pp=[];var nn=[];var uv=[];var ii=[]
   for x in v.size():
    pp.append([v[x].x,v[x].y,v[x].z]);nn.append([n[x].x,n[x].y,n[x].z]);uv.append([u[x].x,u[x].y])
    if not n[x].is_finite() or abs(n[x].length()-1.)>0.0005:flags.nonunit+=1
   for j in range(0,ids.size(),3):
    var a=ids[j];var b=ids[j+1];var c=ids[j+2];ii.append([a,b,c]);tris+=1;var norm=(v[c]-v[a]).cross(v[b]-v[a]);var area=abs((u[b]-u[a]).cross(u[c]-u[a]))
    if area<1e-12:flags.uv_collapsed+=1
    if norm.length()<2e-13:flags.degenerate+=1
    if norm.dot(n[a]+n[b]+n[c])<0:flags.opposing_normal_count+=1
   faces.append({"role":role,"p":pp,"n":nn,"uv":uv,"indices":ii})
  nms.sort();need(key+" correct roles",nms==["AccessibleFace","ProtectedReturn"]);need(key+" returned shading normals and UVs",flags.values().all(func(mv):return mv==0))
  if key!="filled_control":
   inst.detail=0 if key=="near" else 1;need(key+" scene actually switches",inst.mesh==m)
   for j in m.get_surface_count():need(key+" material bound "+str(j),inst.get_active_material(j)==inst.roles[inst.identify(m,j)])
  var bounds=m.get_aabb();need(key+" true scale",abs(bounds.size.x-.154)<.000005 and abs(bounds.size.y-.106)<.000005 and abs(bounds.position.z+.00405)<.000008 and bounds.size.z>.01000 and bounds.size.z<.0105)
  jw(key+".json",faces);topologies.append({"tier":key,"triangles":tris,"checks":flags,"bound":[[bounds.position.x,bounds.position.y,bounds.position.z],[bounds.size.x,bounds.size.y,bounds.size.z]],"actual_native_SHA":FileAccess.get_sha256("user://"+key+".json"),"source_obj_SHA":FileAccess.get_sha256(P+file)})
 need("no gameplay or collision changes",inst is MeshInstance3D and inst.get_child_count()==0)
 var passed=not false in checks.values();var report={"id":"K-METAL-005","pass":passed,"checks":checks,"version":Engine.get_version_info().string,"native_textures":native_textures,"meshes":topologies,"roles":specs,"shader_sha256":FileAccess.get_sha256(master.shader.resource_path),"scope":"Real fresh Godot import, shader resources/source handles and consumed scene arrays. No graphical native frame, target GPU budget, or integrated placement."};jw("native.json",report);print("ACTUAL ",passed," tests=",checks.size()," ",topologies);for k in checks:if not checks[k]:print("FAIL ",k)
 quit(0 if passed else 4)
