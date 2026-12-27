extends SceneTree
const A="res://Map001/Props/C-BED_MATTRESS-001/"
const ROLES=["wood","felt","ticking","welt","linen","blanket"]
var checks:Array[String]=[]
var fail:Array[String]=[]
func ok(v:bool,s:String):
 checks.append(s)
 if not v:fail.append(s)
func ray(d:PhysicsDirectSpaceState3D,a:Vector3,b:Vector3)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(a,b,1);q.hit_back_faces=true;return d.intersect_ray(q)
func _initialize():call_deferred("start")
func start():
 var p=load(A+"PF_MereResidentialSingle.tscn") as PackedScene;if not p:quit(5);return
 var bed=p.instantiate();get_root().add_child(bed)
 for i in range(4):await physics_frame
 ok(bed.get_meta("asset_id")=="C-BED_MATTRESS-001","real native residential furnishing ID")
 var actual={};var mat=null
 for tier in ["Near","Far"]:
  var total=0;var roles={}
  for role in ROLES:
   var ob=bed.get_node(tier+"_"+role) as MeshInstance3D;var m=ob.mesh as ArrayMesh
   ok(m!=null and m.resource_path==A+"meshes/SM_Mere_"+role+"_"+tier+".obj" and m.get_surface_count()==1,"native actual role "+tier+"/"+role)
   var aa=m.surface_get_arrays(0);var rows:PackedVector3Array=aa[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=aa[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=aa[Mesh.ARRAY_TEX_UV]
   var has_bad=false
   for v in ns:
    if not v.is_finite() or v.length_squared()<.97 or v.length_squared()>1.03:has_bad=true;break
   ok(rows.size()>20 and ns.size()==rows.size() and uv.size()==rows.size() and not has_bad,"finite imported unit normals and UVs "+tier+"/"+role)
   var tri=m.get_faces().size()/3;roles[role]=tri;total+=tri
   if tier=="Near":
    var other=bed.get_node("Far_"+role) as MeshInstance3D
    ok(other.material_override==ob.material_override and ob.visibility_range_end==other.visibility_range_begin and other.visibility_range_end==40.,"matched LOD and material "+role)
    if role=="wood":
     var wood=ob.material_override as ShaderMaterial
     ok(wood!=null and wood.resource_path=="res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres","genuine existing CC0 Wood092 finish resource")
     for prop in ["face_color","face_rough","face_normal","end_color"]:
      var im=wood.get_shader_parameter(prop) as Texture2D;ok(im!=null and im.get_width()>255,"existing shared wood actual dependency "+prop)
    else:
     mat=ob.material_override as ShaderMaterial
     ok(mat!=null and mat.shader.resource_path==A+"MAT_MereWoven.gdshader","genuine original four-role woven shader "+role)
     ok(int(mat.get_shader_parameter("role_row"))=={"ticking":0,"welt":1,"linen":2,"blanket":3,"felt":1}[role],"correct independent woven family "+role)
  ok(total==(41604 if tier=="Near" else 13204),"verified full imported triangle count "+tier);actual[tier]={"triangles":total,"surface_roles":roles}
 var textures={}
 for k in ["pigment","arh","relief"]:
  var tex=mat.get_shader_parameter(k) as Texture2D;var im=tex.get_image();var source=Image.new();source.load_png_from_buffer(FileAccess.get_file_as_bytes(tex.resource_path));var mip=im.get_mipmap_count();var level=im.duplicate();if level.is_compressed():level.decompress()
  level.clear_mipmaps();level.convert(source.get_format());textures[k]={"size":str(tex.get_size()),"mip_count":mip,"level_zero_identical":source.get_data()==level.get_data()}
  ok(tex.get_width()==768 and tex.get_height()==3072 and mip>=8 and textures[k].level_zero_identical,"four actual local textile patches plus native mips "+k)
 actual["original_textiles"]=textures
 var d=bed.get_world_3d().direct_space_state
 var feet=[]
 for x in [-.472,.472]:
  for z in [-.97,.97]:
   var hit=ray(d,Vector3(x,-.1,z),Vector3(x,.08,z));ok(not hit.is_empty() and absf(hit.position.y)<.0004,"actual grade sole collider "+str(x)+"/"+str(z));feet.append(hit.get('position',Vector3.UP).y)
 actual["sole_physics_y_m"]=feet
 var bedtop=ray(d,Vector3(0,.83,-.1),Vector3(0,.2,-.1));ok(not bedtop.is_empty() and absf(bedtop.position.y-.45)<.0008,"rounded mattress support interpolates original working surface")
 ok(ray(d,Vector3(-.67,.115,0),Vector3(.67,.115,0)).is_empty(),"clear view under middle of real frame")
 ok(not ray(d,Vector3(-.67,.235,0),Vector3(.67,.235,0)).is_empty(),"same side ray hits real side rail higher up")
 ok(ray(d,Vector3(.445,.60,.940),Vector3(.445,.317,.940)).is_empty(),"rounded mattress corner excludes empty AABB corner")
 for x in [-.38,0.,.38]:
  var ratio=pow(x/.465,2);var bot=.6715-.037*ratio;var top=.807-.061*ratio-.107
  ok(ray(d,Vector3(x,(top+bot)/2.,-1.25),Vector3(x,(top+bot)/2.,-.8)).is_empty(),"open physical reveal between two curved ash boards "+str(x))
  ok(not ray(d,Vector3(x,bot-.025,-1.25),Vector3(x,bot-.025,-.80)).is_empty(),"solid lower board positive control "+str(x))
  ok(not ray(d,Vector3(x,top+.034,-1.25),Vector3(x,top+.034,-.80)).is_empty(),"solid upper board positive control "+str(x))
 var json={"asset":"C-BED_MATTRESS-001 Mere R1.2","engine":Engine.get_version_info().string,"passed":fail.is_empty(),"checks":checks,"failures":fail,"measured":actual,"native_pixels":false,"target_hardware_profiling":false,"scope":"Actual Godot 4.8 detached native import, resources, geometry, UVs, physics, LOD and textile bytes; independent source seating and visual review have additional gates. No apartment placement or target performance claim."}
 var args=OS.get_cmdline_user_args();if args.size()>0:
  var fd=FileAccess.open(args[0],FileAccess.WRITE);fd.store_string(JSON.stringify(json,"  ")+"\n");fd.close()
 print("MERE_NATIVE ",JSON.stringify({"passed":json.passed,"failures":fail,"checks":checks.size(),"geometry":actual}));bed.free();quit(0 if fail.is_empty() else 3)
