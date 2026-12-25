extends SceneTree
const DIR="res://Map001/Props/B-AWNING-001/"
const ID="B-AWNING-001"
var counts=0;var bad=[]
func ck(v:bool,msg:String):counts+=1;if not v:bad.append(msg)
func geom(f:PackedVector3Array)->TriangleMesh:
 var g=f.duplicate();for i in range(g.size()):g[i]*=1000.
 var t=TriangleMesh.new();ck(t.create_from_faces(g),"actual imported BVH");return t
func hit(t:TriangleMesh,a:Vector3,b:Vector3,k:int)->float:
 var info=t.intersect_segment(a,b);return -999. if info.is_empty() else float(info.position[k])
func Y(t:TriangleMesh,x:float,z:float,start:float,end:float)->float:return hit(t,Vector3(x,start,z),Vector3(x,end,z),1)
func Z(t:TriangleMesh,x:float,y:float,start:float,end:float)->float:return hit(t,Vector3(x,y,start),Vector3(x,y,end),2)
func X(t:TriangleMesh,y:float,z:float,start:float,end:float)->float:return hit(t,Vector3(start,y,z),Vector3(end,y,z),0)
func _initialize():call_deferred("verify")
func verify():
 var node=load(DIR+ID+".tscn").instantiate();root.add_child(node);var data={};var channels={}
 ck(node.get_child_count()==2 and node.find_children("*","CollisionShape3D",true,false).size()==0 and node.get_script()==null,"static art no invisible valance, string collision, actuator or gameplay code by default")
 var m=node.get_node("Near").get_active_material(0);ck(m is StandardMaterial3D and m.metallic==1 and m.metallic_texture_channel==0 and m.roughness_texture_channel==0 and m.normal_enabled,"real 4-channel material")
 var txs={"base":m.albedo_texture,"normal":m.normal_texture,"roughness":m.roughness_texture,"metal":m.metallic_texture}
 for role in txs:
  var tx=txs[role];var src=Image.new();var err=src.load_png_from_buffer(FileAccess.get_file_as_bytes(tx.resource_path));var d:Image=tx.get_image();var active=d.get_mipmap_count();var side=ConfigFile.new()
  ck(err==OK and side.load(tx.resource_path+".import")==OK and side.get_value("params","mipmaps/generate",false),"declared explicit original mipped native input "+role)
  ck(d.get_width()==2048 and d.get_height()==2048 and active==11,"true 2048 native texture and 11 mips "+role)
  if d.is_compressed():d.decompress()
  if d.has_mipmaps():d.clear_mipmaps()
  src.convert(Image.FORMAT_RGB8);d.convert(Image.FORMAT_RGB8);var a=src.get_data();var b=d.get_data();ck(a==b and b.size()==12582912,"full decoded RGB base exact "+role)
  channels[role]={"native_mips":active,"source_rgb_equal":a==b,"bytes":a.size()}
  if role=="metal":ck(d.get_pixel(1014,763).r<.004 and d.get_pixel(1963,763).r>.995 and d.get_pixel(1914,763).r<.004,"physical coating and cloth non-metal; exposed fittings correctly assigned")
  if role=="roughness":ck(d.get_pixel(1014,763).r-d.get_pixel(1963,763).r>.17,"separate rough woven and harder bare surface families")
 for l in ["Near","Far"]:
  var child=node.get_node(l);var me:Mesh=child.mesh;var a=me.surface_get_arrays(0);var side=ConfigFile.new();ck(side.load(me.resource_path+".import")==OK and side.get_value("params","generate_lods",true)==false,"no auto decimation of authored fabric tiers "+l)
  ck(child.get_active_material(0)==m and me.get_surface_count()==1 and child.transform==Transform3D.IDENTITY,"one physical material surface per active tier "+l)
  var tri=a[Mesh.ARRAY_INDEX].size()/3;var uv=a[Mesh.ARRAY_TEX_UV];var vv=a[Mesh.ARRAY_VERTEX];var nn=a[Mesh.ARRAY_NORMAL];var tangent=a[Mesh.ARRAY_TANGENT]
  ck(tri==(22620 if l=="Near" else 7808) and vv.size()==uv.size() and vv.size()==nn.size() and tangent.size()==4*vv.size(),"native true triangles, tangents and UV "+l)
  var legal=true;for i in range(vv.size()):legal=legal and vv[i].is_finite() and uv[i].is_finite() and uv[i].x>0.0 and uv[i].x<1.0 and uv[i].y>0 and uv[i].y<1. and nn[i].length_squared()>.97
  ck(legal,"finite metric coords, genuine in-atlas UV and normals "+l)
  var bb=me.get_aabb();ck(abs(bb.size.x-2.4222)<.0002 and abs(bb.size.y-.4841)<.001 and abs(bb.size.z-1.0353)<.001 and abs(bb.position.z)<.0001,"native metric real mounting envelope "+l)
  var t=geom(me.get_faces());var ds=[];var dt=[]
  for x0 in [-1200.,-400.,400.]:
   var row=[];for k in [.22,.48,.76]:
    var z=68+950*k;var left=Y(t,x0+11,z,680.,65.);var right=Y(t,x0+786.,z,680.,65.);var centre=Y(t,x0+398.7,z,680.,65.);var f=(398.7-11.)/(786.-11.);var sag=(left+(right-left)*f)-centre;row.append(sag)
   ds.append(row);dt.append(row[1]);ck(row[0]>5.5 and row[1]>14.0 and row[2]>6.3 and row[1]<32.,"three genuine depth stations for each of three original fabric bays "+str(x0)+l)
  var slot=[];var adj=[];var lap=[];var layers=[]
  for x in [-400.,400.]:
   for y in [64.,95.,120.,143.]:slot.append(Z(t,x,y,1140.,995.));adj.append(Z(t,x+15.,y,1140.,995.))
   var z=518.8;var scan=620.;var yy=[];for k in range(4):
    var h=Y(t,x+1.1,z,scan,70.);yy.append(h);scan=h-.14
   lap.append(yy);layers.append([yy[0]-yy[1],yy[1]-yy[2],yy[2]-yy[3]])
  ck(slot.all(func(k):return k==-999.) and adj.all(func(k):return k>1023 and k<1041.),"air really passes between the three lower canvas drops; anchored neighbor textile blocks "+l)
  ck(layers.all(func(k):return k[0]>1.40 and k[0]<2.40 and k[1]>.13 and k[1]<.92 and k[2]>1.45 and k[2]<2.45),"four ordered imported intersections: actual two 1.8mm thick overlapped webs separated by true yarnspace "+l)
  var brace_open=X(t,326.,390.,1230.,1100.);var brace_material=X(t,370.7,390.,1230.,1100.);var lower_member=X(t,193.3,390.,1230.,1100.)
  ck(brace_open==-999. and ((brace_material>1150 and brace_material<1190) or (lower_member>1150 and lower_member<1190)),"decorative lower bracket is a real open triangle vs its physical rail "+l)
  var fake=BoxMesh.new();fake.size=Vector3(.012,.13,.006);var world=geom(fake.get_faces());var closed=Z(world,0.,0.,50.,-50.)+1030.;var wrong=BoxMesh.new();wrong.size=Vector3(.026,.118,.60);var w=geom(wrong.get_faces());var closedbrace=X(w,0,0,90,-90)+1167
  ck(closed>1031 and closed<1035 and closedbrace>1177 and slot[1]==-999. and brace_open==-999.,"wrong solid valance and filled gusset register where real mesh lets sightline continue "+l)
  # In the failed planar control a linear cloth has zero angular deflection from its chord; the true tier must not match that.
  var plane=QuadMesh.new();plane.size=Vector2(.80,.96);var q=plane.get_faces();var plank=PackedVector3Array();for p in q:plank.append(Vector3(p.x,.335-p.y*.335,p.y))
  var flat=geom(plank);var wrongsag=.5*(Y(flat,-240.,0.,640.,120.)+Y(flat,240.,0.,640.,120.))-Y(flat,0.,0.,640.,120.);ck(abs(wrongsag)<.05 and dt.min()>14.,"new intentionally taut native control has no sag "+l)
  data[l]={"actual_triangles":tri,"native_shell_span_sag_mm":ds,"physical_y_layers_mm":lap,"layer_thickness_and_clearance_mm":layers,"split_valance_clear_and_neighbours_z_mm":[slot,adj],"open_bracket_and_two_members_x_mm":[brace_open,brace_material,lower_member],"wrong_solid_curtain_control_z_mm":closed,"wrong_solid_bracket_x_mm":closedbrace,"wrong_planar_sag_mm":wrongsag}
 ck(node.get_node('Near').visibility_range_end==11. and node.get_node('Far').visibility_range_begin==11. and node.get_node('Far').visibility_range_end==76.,"explicit metre visibility tiers")
 var proxy=load(DIR+ID+'-OptionalUpperProxy.tscn').instantiate();root.add_child(proxy);await physics_frame;await physics_frame;var space=proxy.get_world_3d().direct_space_state;var pb=[]
 for q in [Vector2(-.80,.50),Vector2(.0,.50),Vector2(.80,.50),Vector2(1.255,.50),Vector2(.1,1.09)]:
  var hitq=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x,.8,q.y),Vector3(q.x,.03,q.y),1));pb.append(null if hitq.is_empty() else float(hitq.position.y)*1000.)
 ck(pb[0]!=null and pb[1]!=null and pb[2]!=null and pb[3]==null and pb[4]==null and abs(pb[1]-363.28)<.5,"optional native static coarse overhead shell true Jolt hits and misses; not part of nonblocking visual scene")
 print(JSON.stringify({"asset":ID,"pass":bad.is_empty(),"checks":counts,"failures":bad,"data":data,"textures":channels,"optional_proxy_actual_native_y_mm":pb,"scope":"Actual Godot4.8 headless native scene/physics source test; no real-time rendered view, hardware frame target, functional shop mechanism or full-map session implied."}));proxy.free();node.free();quit(0 if bad.is_empty() else 1)
