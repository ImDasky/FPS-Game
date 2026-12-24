extends SceneTree
const P="res://Map001/Props/C-BOOK_MAGAZINE-001/C-BOOK_MAGAZINE-001.tscn"
var tests=0
var errors=[]
func ck(condition:bool,label:String):tests+=1;if not condition:errors.append(label)
func geom(f:PackedVector3Array,shift:=Vector3.ZERO)->TriangleMesh:
 var g=f.duplicate()
 for i in range(g.size()):g[i]=g[i]*1000.+shift
 var tr=TriangleMesh.new();ck(tr.create_from_faces(g),"real Godot triangle decode")
 return tr
func single(tr:TriangleMesh,start:Vector3,stop:Vector3,axis:int)->float:
 var h=tr.intersect_segment(start,stop)
 return -999.0 if h.is_empty() else float(h.position[axis])
func vy(tr:TriangleMesh,x:float,z:float,start:float,stop:float)->float:return single(tr,Vector3(x,start,z),Vector3(x,stop,z),1)
func vz(tr:TriangleMesh,x:float,y:float,start:float,stop:float)->float:return single(tr,Vector3(x,y,start),Vector3(x,y,stop),2)
func vx(tr:TriangleMesh,y:float,z:float,start:float,stop:float)->float:return single(tr,Vector3(start,y,z),Vector3(stop,y,z),0)
func _initialize():call_deferred("run")
func run():
 var pack=load(P);ck(pack is PackedScene,"native register scene loads")
 var book=pack.instantiate();root.add_child(book);var meta={};var cooked={}
 ck(book.get_child_count()==2 and book.find_children("*","CollisionShape3D").size()==0 and book.get_script()==null,"decor only, no collision/collectible/game state")
 var m=book.get_node("Near").get_active_material(0)
 ck(m is StandardMaterial3D and m.normal_enabled and m.metallic==0 and m.roughness==1 and m.roughness_texture_channel==0,"original dielectric cloth/paper principled material")
 var textures={"base":m.albedo_texture,"normal":m.normal_texture,"roughness":m.roughness_texture}
 for role in textures:
  var tx=textures[role];var raw=Image.new();var valid=raw.load_png_from_buffer(FileAccess.get_file_as_bytes(tx.resource_path))
  var imp=ConfigFile.new();ck(imp.load(tx.resource_path+".import")==OK and imp.get_value("params","mipmaps/generate",false),"pinned mipped source sidecar "+role)
  var native:Image=tx.get_image();var nlevels=native.get_mipmap_count();ck(valid==OK and nlevels>=10 and native.get_width()==1536 and native.get_height()==1024,"actual native base size and mips "+role)
  if native.is_compressed():native.decompress()
  if native.has_mipmaps():native.clear_mipmaps()
  raw.convert(Image.FORMAT_RGB8);native.convert(Image.FORMAT_RGB8)
  var s=raw.get_data();var d=native.get_data();ck(s.size()==1536*1024*3 and s==d,"all actual native RGB base texels match production source "+role)
  cooked[role]={"byte_count":s.size(),"native_base_rgb_matches":s==d,"native_additional_mips":nlevels}
 for l in ["Near","Far"]:
  var ni=book.get_node(l);var meshes=ni.mesh;var arrays=meshes.surface_get_arrays(0)
  var imp=ConfigFile.new();ck(imp.load(meshes.resource_path+".import")==OK and imp.get_value("params","generate_lods",true)==false,"only authored explicit geometry levels "+l)
  ck(meshes.get_surface_count()==1 and ni.get_active_material(0)==m and ni.transform==Transform3D.IDENTITY,"one shared draw surface, identity import "+l)
  var vv=arrays[Mesh.ARRAY_VERTEX];var nn=arrays[Mesh.ARRAY_NORMAL];var tt=arrays[Mesh.ARRAY_TANGENT];var uv=arrays[Mesh.ARRAY_TEX_UV]
  ck(vv.size()==nn.size() and vv.size()==uv.size() and tt.size()==vv.size()*4,"actual POS/N/UV/T per vertex "+l)
  var triangles=arrays[Mesh.ARRAY_INDEX].size()/3;ck(triangles==(8680 if l=="Near" else 3948),"true authored tier triangle inventory "+l)
  var b=meshes.get_aabb();ck(abs(b.size.x-.15043)<.00001 and abs(b.size.z-.23410)<.00002 and abs(b.position.y)<.000002 and abs(b.size.y-.027663)<.00001,"real metric cover/tape/height "+l)
  var tr=geom(meshes.get_faces());var hollow=[];for x in [-72.8,-71.85,-71.0]:hollow.append(vz(tr,x,13.55,-140.,140.))
  var near_spine=vz(tr,-75.04,13.55,-140.,140.);var paper=vz(tr,-32.2,11.01,-140.,140.)
  ck(hollow.all(func(a):return a==-999.),"three unobstructed longitudinal sightlines through a real bookcloth bore "+l)
  ck(near_spine< -103 and near_spine> -106 and paper< -100.1 and paper> -101.6,"neighboring shell and printed signatures actually stop rays "+l)
  var fd=[];for y in [4.05,13.29,22.84]:fd.append(vx(tr,y,2.71,92.,0.))
  ck(fd[0]>fd[1]+1.1 and fd[2]>fd[1]+1.15 and fd[1]>68 and fd[1]<70.1,"concave rounded fore-edge in 3D "+l)
  var gn=[];for x in [-65.3,-59.57,-54.6]:gn.append(vy(tr,x,4.2,48.,0.))
  ck((gn[0]+gn[2])*.5-gn[1]>.92 and gn[1]>25.8 and gn[1]<26.7,"real binder hinge is set below two neighboring cloth surfaces "+l)
  var feet=[];for p in [Vector2(-23,-16),Vector2(-23,56),Vector2(32,-16),Vector2(32,56)]:feet.append(vy(tr,p.x,p.y,-7.,2.))
  ck(feet.all(func(a):return abs(a)<.0008),"lower board sits on actual plane at multiple corners "+l)
  var tail=[];for x in [23.75,26.65,29.55]:tail.append(vy(tr,x,-127.15,8.,-1.))
  var bend=vy(tr,25.8,-114.2,23.,-2.);var outside=vy(tr,13.8,-114.2,23.,-2.)
  ck(tail[0]>.07 and tail[0]<.80 and tail[1]==-999. and tail[2]>.07 and tail[2]<.90,"both thin tape wings and true V-notch survive at rest "+l)
  ck(bend>4.0 and bend<7 and outside==-999.,"flexible ribbon arches off the surface, outside stays empty "+l)
  var wrong=BoxMesh.new();wrong.size=Vector3(.0087,.0187,.2098)
  var blocked=geom(wrong.get_faces(),Vector3(-71,13.5,0.4))
  var bad=vz(blocked,-71.85,13.55,-140.,140.)
  ck(bad> -106 and bad< -103 and hollow[1]==-999.,"intentionally filled spine physically rejects hollow check "+l)
  var lifted=geom(meshes.get_faces(),Vector3(0,3,0));var float_gap=vy(lifted,32,56,-7.,6.)
  ck(abs(float_gap-3)<.002 and abs(feet[3])<.0008,"intentional 3mm floating book rejected "+l)
  meta[l]={"triangles":triangles,"vertices":vv.size(),"hollow_longitudinal_z_mm":hollow,"neighbor_shell_and_paper_z_mm":[near_spine,paper],"fore_edge_x_mm":fd,"hinge_y_mm":gn,"board_feet_y_mm":feet,"wings_notch_y_mm":tail,"tape_bend_and_empty_y_mm":[bend,outside],"wrong_solid_spine_z_mm":bad,"wrong_floating_board_y_mm":float_gap}
 ck(book.get_node("Near").visibility_range_end==3.5 and book.get_node("Far").visibility_range_begin==3.5 and book.get_node("Far").visibility_range_end==21.,"explicit near/far support")
 print(JSON.stringify({"asset":"C-BOOK_MAGAZINE-001","checks":tests,"pass":errors.is_empty(),"errors":errors,"three_decoded_base_levels":cooked,"geometry_mm":meta,"scope":"Actual Godot 4.8 headless native import, not native graphical pixels, representative map, or target device."}))
 book.free();quit(0 if errors.is_empty() else 1)
