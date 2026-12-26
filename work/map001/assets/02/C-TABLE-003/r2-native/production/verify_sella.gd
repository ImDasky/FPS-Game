extends SceneTree
const Base="res://Map001/Props/C-TABLE-003/"
var tests=[];var failures=[];var ob
func _initialize():call_deferred("run")
func req(b:bool,n):
 tests.append([n,b]);if not b:failures.append(n)
func data(mm:Mesh):
 var a=mm.surface_get_arrays(0)
 return {"v":a[Mesh.ARRAY_VERTEX],"i":a[Mesh.ARRAY_INDEX],"u":a[Mesh.ARRAY_TEX_UV],"n":a[Mesh.ARRAY_NORMAL],"t":a[Mesh.ARRAY_TANGENT]}
func hits(a,point:Vector3,axis_index:int,low:float,hi:float):
 var v:PackedVector3Array=a.v;var ids:PackedInt32Array=a.i;var result=[]
 var axes=[0,1,2];axes.erase(axis_index);var u:int=axes[0];var w:int=axes[1]
 var start=point;start[axis_index]=low-.03;var dir=Vector3.ZERO;dir[axis_index]=1.
 for i in range(0,ids.size(),3):
  var p=v[ids[i]];var q=v[ids[i+1]];var r=v[ids[i+2]]
  if point[u]<minf(p[u],minf(q[u],r[u]))-.000001 or point[u]>maxf(p[u],maxf(q[u],r[u]))+.000001 or point[w]<minf(p[w],minf(q[w],r[w]))-.000001 or point[w]>maxf(p[w],maxf(q[w],r[w]))+.000001:continue
  var h=Geometry3D.ray_intersects_triangle(start,dir,p,q,r)
  if h is Vector3 and h[axis_index]>=low-.000003 and h[axis_index]<=hi+.000003:
   var duplicate=false
   for a0 in result:
    if absf(h[axis_index]-a0)<.000008:duplicate=true
   if not duplicate:result.append(h[axis_index])
 result.sort();return result
