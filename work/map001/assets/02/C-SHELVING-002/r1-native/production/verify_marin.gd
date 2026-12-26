extends SceneTree
const Base="res://Map001/Props/C-SHELVING-002/"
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
func tex_equal(t,xx,yy,mm):
 var im=t.get_image();var src=Image.load_from_file(ProjectSettings.globalize_path(t.resource_path));var levels=im.get_mipmap_count()
 req(im.get_width()==xx and im.get_height()==yy and levels==mm,t.resource_path+" expected size and explicit mip levels")
 im.clear_mipmaps();im.convert(Image.FORMAT_RGB8);src.convert(Image.FORMAT_RGB8);req(im.get_data()==src.get_data(),t.resource_path+" actual native base pixels match checked original")
 return im.get_data_size()
func run():
 ob=load(Base+"PF_MarinDisplay.tscn").instantiate();root.add_child(ob);await physics_frame;await physics_frame
 var results={};var surfbytes=0
 for tier in ["Near","Far"]:
  var wo=ob.get_node(tier+"wood");var fr=ob.get_node(tier+"steel");var w=data(wo.mesh);var s=data(fr.mesh)
  var target=19316 if tier=="Near" else 5956
  req((w.i.size()+s.i.size())/3==target,tier+" real imported source triangles both roles")
  req(wo.mesh.get_surface_count()==1 and fr.mesh.get_surface_count()==1,tier+" two surfaces; genuine distinct roles")
  req(wo.mesh.get("_surfaces")[0].get("lods",[]).is_empty() and fr.mesh.get("_surfaces")[0].get("lods",[]).is_empty(),tier+" prevent layered automatic & explicit LOD")
  req(w.t.size()==w.v.size()*4 and s.t.size()==s.v.size()*4,tier+" tangent basis on both")
  var mixed=0;var end_faces=0
  for j in range(0,w.i.size(),3):
   var nn=0
   for k in range(3):nn+=int(absf(w.u[w.i[j+k]].y)>90)
   if nn==3:end_faces+=1
   elif nn!=0:mixed+=1
  req(mixed==0 and end_faces>=6,tier+" unambiguous per-face wood cut vs side")
  var seat=[];var sub_rail=[];var nw=0;var strict=0
  for ti in [[.205,-.165,.211],[.515,-.164,.130],[.826,-.164,-.005]]:
   var y=ti[0]
   for z0 in [ti[1]+.012,ti[2]-.012]:
    for sx in [-1.,1.]:
     for dx in [-.0139,.0071]:
      var p=Vector3(sx*.492+dx,0,z0+.00024)
      var ws=hits(w,p,1,y-.0003,y+.0001)
      var allmetal=hits(s,p,1,y-.0012,y+.0004)
      if ws.size()==1 and allmetal.size()==3:
       seat.append((ws[0]-allmetal[2])*1000.);sub_rail.append((ws[0]-allmetal[1])*1000.);nw+=1
   # Solid timber exists here, but front of the stepped silhouette is empty by expected design.
   var midz=(ti[1]+ti[2])*.5
   var zfaces=hits(w,Vector3(-.201,y+.008,0),2,ti[1]-.012,ti[2]+.012)
   if zfaces.size()>=2 and zfaces.max()<=ti[2]+.0001 and zfaces.min()<=ti[1]+.0002:strict+=1
  req(nw==24 and seat.min()>-.24 and seat.max()<-.17,tier+" actual imported wood seats into separate rubber pads at 24 positions across all staggered decks")
  req(nw==24 and sub_rail.min()>.50 and sub_rail.max()<.60,tier+" native geometric fallback misses by 0.55mm if the setting pad is removed")
  req(strict==3,tier+" three real and different timber depths lead into air in front")
  results[tier]={"triangles":target,"end_faces":end_faces,"mixed_faces":mixed,"pad_stations":nw,"actual_seat_mm":([seat.min(),seat.max()]if seat.size()else []),"without_pads_mm":([sub_rail.min(),sub_rail.max()]if sub_rail.size()else [])}
 var wood=ob.get_node("Nearwood").material_override;var coat=ob.get_node("Nearsteel").material_override
 req(wood is ShaderMaterial and wood==ob.get_node("Farwood").material_override and coat==ob.get_node("Farsteel").material_override and wood.resource_path=="res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres","Both tiers bind the exact existing shared Sella/Wood092 material, zero duplicated wood source")
 for k in ["face_color","face_rough","face_normal","end_color"]:
  var size=256 if k=="end_color"else 1024;surfbytes+=tex_equal(wood.get_shader_parameter(k),size,size,8 if size==256 else 10)
 for t in [coat.albedo_texture,coat.roughness_texture,coat.metallic_texture,coat.normal_texture]:surfbytes+=tex_equal(t,512,768,9)
 for triple in [[.205,-.165,.211],[.515,-.164,.130],[.826,-.164,-.005]]:
  var u=triple[0];var r=phys(Vector3(.021,u+.042,(triple[1]+triple[2])*.5),Vector3(.021,u-.003,(triple[1]+triple[2])*.5))
  req(not r.is_empty() and absf(r.position.y-u-.0179)<.00004,"Actual movement shape for stepped deck "+str(u))
 for sx in [-1.,1.]:
  for z in [-.193,.236]:
   var x=sx*.558;var r=phys(Vector3(x,-.018,z),Vector3(x,.021,z));req(not r.is_empty() and absf(r.position.y)<.00003,"Movement root at grounded front/rear foot on each side")
 for Y in [.336,.657,.905]:
  req(phys(Vector3(.037,Y,.259),Vector3(.037,Y,-.241)).is_empty(),"Open transverse real circulation/storage void at "+str(Y))
 ob.position.y=.006;await physics_frame;await physics_frame
 var r=phys(Vector3(.558,-.018,.236),Vector3(.558,.004,.236));req(r.is_empty(),"Known 6mm lifted fixture rejects grade seating");ob.position.y=0
 req(ob.get_node("StaticMovement").get_child_count()==15,"Fifteen static movement proxies, no full backing wall")
 var report={"asset":"C-SHELVING-002 Marin R1","passed":failures.is_empty(),"tests":tests,"failures":failures,"native":Engine.get_version_info().string,"tiers":results,"decoded_base_rgb8":surfbytes,"actual_global_map":false,"gpu":false}
 var cmd=OS.get_cmdline_user_args();if cmd.size():
  var f=FileAccess.open(cmd[0],FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close()
 print("MARIN_NATIVE ",JSON.stringify({"passed":report.passed,"checks":tests.size(),"failures":failures,"data":results,"rgb8":surfbytes}));ob.free();quit(0 if failures.is_empty()else 4)
