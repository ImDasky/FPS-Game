extends SceneTree
const A="res://Map001/Props/C-TABLE-004/"
const ROLES=["tray","frame","zinc","rubber"]
var checks:Array[String]=[]
var fail:Array[String]=[]
var details={}
func req(ok:bool,s:String):
 checks.append(s)
 if not ok:fail.append(s)
func shape(mesh:Mesh)->TriangleMesh:
 var q=TriangleMesh.new();q.create_from_faces(mesh.get_faces());return q
func radial_hits(tm:TriangleMesh,ang:float,y:float)->Array[float]:
 var dir=Vector3(cos(ang),0,sin(ang))
 var start=Vector3(0,y,0)+dir*.230
 var end=Vector3(0,y,0)+dir*.267
 var hits:Array[float]=[]
 for _n in range(8):
  var q=tm.intersect_segment(start,end)
  if q.is_empty():break
  var hit:Vector3=q.position;hits.append(Vector2(hit.x,hit.z).length()*1000.)
  start=hit+dir*.000055
 return hits
func shot(a:Vector3,b:Vector3,d:PhysicsDirectSpaceState3D)->Dictionary:
 var ray=PhysicsRayQueryParameters3D.create(a,b,1);ray.hit_back_faces=true;return d.intersect_ray(ray)
func _initialize():call_deferred("test")
func test():
 var pk=load(A+"PF_TressaCompactTable_R2.tscn");if not pk:quit(8);return
 var ob=pk.instantiate();get_root().add_child(ob)
 for f in range(3):await physics_frame
 var base_shader:Shader=load(A+"MAT_Tressa_R2_Finishes.gdshader")
 req(base_shader!=null,"actual shared shader resource")
 var rows={}
 for j in range(ROLES.size()):
  var role:String=ROLES[j];var nm=A+"MAT_Tressa_R2_"+role+".tres";var mat=load(nm) as ShaderMaterial
  req(mat!=null and mat.shader==base_shader and int(mat.get_shader_parameter('role_row'))==j,"original correct physical role: "+role)
  req(abs(float(mat.get_shader_parameter("metal_fraction"))-(.83 if role=="zinc" else 0.))<.001,"coating/civilian metal material: "+role)
  for pp in ['base','rgh','nrm']:
   var tex:Texture2D=mat.get_shader_parameter(pp)
   req(tex!=null and tex.get_width()==512 and tex.get_height()==2048 and tex.resource_path.begins_with(A+"textures/Tressa_FinishRoles_"),"actual local image "+role+"/"+pp)
  var l0=ob.get_node("Near_"+role) as MeshInstance3D;var l1=ob.get_node("Far_"+role) as MeshInstance3D
  req(l0.material_override==mat and l1.material_override==mat,"two same role native bindings "+role)
  req(l0.visibility_range_end==l1.visibility_range_begin and l1.visibility_range_end==35.,"matched distance tiers "+role)
 for pp in ['base','rgh','nrm']:
  var mat=load(A+'MAT_Tressa_R2_tray.tres') as ShaderMaterial;var im:Image=mat.get_shader_parameter(pp).get_image();var raw:Image=Image.load_from_file(mat.get_shader_parameter(pp).resource_path)
  var levels=im.get_mipmap_count();var before=raw.get_format();if im.is_compressed():im.decompress()
  var cut=im.get_region(Rect2i(0,0,im.get_width(),im.get_height()));cut.convert(before)
  rows[pp]={'width':im.get_width(),'height':im.get_height(),'mip_levels':levels,'raw_format':before,'level0_identical':cut.get_data()==raw.get_data()}
  req(levels>=6 and rows[pp]['level0_identical'],"actual lower-resolution mips + level0 bytes intact "+pp)
 details['original_texture_rows']=rows
 for level in ['Near','Far']:
  var tri=0;var role_counts={}
  for role in ROLES:
   var m=(ob.get_node(level+"_"+role) as MeshInstance3D).mesh as ArrayMesh
   req(m!=null and m.get_surface_count()==1 and m.resource_path.ends_with(".obj"),"native role mesh "+level+"/"+role)
   var aa=m.surface_get_arrays(0);var vv:PackedVector3Array=aa[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=aa[Mesh.ARRAY_NORMAL];var tt:PackedVector2Array=aa[Mesh.ARRAY_TEX_UV]
   req(vv.size()>20 and vv.size()==nn.size() and tt.size()==vv.size(),"native UVs and normals "+level+"/"+role)
   var count=m.get_faces().size()/3;tri+=count;role_counts[role]=count
  req(tri==(30248 if level=="Near" else 8700),"full native triangle total "+level)
  var tray=shape(ob.get_node(level+"_tray").mesh);var lo=10.;var hi=0.;var n=0;var no_return=0
  for i in range(37):
   var a=(i+.443)*TAU/37.
   var full=radial_hits(tray,a,.49622);var stem=radial_hits(tray,a,.50065)
   if full.size()==4:
    var void_width=full[2]-full[1];lo=minf(lo,void_width);hi=maxf(hi,void_width);n+=1
   if stem.size()==2:no_return+=1
  req(n==37 and lo>2.55 and hi<2.85,"true four physical hem crossings "+level)
  req(no_return==37,"cut return ends below upper skirt "+level)
  details[level]={'triangles':tri,'role_counts':role_counts,'actual_hem_sites':n,'other_height_two_crossings':no_return,'hem_void_mm':[lo,hi]}
 var d=ob.get_world_3d().direct_space_state
 var seat=shot(Vector3(0,.77,0),Vector3(0,.30,0),d);req(not seat.is_empty() and abs(seat.position.y-.5052)<.001,"actual top cylinder hit")
 req(shot(Vector3(.225,.62,.225),Vector3(.225,.44,.225),d).is_empty(),"outside round top does not become solid box corner")
 req(shot(Vector3(-.075,.24,0),Vector3(.075,.24,0),d).is_empty(),"open space between tripod legs remains open")
 req(shot(Vector3(0,.24,-.075),Vector3(0,.24,.075),d).is_empty(),"orthogonal clear under-table test")
 var ys=[]
 for i in range(3):
  var ang=.18+i*TAU/3.;var x=.217*cos(ang)-.013*sin(ang);var z=.217*sin(ang)+.013*cos(ang);var q=shot(Vector3(x,-.025,z),Vector3(x,.040,z),d)
  req(not q.is_empty() and abs(q.position.y)<.0007,"actual physics sole reaches supporting grade "+str(i+1));ys.append(q.position.y if not q.is_empty() else 99)
 details['actual_foot_y_m']=ys;details['actual_top_y_m']=seat.get('position',Vector3.ZERO).y
 var output={'asset':'C-TABLE-004 Tressa R2.1 new-source recovery, same inventory ID','passed':fail.is_empty(),'checks':checks,'failures':fail,'details':details,'engine':Engine.get_version_info().string,'target_gpu':false,'native_graphics':false,'scope':'Actual Godot 4.8 resource import, UVs/normals/LOD, original image data, triangle rays and native physics. No game/GPU/benchmarked FPS or whole-asset approval.'}
 var args=OS.get_cmdline_user_args();if args.size()>0:
  var fi=FileAccess.open(args[0],FileAccess.WRITE);fi.store_string(JSON.stringify(output,"  ")+"\n");fi.close()
 print('TRESSA_RECOVERY ',JSON.stringify({'pass':output.passed,'checks':checks.size(),'fail':fail,'tiers':details}));ob.free();quit(0 if fail.is_empty() else 4)
