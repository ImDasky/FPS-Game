extends SceneTree
var checks=[];var failed=[];var details={}
func check(n:String,ok:bool):
 checks.append({"name":n,"pass":ok})
 if not ok:failed.append(n)
func _initialize():call_deferred("run")
func section(v:PackedVector3Array,ix:PackedInt32Array,x:float,z:float)->Array:
 var ys=[]
 for j in range(0,ix.size(),3):
  var a=v[ix[j]];var b=v[ix[j+1]];var c=v[ix[j+2]];var ex=float(b.x)-a.x;var ez=float(b.z)-a.z;var fx=float(c.x)-a.x;var fz=float(c.z)-a.z;var det=ex*fz-ez*fx
  if abs(det)<1e-13:continue
  var xx=x-a.x;var zz=z-a.z;var u=(xx*fz-zz*fx)/det;var w=(ex*zz-ez*xx)/det
  if u>=-.000001 and w>=-.000001 and u+w<=1.000001:ys.append(float(a.y)+(float(b.y)-a.y)*u+(float(c.y)-a.y)*w)
 ys.sort();var yy=[]
 for y in ys:
  if yy.is_empty() or abs(y-yy[-1])>.000008:yy.append(y)
 return yy
func run():
 var origin=Node3D.new();root.add_child(origin);var scene=load("res://library/F-GLASS_PILE-002.tscn");check("native scene",scene is PackedScene);if scene==null:quit(2);return
 var asset=scene.instantiate();origin.add_child(asset);check("five distinct native visual pieces per tier",asset.get_child_count()==10);check("original asset ID",asset.get_meta("asset_id")=="F-GLASS_PILE-002");check("no collision or live break system in passive decoration",asset.find_children("*","CollisionObject3D").is_empty())
 var host=load("res://host/D-SIDEWALK-003.tscn").instantiate();origin.add_child(host);await physics_frame;await physics_frame
 var pos=Vector3(.72,.100,-1.48);asset.position=pos;var ds=origin.get_world_3d().direct_space_state
 var specs=JSON.parse_string(FileAccess.get_file_as_string("res://sections.json"));var sourcecounts=JSON.parse_string(FileAccess.get_file_as_string("res://form-metrics.json"));var tot={"Near":0,"Far":0};var unique={};var across={};var mems={};var masks={}
 for t in ["Near","Far"]:
  for n in ["AmberHeel","SeafoamFinish","OliveShoulder","FlintPanel","HoneyFoot"]:
   var ob=asset.get_node(t+"_"+n);var mesh=ob.mesh as ArrayMesh;var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var no=a[Mesh.ARRAY_NORMAL];var tan=a[Mesh.ARRAY_TANGENT];var uv=a[Mesh.ARRAY_TEX_UV];var key=t+"_"+n;var src=sourcecounts[t][n];var ar_ok=v.size()==no.size() and uv.size()==v.size() and tan.size()==4*v.size() and ix.size()==3*int(src.triangles)
   for i in v.size():
    if not v[i].is_finite() or abs(no[i].length()-1.)>.008 or not uv[i].is_finite():ar_ok=false;break
   check(key+" finite resolved renderer triangles normals UV and tangents",ar_ok);tot[t]+=ix.size()/3;mems[key]=v.to_byte_array().size()+no.to_byte_array().size()+tan.to_byte_array().size()+uv.to_byte_array().size()+ix.to_byte_array().size()
   check(key+" actual LOD and cull",is_equal_approx(ob.visibility_range_begin,0. if t=="Near" else 1.85) and is_equal_approx(ob.visibility_range_end,1.85 if t=="Near" else 9.) and ob.cast_shadow==0)
   var mat=ob.material_override as ShaderMaterial;check(key+" source material+optical params",mat!=null and mat.shader!=null and mat.get_shader_parameter("extinction")>.08 and mat.get_shader_parameter("extinction")<.30)
   if t=="Near":
    var cal=mat.get_shader_parameter("mesh_caliper")as Texture2D;var image=cal.get_image();var cal_source=Image.new();cal_source.load_png_from_buffer(FileAccess.get_file_as_bytes("res://library/maps/"+n+"_WallCaliper.png"));var mips=image.get_mipmap_count();image.clear_mipmaps();image.convert(Image.FORMAT_RGBA8);cal_source.convert(Image.FORMAT_RGBA8)
    check(key+" authentic per-piece wall caliper pixels and seven downsample levels",cal.get_width()==192 and mips==7 and image.get_data()==cal_source.get_data()and mat.shader.code.contains("texture(mesh_caliper,UV)"))
    var coefficients=mat.get_shader_parameter("absorption_per_m");var thick=mat.get_shader_parameter("shell_mm");check(key+" bounded real background sampler, thickness and absorption",mat.shader.code.contains("hint_screen_texture")and mat.shader.code.contains("refract(") and thick>=1.8 and thick<=3.5 and coefficients is Vector3 and coefficients.x>0 and coefficients.y>0 and coefficients.z>0 and max(coefficients.x,max(coefficients.y,coefficients.z))<500.0)
   else:check(key+" far variant has no opaque-screen sampler",not mat.shader.code.contains("hint_screen_texture"))
   var mask=mat.get_shader_parameter("surface_data") as Texture2D;var normal=mat.get_shader_parameter("micro_normal")as Texture2D;check(key+" authored control+micro-surface textures",mask!=null and normal!=null and mask.get_width()==512 and normal.get_width()==512);unique[mat.get_instance_id()]=true;masks[mask.get_instance_id()]=true;masks[normal.get_instance_id()]=true
   var reads=[];var ok=true;var neg=true
   for row in specs[n].stations:
    var y=section(v,ix,row.xz_m[0],row.xz_m[1]);var expected=row["near_y_m" if t=="Near"else"far_y_m"]
    if y.size()!=2:ok=false;neg=false;continue
    var err=max(abs(y[0]-expected[0]),abs(y[1]-expected[1]));var th=(y[1]-y[0])*1000.;var wrong=th*float(row.negative_y_scale);ok=ok and err<.000027 and th>1.30;neg=neg and wrong<.25;reads.append({"mm":th,"nominal_flattened_control_mm":wrong,"max_error_vs_source_um":err*1e6})
   check(key+" four two-surface native optical wall sections match independent source",ok);check(key+" near-flat wrong witness fails physical thickness",neg)
   var low=v[0];for p in v:if p.y<low.y:low=p
   var x=low.x+pos.x;var z=low.z+pos.z;var h=ds.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.25,z),Vector3(x,-.12,z),1))
   var raw=host.get_node("Near").mesh.surface_get_arrays(0);var floorx=section(raw[Mesh.ARRAY_VERTEX],raw[Mesh.ARRAY_INDEX],x,z);check(key+" visible original floor+physics seat; 3mm float rejected",abs(low.y)<.000010 and h.has("position")and abs(h.position.y-pos.y)<.00012 and not floorx.is_empty()and abs(floorx.max()-pos.y)<.00012 and .003-abs(floorx.max()-pos.y)>.00285)
   details[key]={"stations":reads,"lowest":low,"receiving_floor":floorx,"physics":h.get("position",null),"triangles":ix.size()/3}
 check("real reduced far geometry near 13768 to far 2020",tot.Near==13768 and tot.Far==2020);check("five measured near+four far optical variants, two shared texture masks",unique.size()==9 and masks.size()==2)
 for file in ["Comber_Control","Comber_MicroNormalGL"]:
  var path="res://library/maps/"+file+".png";var tex=load(path) as Texture2D;var im=tex.get_image();var levels=im.get_mipmap_count();im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8)
  var src=Image.new();var rc=src.load_png_from_buffer(FileAccess.get_file_as_bytes(path));src.convert(Image.FORMAT_RGBA8)
  check(file+" exact base pixels plus complete nine-level mip chain",rc==OK and levels==9 and im.get_data()==src.get_data())
 var result={"scope":"Two cold native Godot Compatibility imports; runtime shader parameters and geometry/receiver arrays, actual physics contacts. No native game pixels, transmission certification, target GPU frame time or finished-art claim.","engine":Engine.get_version_info().string,"count":checks.size(),"failed":failed,"checks":checks,"details":details,"native_cpu_mesh_arrays_bytes":mems,"triangles":tot}
 print("COMBER_RESULT ",JSON.stringify(result));quit(0 if failed.is_empty()else 2)
