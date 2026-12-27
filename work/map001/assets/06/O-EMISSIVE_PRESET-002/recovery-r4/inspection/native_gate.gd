extends SceneTree
var errors=[];var tests=0
func ck(v:bool,s:String):
 tests+=1
 if not v:errors.append(s);printerr("Varris: "+s)
func xyz(x:Vector3):return [x.x,x.y,x.z]
func col(x:Color):return [x.r,x.g,x.b,x.a]
func key(x:Vector3):return "%d:%d:%d"%[roundi(x.x*1000000),roundi(x.y*1000000),roundi(x.z*1000000)]
func front(m:Mesh,x:float,y:float):
 var ar=m.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX];var ix=ar[Mesh.ARRAY_INDEX];var z=-99.
 for k in range(0,ix.size(),3):
  var a:Vector3=v[ix[k]];var b:Vector3=v[ix[k+1]];var c:Vector3=v[ix[k+2]]
  var u=Vector2(b.x-a.x,b.y-a.y);var w=Vector2(c.x-a.x,c.y-a.y);var p=Vector2(x-a.x,y-a.y);var den=u.cross(w)
  if abs(den)<1e-12:continue
  var l=p.cross(w)/den;var h=u.cross(p)/den
  if l<-.0000005 or h<-.0000005 or l+h>1.0000005:continue
  z=max(z,a.z+l*(b.z-a.z)+h*(c.z-a.z))
 return z
