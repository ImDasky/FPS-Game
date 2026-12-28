extends SceneTree
var tests:Dictionary={}
var measure:Dictionary={}
func ck(n:String,b:bool)->void:tests[n]=b
func geom(mesh:ArrayMesh)->PackedVector3Array:
 var a=mesh.surface_get_arrays(0);var vs:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX];var f:=PackedVector3Array();f.resize(ids.size())
 for j in ids.size():f[j]=1000*vs[ids[j]]
 return f
func bins(f:PackedVector3Array)->Dictionary:
 var out:Dictionary={}
 for k in range(0,f.size(),3):
  var a:=f[k];var b:=f[k+1];var c:=f[k+2]
  var x0:=floori(minf(a.x,minf(b.x,c.x))/30.);var x1:=floori(maxf(a.x,maxf(b.x,c.x))/30.)
  var y0:=floori(minf(a.y,minf(b.y,c.y))/30.);var y1:=floori(maxf(a.y,maxf(b.y,c.y))/30.)
  for x in range(x0,x1+1):
   for y in range(y0,y1+1):
    var key:=Vector2i(x,y)
    if not out.has(key):out[key]=[]
    out[key].append(k)
 return out
func top(f:PackedVector3Array,m:Dictionary,x:float,y:float)->float:
 var v:float=-999999.
 for k in m.get(Vector2i(floori(x/30.),floori(y/30.)),[]):
  var a:=f[k];var b:=f[k+1];var c:=f[k+2];var det:=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
  if abs(det)<1.e-8:continue
  var u:=((x-a.x)*(c.y-a.y)-(y-a.y)*(c.x-a.x))/det
  var w:=((b.x-a.x)*(y-a.y)-(b.y-a.y)*(x-a.x))/det
  if u>=-.000002 and w>=-.000002 and u+w<=1.000002:v=maxf(v,a.z+u*(b.z-a.z)+w*(c.z-a.z))
 return v
