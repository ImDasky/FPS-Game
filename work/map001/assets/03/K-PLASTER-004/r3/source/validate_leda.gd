extends SceneTree
const P="res://map001/materials/leda/"
var issues:Array[String]=[]
var checks:=0
func need(v:bool,s:String)->void:
 checks+=1
 if not v:issues.append(s)
func jwrite(n:String,value)->void:
 var f=FileAccess.open("user://"+n,FileAccess.WRITE);f.store_line(JSON.stringify(value));f.close()
func _init()->void:call_deferred("test")
func test()->void:
 var pack:PackedScene=load(P+"PF_URB_LedaLime_004.tscn");need(pack!=null,"actual production scene")
 var owner=pack.instantiate();root.add_child(owner);var production_refs=[];var images=[];var meshcheck=[]
 for style in ["Film","Lime"]:
  for kind in ["BaseColor","AO_Rough_Transfer","NormalGL"]:
   var t:Texture2D=load(P+"Leda_"+style+"_"+kind+".png");var im=t.get_image();var nbytes:int=im.get_data_size();need(im.get_size()==Vector2i(1024,768) and im.has_mipmaps(),"metric 0.1875mm map with mips "+kind)
   im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);var raw=Image.load_from_file(t.resource_path);raw.convert(Image.FORMAT_RGBA8)
   need(im.get_data()==raw.get_data(),"exact imported texels "+style+kind);images.append({"name":t.resource_path.get_file(),"sha256":FileAccess.get_sha256(t.resource_path),"native_bytes_with_mips":nbytes,"decoded_rgba_base":im.get_data_size()})
 for key in owner.roles:
  var m:StandardMaterial3D=owner.roles[key];need(m.albedo_texture and m.normal_texture and m.ao_texture==m.roughness_texture and is_zero_approx(m.metallic) and m.roughness_texture_channel==1 and m.ao_texture_channel==0,"true paint/lime dielectric packed optical material "+key)
  production_refs.append({"role":key,"path":m.resource_path,"albedo_tint":[m.albedo_color.r,m.albedo_color.g,m.albedo_color.b],"normal_strength":m.normal_scale,"roughness_gain":m.roughness,"spec":m.metallic_specular,"textures":[m.albedo_texture.resource_path.get_file(),m.roughness_texture.resource_path.get_file(),m.normal_texture.resource_path.get_file()]})
 for tier in ["near","far","bonded_control"]:
  var file="SM_URB_LedaLime_"+tier+".obj";var m:ArrayMesh=load(P+file);var arrays=[];var deg:=0;var wrong:=0;var missing_norm:=0;var invalid_uv:=0;var total:=0;var roles=[]
  need(m.get_surface_count()==7,"all seven physical finish roles "+tier)
  for si in m.get_surface_count():
   var a=m.surface_get_arrays(si);var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX];var keys=[];var ns=[];var uvs=[];var ix=[]
   var role:String=owner.identify(m,si);roles.append(role)
   for j in pos.size():
    keys.append([pos[j].x,pos[j].y,pos[j].z]);ns.append([norm[j].x,norm[j].y,norm[j].z]);uvs.append([uv[j].x,uv[j].y])
    if absf(norm[j].length()-1.)>.001:missing_norm+=1
    if not uv[j].is_finite() or uv[j].y<-.000001 or uv[j].y>1.000001 or uv[j].x<-.000001 or uv[j].x>(3.51 if role in ["MineralCut","PrimerRim","PaintFilmEdge"] else 1.000001):invalid_uv+=1
   for j in range(0,ii.size(),3):
    var i0:int=ii[j];var i1:int=ii[j+1];var i2:int=ii[j+2];ix.append([i0,i1,i2]);var no=(pos[i1]-pos[i0]).cross(pos[i2]-pos[i0]);total+=1
    if no.length()<1e-14:deg+=1
    elif no.dot(norm[i0]+norm[i1]+norm[i2])>1e-16:wrong+=1
   arrays.append({"role":role,"p":keys,"n":ns,"uv":uvs,"indices":ix})
  need(deg==0 and wrong==0 and missing_norm==0 and invalid_uv==0,"native no degenerate tris, equal normal sense, sane UV "+tier)
  roles.sort();var exp=owner.roles.keys();exp.sort();need(roles==exp,"each original material role resolves once "+tier)
  if tier!="bonded_control":
   owner.detail=0 if tier=="near" else 1;need(owner.mesh==m,"native prefab actual tier "+tier)
   for j in m.get_surface_count():
    var key:String=owner.identify(m,j);need(owner.get_surface_override_material(j)==owner.roles[key],"functional native material assignment "+tier+key)
  jwrite(tier+".json",arrays);var ab=m.get_aabb();meshcheck.append({"tier":tier,"native_array_sha256":FileAccess.get_sha256("user://"+tier+".json"),"production_obj_sha256":FileAccess.get_sha256(P+file),"triangles":total,"degenerate":deg,"opposed_normal_sense":wrong,"bad_normal_length":missing_norm,"invalid_uv":invalid_uv,"aabb_m":[[ab.position.x,ab.position.y,ab.position.z],[ab.size.x,ab.size.y,ab.size.z]],"original_roles":roles})
 need(owner.get_child_count()==0 and owner is MeshInstance3D,"inert material witness without gameplay/physics side effects")
 var report={"id":"K-PLASTER-004","actual_checks":checks,"pass":issues.is_empty(),"fail":issues,"version":Engine.get_version_info().string,"meshes":meshcheck,"images":images,"native_role_parameters":production_refs,"scope":"Detached Godot4.8 GL Compatibility import, exact native arrays/textures/prefab. No native graphic frame, target GPU, assembly performance or scoring claim."};jwrite("native.json",report);print(JSON.stringify(report));owner.free();quit(0 if issues.is_empty() else 3)