func image_at(im:Image,x:float,y:float):return im.get_pixel(roundi(x/.418*(im.get_width()-1)),roundi(y/.150*(im.get_height()-1)))
func write_json(path:String,obj:Variant):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(obj,"",false,true));f.close()
func _initialize():call_deferred("run")
func run():
 var base=OS.get_environment("VARRIS_HOME");var art=load(base+"/PF_URB_VarrisIndex04_002.tscn")as PackedScene;var a=art.instantiate();var b=art.instantiate();root.add_child(a);root.add_child(b);await process_frame
 ck(a.get_child_count()==3 and b.get_child_count()==3,"three distinct real solids per optical witness")
 var ink=a.get_node("OpalBackprint").material_override as ShaderMaterial;var cov=a.get_node("ProtectiveCover").material_override as StandardMaterial3D;var ctrl=ink.get_shader_parameter("index_mask")as Texture2D;var im=ctrl.get_image()
 ck(ink!=b.get_node("OpalBackprint").material_override and ink.shader!=null,"local native material ownership")
 a.level=0.;ck(is_zero_approx(ink.get_shader_parameter("illumination"))and is_equal_approx(b.printed.get_shader_parameter("illumination"),.8),"one optical plate can go dormant without affecting another")
 a.level=12.;ck(a.level==3. and is_equal_approx(ink.get_shader_parameter("illumination"),3.),"bounded high input")
 a.level=-2.;ck(a.level==0.,"bounded negative input");a.level=.8
 var uniform_names=[]
 for u in ink.shader.get_shader_uniform_list():uniform_names.append(str(u.name))
 ck("illumination"in uniform_names and "index_mask"in uniform_names and "back_ink"in uniform_names and "opal_day"in uniform_names and "amber_light"in uniform_names,"actual shader resources")
 ck(im!=null and im.get_size()==Vector2i(1024,512),"actual native mask level zero")
 ck(im.has_mipmaps() and im.get_mipmap_count()==10,"full actual 1024x512 -> 1x1 mip chain")
 var m0=im;var data=im.get_data();var m10=Image.create_from_data(1,1,false,im.get_format(),data.slice(im.get_mipmap_offset(10)));var sum=Vector3.ZERO
 for yy in m0.get_height():
  for xx in m0.get_width():
   var c=m0.get_pixel(xx,yy);sum+=Vector3(c.r,c.g,c.b)
 sum/=m0.get_width()*m0.get_height();var av=m10.get_pixel(0,0)
 ck(sum.x>.07 and sum.x<.21 and abs(sum.x-av.r)<.01,"terminal mip retains measured original glyph area")
 ck(sum.y<.035 and sum.y>0.002 and abs(sum.y-av.g)<.01,"narrow non-emitting registration channel retains coverage")
 var dotp=image_at(m0,.07,.0778);var hollow=image_at(m0,.070,.090);var zero_hole=image_at(m0,.195,.0762);var zero_ink=image_at(m0,.1665,.0762);var four_hole=image_at(m0,.282,.075);var four_ink=image_at(m0,.298,.108);var reg=image_at(m0,.1132,.088)
 ck(dotp.r>.96 and hollow.r<.03,"locator dot and annular air return independently")
 ck(zero_hole.r<.02 and zero_ink.r>.95 and four_hole.r<.02 and four_ink.r>.96,"both original number counters remain open")
 ck(reg.r<.02 and reg.g>.78 and reg.b<.02,"keyline cannot become an emitter")
 ck(cov.clearcoat_enabled and cov.clearcoat>.7 and cov.clearcoat_roughness<.2 and cov.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA,"actual distinct clear upper finish")
 ck(cov.albedo_color.a<.05 and cov.cull_mode==BaseMaterial3D.CULL_BACK,"cover not an opaque plaque or two coplanar overlays")
 var meshes=[];var dump={};var geo=[]
 for n in ["BrushedCarrier","OpalBackprint","ProtectiveCover"]:
  var m=a.get_node(n).mesh as ArrayMesh;meshes.append(m);var arr=m.surface_get_arrays(0);var vs=arr[Mesh.ARRAY_VERTEX];var ns=arr[Mesh.ARRAY_NORMAL];var us=arr[Mesh.ARRAY_TEX_UV];var indices=arr[Mesh.ARRAY_INDEX]
  ck(m.get_surface_count()==1 and vs.size()==ns.size() and us.size()==vs.size(),"shared channels "+n)
  ck(arr[Mesh.ARRAY_TANGENT].size()==4*vs.size(),"native tangent channel "+n)
  var edge={};var min_dot=1.;var min_area=1.;var volume=0.;var baduv=false
  for k in range(0,indices.size(),3):
   var ia:int=indices[k];var ib:int=indices[k+1];var ic:int=indices[k+2];var p:Vector3=vs[ia];var q:Vector3=vs[ib];var r:Vector3=vs[ic];var neg=(q-p).cross(r-p);min_area=min(min_area,neg.length()*.5);volume-=p.dot(q.cross(r))/6.;min_dot=min(min_dot,-neg.normalized().dot(ns[ia]));var keys=[key(p),key(q),key(r)]
   for j in 3:
    var left=keys[j];var right=keys[(j+1)%3];var pt=left+"|"+right if left<right else right+"|"+left;edge[pt]=edge.get(pt,0)+1
   if not us[ia].is_finite() or us[ia].x<-.001 or us[ia].x>1.001 or us[ia].y<-.001 or us[ia].y>1.001:baduv=true
  ck(indices.size()==864 and min_area>1e-11,"288 nondegenerate triangles "+n)
  ck(edge.values().all(func(q):return q==2) and volume>0.,"closed manifold in local metre geometry "+n)
  ck(min_dot>.995 and not baduv,"actual outward normals and primary UVs "+n)
  var bb=m.get_aabb();geo.append({"part":n,"triangles":indices.size()/3,"source_aabb":xyz(bb.position),"extents":xyz(bb.size),"volume_m3":volume,"minimum_face_area_m2":min_area,"min_normal_agreement":min_dot})
  if OS.get_environment("VARRIS_STUDY")!="":
   var v0=[];var n0=[];var u0=[]
   for v in vs:v0.append(xyz(v))
   for v in ns:n0.append(xyz(v))
   for v in us:u0.append([v.x,v.y])
   dump[n]={"v":v0,"n":n0,"uv":u0,"ix":Array(indices)}
 var ca=meshes[0].get_aabb();var ba=meshes[1].get_aabb();var top=meshes[2].get_aabb()
 ck(abs(ca.position.z)<1e-6 and abs(ca.end.z-ba.position.z)<1e-6,"mount datum and printed carrier seated")
 ck(abs(top.size.z-.0015)<.000002 and abs(top.position.z-ba.end.z-.00015)<.000002 and abs(top.end.z-ba.end.z-.00165)<.000002,"real 1.50mm upper solid, 0.15mm assembly gap and 1.65mm optical separation")
 ck(top.size.x>.418 and top.size.x<ca.size.x and top.size.y>ba.size.y and top.size.y<ca.size.y,"no cover overhang beyond carrier")
 var wall=load("res://verified/wall.obj")as Mesh;var station=Vector3(.76,1.48,.25);var zmax=0.;var bad5=0
 for ix in 13:
  for iy in 7:
   var x=station.x+lerp(-.208,.208,ix/12.);var y=station.y+lerp(.002,.154,iy/6.);var surf=front(wall,x,y);zmax=max(zmax,abs(surf-station.z));if abs(surf-(station.z+.005))>.0045:bad5+=1
 ck(zmax<.000025,"91 real service-wall vertices sit at actual closed-face receiver")
 ck(bad5==91,"purposefully floating +5mm configuration fails across all sites")
 var socket=front(wall,1.68,1.72)
 ck(abs(socket-.05)<.0001,"negative location recognises actual recessed cabinet rather than an infinite plane")
 ck(a.find_children("*","Light3D",true,false).size()==0 and a.find_children("*","CollisionObject3D",true,false).size()==0 and not a.is_processing(),"no lights, collision, tick or gameplay system introduced")
 var out={"asset":"O-EMISSIVE_PRESET-002 Varris R4, new recovery asset; R2/R3 original files absent","checks":tests,"failures":errors,"engine":Engine.get_version_info().string,"parts":geo,"native_mask_pixel_extent":[1024,512],"native_mips":im.get_mipmap_count(),"mask_coverages":[sum.x,sum.y,sum.z],"terminal_mip":col(av),"upper_shell_thickness_m":top.size.z,"separation_from_backprint_to_optical_face_m":top.end.z-ba.end.z,"91_original_receiving_max_gap_m":zmax,"native_shader_uniforms":uniform_names,"scope":"Actual Godot headless data/mesh/material/texture/independent control and receiver stations. Not game pixels or radiance, GI, contrast at distance or performance."}
 write_json(OS.get_environment("VARRIS_OUT"),out)
 if OS.get_environment("VARRIS_STUDY")!="":write_json(OS.get_environment("VARRIS_STUDY")+"/actual-forms.json",{"parts":dump,"wall":xyz(station),"summary":out})
 quit(0 if errors.is_empty() else 1)