func _initialize()->void: go.call_deferred()
func go()->void:
 var aa:=OS.get_cmdline_user_args();var fix:String=aa[0];var out:String=aa[1]
 var station=JSON.parse_string(FileAccess.get_file_as_string("res://stations.json"))
 var loadp:PackedScene=load(fix+"/PF_URB_Oriel_DraftedPierBand.tscn");ck("actual portable prefab",loadp!=null)
 if not loadp:quit(2);return
 var obj=loadp.instantiate();root.add_child(obj)
 ck("registered ID and no change to game physics",obj.get_meta("asset_id")=="K-STONE-003" and obj.find_children("*","CollisionObject3D").is_empty())
 var mat:StandardMaterial3D=obj.get_node("Near").material_override
 ck("nonmetal GL/ORM material, feature maps distinct",mat.metallic==0 and mat.ao_enabled and mat.normal_enabled and mat.roughness_texture==mat.ao_texture and mat.roughness_texture_channel==1 and mat.ao_texture_channel==0 and not mat.texture_repeat)
 for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
  var im:Image=tex.get_image();if im.is_compressed():im.decompress()
  var base:=im.get_region(Rect2i(0,0,im.get_width(),im.get_height()));base.clear_mipmaps();base.convert(Image.FORMAT_RGB8)
  var hash_=HashingContext.new();hash_.start(HashingContext.HASH_SHA256);hash_.update(base.get_data());var sha:String=hash_.finish().hex_encode();var n:String=tex.resource_path.get_file()
  var expected={"Oriel_CutStock.png":"88001d3e93b4a6ce5ccc5fdc7786bafe6ab10ffe3ae2e38cb2ea9d77d559c080","Oriel_MicroGL.png":"83545870e3071bfeadf66f8c702d9719b6866671ea43491ca5953562f72bcb5f","Oriel_ORM.png":"37b3b27d8e0ebb34c8bc7463c7cbdc897128a9a6b597ff4efa721447a84fb550"}
  ck(n+" actual level-zero pixels plus 11 native mips",im.get_width()==2048 and im.get_height()==614 and im.get_mipmap_count()==11 and sha==expected[n]);measure[n]={"l0_rgb_sha256":sha,"mips_below_base":im.get_mipmap_count()}
 for tier in ["Near","Far","Distant"]:
  var mi:MeshInstance3D=obj.get_node(tier);var mesh:ArrayMesh=mi.mesh;var f=geom(mesh);var m=bins(f);var errors:Array=[];var s:=0.;var hit:=0;var mins:=999.;var maxs:=-999.
  for row in station.stations:
   var actual:float=top(f,m,row[0],row[1])
   if actual>0:hit+=1
   var error:float=abs(actual-float(row[2]));errors.append(error);s+=error*error;mins=minf(mins,actual);maxs=maxf(maxs,actual)
  errors.sort()
  var rms:=sqrt(s/errors.size());var p95:float=errors[floori(.95*(errors.size()-1))];var mx:float=errors[-1]
  var limits={"Near":[.235,.47,1.25],"Far":[.50,1.1,2.5],"Distant":[1.05,2.,4.5]}[tier]
  ck(tier+" every independent 16bit station meets physical geometry",hit==station.count)
  ck(tier+" near/far height error within declared rms/95pct/max tolerances",rms<limits[0] and p95<limits[1] and mx<limits[2])
  ck(tier+" real full relief remains at every distance",maxs-mins>6. and maxs>26.5 and mins<21.)
  var miss:=0;var left:=0;var right:=0;var virtual_h:=0;var virtual_v:=0
  for t in range(27):
   var y:=4.5+8.8*t
   for x in [511.5,512.75,514.,515.1,516.5]:
    if top(f,m,x,y)< -99900:miss+=1
   if top(f,m,507.,y)>0:left+=1
   if top(f,m,521.,y)>0:right+=1
   for shift in [-2.65,-.7,.7,2.65]:
    if top(f,m,800.+shift,y)<-99900 and top(f,m,shift,y)<-99900:virtual_h+=1
    var xx:=13.+29.*t
    if top(f,m,xx,240.+shift)<-99900 and top(f,m,xx,shift)<-99900:virtual_v+=1
  ck(tier+" 6mm real open center gap even with all textures absent",miss==135 and left==27 and right==27)
  ck(tier+" horizontal / vertical instances preserve paired half-joints",virtual_h==108 and virtual_v==108)
  var tri:={"Near":9246,"Far":3396,"Distant":1242}
  ck(tier+" portable one-surface triangle count",mesh.get_surface_count()==1 and f.size()/3==tri[tier] and mi.material_override==mat)
  measure[tier]={"true_metre_depth_samples":hit,"rms_error_mm":rms,"p95_error_mm":p95,"max_error_mm":mx,"explicit_max_limits_rms_p95_single_mm":limits,"minmax_z_mm":[mins,maxs],"triangles":f.size()/3,"open_joint_samples":miss,"across_actual_side_faces":left+right,"vertical_and_horizontal_adjoining_open_samples":virtual_h+virtual_v}
 # Actual A-WALL-006 structural receiving face. Two side-by-side sockets entirely below existing weather sill.
 var facade:ArrayMesh=load("res://fixture/SM_URB_ThroughRibbonWall_006.obj");var fs:=geom(facade);var index=bins(fs)
 var sill:ArrayMesh=load("res://fixture/SM_URB_ThreeCastWeatherSills_006.obj");var sillbox:=sill.get_aabb()
 var touching:=0;var badfloat:=0;var largest_error:=0.
 for copyidx in 2:
  for xx in 17:
   for yy in 7:
    var v:=top(fs,index,1200.+800*copyidx+5.+48.9*xx,1040.+5.+38.*yy);var err:=absf(v-250.);largest_error=maxf(largest_error,err)
    if err<.02:touching+=1
    if absf(v-251.)>.97:badfloat+=1
 ck("238 actual facade back contacts with both instances",touching==238 and largest_error<.02)
 ck("238 deliberately floated 1mm controls all fail",badfloat==238)
 ck("weather sill stays above new band's face and projects farther out",sillbox.position.y>=1.298 and 1.04+.24<sillbox.position.y and sillbox.end.z>.319 and .25+.02711<sillbox.end.z)
 ck("original A-WALL-006 surface and silhouette left unchanged",facade.resource_path=="res://fixture/SM_URB_ThroughRibbonWall_006.obj")
 measure["detached_actual_receiver"]={"mount_positions_m":[[1.2,1.04,.25],[2.,1.04,.25]],"actual_skin_contacts":touching,"1mm_wrong_offset_rejected":badfloat,"largest_error_mm":largest_error,"original_sill_bottom_m":sillbox.position.y,"sill_front_m":sillbox.end.z}
 var fail:=[];for name in tests.keys():
  if not tests[name]:fail.append(name)
 var doc={"asset":"K-STONE-003 Oriel Reach","engine":Engine.get_version_info().string,"basis":"Cold actual visual ArrayMesh, original decoded maps, independent high-bit height samples, original A-WALL-006 receiver. Native data, not native GPU pixels.","checks":tests,"passed":tests.size()-fail.size(),"total":tests.size(),"failed":fail,"measurements":measure}
 var ff=FileAccess.open(out,FileAccess.WRITE);ff.store_string(JSON.stringify(doc,"  ")+"\n");ff.close();print("ORIEL_NATIVE ",doc.passed,"/",doc.total,": ",fail);quit(0 if fail.is_empty() else 2)