func phys(a,b):
 return ob.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func run():
 ob=load(Base+"PF_SellaConsole.tscn").instantiate();root.add_child(ob);await physics_frame;await physics_frame
 var detail={}
 for tier in ["Near","Far"]:
  var w=ob.get_node(tier+"wood");var fit=ob.get_node(tier+"fitting")
  var wood=data(w.mesh);var trim=data(fit.mesh)
  var count=8352 if tier=="Near" else 3040
  req((wood.i.size()+trim.i.size())/3==count,tier+" native explicit triangle count")
  req(w.mesh.get_surface_count()==1 and fit.mesh.get_surface_count()==1,tier+" two compact material surfaces")
  req(w.mesh.get("_surfaces")[0].get("lods",[]).is_empty() and fit.mesh.get("_surfaces")[0].get("lods",[]).is_empty(),tier+" no hidden auto tiers")
  req(wood.t.size()==wood.v.size()*4 and trim.t.size()==trim.v.size()*4,tier+" actual imported tangent basis on both")
  var ecount=0;var mixed=0
  for ix in range(0,wood.i.size(),3):
   var k=0
   for j in range(3):k+=int(absf(wood.u[wood.i[ix+j]].y)>90.0)
   if k>0 and k<3:mixed+=1
   if k==3:ecount+=1
  req(ecount>20 and mixed==0,tier+" exact end-grain role is disjoint at every native triangle")
  var legs=[];var paired=0
  for sx in [-1,1]:
   for sz in [-1,1]:
    for dx in [-.0097,-.0033,.0059,.0101]:
     for dz in [-.0086,-.0021,.0068]:
      var levels=hits(wood,Vector3(sx*.425+dx,0,sz*.117+dz),1,.7806,.7818)
      if levels.size()==2:
       legs.append((levels[1]-levels[0])*1000.);paired+=1
  req(paired==48 and legs.min()>.31 and legs.max()<.39,tier+" 48 actual through-sections now show 0.35mm bearing depth on four stiles")
  var pocket=[];var open_inside=0;var solid_if_back=0
  for sx in [-1,1]:
   for dx in [-.0144,-.0081,0.0009,.0083,.0141]:
    var x=sx*.2076+dx
    var met=hits(trim,Vector3(x,.711,0),2,.123,.159);var front=hits(wood,Vector3(x,.711,0),2,.119,.138)
    if met.size()>=2 and front.size()>=1:pocket.append(1000.*(met.min()-front.max()))
    var through=hits(trim,Vector3(x,0,.1412),1,.704,.715)
    if through.is_empty():open_inside+=1
    var touch=hits(wood,Vector3(x,.711,0),2,.125,.131)
    if not touch.is_empty():solid_if_back+=1
  req(pocket.size()==10 and pocket.min()>16. and pocket.max()<30.,tier+" actual bent-leather clearance lengthwise across both receivers")
  req(open_inside==10 and solid_if_back==10,tier+" 10 rays see open grip pocket with real wooden fascia behind")
  detail[tier]={"end_sentinel_faces":ecount,"mixed":mixed,"faces":count,"stile_pairs":paired,"bearing_depth_mm":[legs.min(),legs.max()],"grip_gap_mm":[pocket.min(),pocket.max()],"pocket_samples":pocket.size()}
 var mat=ob.get_node("Nearwood").material_override;var fm=ob.get_node("Nearfitting").material_override
 req(mat is ShaderMaterial and mat==ob.get_node("Farwood").material_override and fm==ob.get_node("Farfitting").material_override,"Both tiers reuse the correct two actual materials")
 var sz={"face_color":1024,"face_normal":1024,"face_rough":1024,"end_color":256};var texture_bytes=0
 for c in sz:
  var tex:Texture2D=mat.get_shader_parameter(c);req(tex.get_size()==Vector2(sz[c],sz[c]),c+" exact texture binding")
  var im=tex.get_image();var src=Image.load_from_file(ProjectSettings.globalize_path(tex.resource_path))
  var levels=im.get_mipmap_count();req(levels==(10 if sz[c]==1024 else 8),c+" complete expected mip chain")
  im.clear_mipmaps();im.convert(Image.FORMAT_RGB8);src.convert(Image.FORMAT_RGB8);req(im.get_data()==src.get_data(),c+" native base bytes match physical source");texture_bytes+=im.get_data_size()
 for t in [fm.albedo_texture,fm.roughness_texture,fm.metallic_texture,fm.normal_texture]:
  var ig=t.get_image();var src=Image.load_from_file(ProjectSettings.globalize_path(t.resource_path));req(ig.get_width()==256 and ig.get_height()==384,"Fixed original fitting role atlas")
  ig.clear_mipmaps();ig.convert(Image.FORMAT_RGB8);src.convert(Image.FORMAT_RGB8);req(ig.get_data()==src.get_data(),"Exact native fitting base");texture_bytes+=ig.get_data_size()
 var soils=[]
 for sx in [-1,1]:
  for sz0 in [-1,1]:
   var x=.4382*sx;var z=.1262*sz0;var h=phys(Vector3(x,-.025,z),Vector3(x,.02,z))
   req(not h.is_empty() and absf(h.position.y)<.00002,"Fitted stile projection meets floor: "+str(sx)+str(sz0));if not h.is_empty():soils.append(h.position.y)
 var top=phys(Vector3(0,.88,.01),Vector3(0,.75,.01))
 req(not top.is_empty() and absf(top.position.y-.7995)<.00002,"Working tabletop height")
 req(phys(Vector3(0,.24,.17),Vector3(0,.24,0)).is_empty(),"No invisible box across long open front")
 req(not phys(Vector3(0,.242,0),Vector3(0,.242,-.15)).is_empty(),"Separate rear stretcher returns a native contact")
 ob.position.y=.007;await physics_frame;await physics_frame
 for sx in [-1,1]:
  for sz0 in [-1,1]:
   var x=.4382*sx;var z=.1262*sz0
   req(phys(Vector3(x,-.02,z),Vector3(x,.004,z)).is_empty(),"Raised known-off table cannot still bear on grade "+str(sx)+str(sz0))
 var result={"asset":"C-TABLE-003 R2 Sella console","passed":failures.is_empty(),"failures":failures,"tests":tests,"native":Engine.get_version_info().string,"details":detail,"decoded_base_rgb8":texture_bytes,"software_native_data_only":true,"graphical_native":false,"actual_map":false}
 var args=OS.get_cmdline_user_args();if args.size():
  var f=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close()
 print("SELLA_NATIVE ",JSON.stringify({"passed":result.passed,"fails":failures,"test_count":tests.size(),"data":detail,"actual_bound_texture_bytes":texture_bytes}));ob.free();quit(0 if failures.is_empty() else 5)
