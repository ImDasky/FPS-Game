extends SceneTree
var ok:Dictionary={}
var measurements:Dictionary={}
func run_test(n:String,pass_:bool)->void:ok[n]=pass_
func _initialize()->void:call_deferred("go")
func corner_key(v:Vector3,n:Vector3)->String:
 return str(roundi(v.x*1000000.))+","+str(roundi(v.y*1000000.))+","+str(roundi(v.z*1000000.))+":"+str(roundi(n.x*1024.))+","+str(roundi(n.y*1024.))+","+str(roundi(n.z*1024.))
func get_triangles(m:ArrayMesh,withuv:bool)->Array:
 var ar=m.surface_get_arrays(0);var ids:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var vv:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var result:Array[String]=[];var regions:=[0,0,0,0];var mismatched:=0
 for i in range(0,ids.size(),3):
  var f:Array[String]=[]
  for j in 3:
   var k:=ids[i+j];var v:=vv[k];var pos:Vector2=uv[k];f.append(corner_key(v,nn[k]))
   if withuv:
    var h:=0 if v.x>0 and v.y>0 else 1 if v.y>0 else 2 if v.x>0 else 3
    var ix:=1 if pos.x>=.5 else 0;var iy:=0 if pos.y>=.5 else 1
    if iy*2+ix!=h:mismatched+=1
    regions[h]+=1
  f.sort();result.append("|".join(f))
 result.sort()
 return [result,regions,mismatched]
func go()->void:
 var args=OS.get_cmdline_user_args();var src:String=args[0]
 var af:PackedScene=load(src+"/production/PF_URB_Beryl_FittedPushPlate.tscn")
 var bf:PackedScene=load(src+"/variants/paired-heads/production/PF_URB_Beryl_FittedPushPlate_R11.tscn")
 run_test("original and same-slot candidate each instantiate",af!=null and bf!=null)
 if not af or not bf:quit(2);return
 var a=af.instantiate();var b=bf.instantiate();root.add_child(a);root.add_child(b)
 for name in ["FaceNear","FaceFar","FittedDistant"]:
  var na=a.get_node(name);var nb=b.get_node(name)
  run_test(name+" shares identical actual mesh and finish resources",na.mesh==nb.mesh and na.material_override==nb.material_override)
 for name in ["HeadsNear","HeadsFar"]:
  var na=a.get_node(name);var nb=b.get_node(name);var t0=get_triangles(na.mesh,false);var t1=get_triangles(nb.mesh,true)
  run_test(name+" exact sorted physical triangle+normal identities",t0[0]==t1[0] and t1[0].size()==(2112 if name=="HeadsNear" else 1024))
  run_test(name+" four actual crown UV charts in correct quadrants",t1[2]==0 and t1[1].min()>0)
  run_test(name+" different crown finish and unchanged LOD boundaries",na.material_override!=nb.material_override and na.visibility_range_begin==nb.visibility_range_begin and na.visibility_range_end==nb.visibility_range_end)
  measurements[name]={"triangle_count":t0[0].size(),"uv_vertices_by_physical_crown":t1[1],"UV_to_crown_mismatches":t1[2]}
 var finish:StandardMaterial3D=b.get_node("HeadsNear").material_override
 run_test("registered crown ORM/GL vs independent parent finish",finish==b.get_node("HeadsFar").material_override and finish!=b.get_node("FaceNear").material_override and finish.normal_enabled and finish.roughness_texture==finish.metallic_texture and finish.metallic_texture_channel==2 and finish.roughness_texture_channel==1 and finish.anisotropy==0.0)
 for tex in [finish.albedo_texture,finish.normal_texture,finish.roughness_texture]:
  var im:Image=tex.get_image();if im.is_compressed():im.decompress()
  var l:=im.get_region(Rect2i(0,0,im.get_width(),im.get_height()));l.clear_mipmaps();l.convert(Image.FORMAT_RGB8)
  var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(l.get_data());var digest:String=h.finish().hex_encode()
  var expected:Dictionary={"Beryl_R11_TurnedAlloy.png":"2c1e193a79d9e96c56204c5db11d8b85ac290e66c223e47899dad61fce8f8b5e","Beryl_R11_TurnedGL.png":"1ae50dbafbbc2fbd29f7d178619c93d8d9c9a39d9b61ed754e4ed0c3b0c30a7d","Beryl_R11_TurnedORM.png":"241941dc9936b1302d6f9c14897e5bec20cec4dca3d689ea208c64c20be2861b"}
  var nm:String=tex.resource_path.get_file()
  run_test(nm+" 512-squared native 9 lower mips exact level-zero RGB",im.get_width()==512 and im.get_height()==512 and im.get_mipmap_count()==9 and expected[nm]==digest)
  measurements[nm]={"raw_l0_RGB_SHA256":digest,"mips_below_zero":im.get_mipmap_count()}
 var f:Array=[]
 for k in ok.keys():
  if not ok[k]:f.append(k)
 var d={"asset":"K-METAL-006 same-slot R1.1, registered per-fastener UVs and separate material only","engine":Engine.get_version_info().string,"checks":ok,"measurement":measurements,"total":ok.size(),"passed":ok.size()-f.size(),"failed":f}
 var fd=FileAccess.open(args[1],FileAccess.WRITE);fd.store_string(JSON.stringify(d,"  ")+"\n");fd.close();print("TURNED_NATIVE ",d.passed,"/",d.total,": ",f);quit(0 if f.is_empty() else 2)
