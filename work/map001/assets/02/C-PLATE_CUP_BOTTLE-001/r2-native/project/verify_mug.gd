extends SceneTree
const PREFAB="res://Map001/Props/C-PLATE_CUP_BOTTLE-001/C-PLATE_CUP_BOTTLE-001.tscn"
var errors=[];var checks=0
func ok(b:bool,s:String):checks+=1;if not b:errors.append(s)
func _initialize():call_deferred("run")
var participants=[]
func model_proxy(vertices:PackedVector3Array,at:Vector3):
 # Native reference triangle API has an epsilon; convert metres to millimetres for probes only.
 # Same actual imported points and transforms, no adjusted shell, no delivered collider.
 var mm=vertices.duplicate()
 for i in range(mm.size()):mm[i]=mm[i]*1000.
 var tri=TriangleMesh.new()
 ok(tri.create_from_faces(mm),"actual closed mesh BVH constructed")
 var id=participants.size();participants.append([id,tri,at])
 return id
func ray(a:Vector3,b:Vector3)->Dictionary:
 var answer={};var nearest=INF
 for fixture in participants:
  var h=fixture[1].intersect_segment((a-fixture[2])*1000.,(b-fixture[2])*1000.)
  if h.is_empty():continue
  var pos=(h.position as Vector3)/1000.+fixture[2]
  if pos.distance_to(a)<nearest:
   nearest=pos.distance_to(a);answer={"collider":fixture[0],"position":pos}
 return answer
func run():
 var source:PackedScene=load(PREFAB)
 ok(source!=null,"prefab loads")
 var mug=source.instantiate();root.add_child(mug)
 ok(mug.find_children("*","CollisionObject3D").is_empty(),"no accidental game collision for small inert dressing")
 var measure={};var positive=[];var held=[]
 for lodid in range(2):
  var lod=["Near","Far"][lodid];var node=mug.get_node(lod);var mesh=node.mesh
  ok(mesh!=null and mesh.get_surface_count()==1,"one imported native surface "+lod)
  var a=mesh.surface_get_arrays(0);var vi=a[Mesh.ARRAY_VERTEX];var norm=a[Mesh.ARRAY_NORMAL];var tang=a[Mesh.ARRAY_TANGENT];var uv=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX]
  ok(vi.size()>0 and vi.size()==norm.size() and vi.size()==uv.size() and tang.size()==4*vi.size(),"decoded native position/UV/normal/tangent "+lod)
  ok(ix.size()/3==[7328,1952][lodid],"actual triangle count "+lod)
  var bb=mesh.get_aabb()
  ok(abs(bb.position.y)<.00001 and abs(bb.size.y-.08615)<.0001 and abs(bb.size.x-.113672)<.0001 and abs(bb.size.z-.081792)<.0001,"physical size/foot datum "+lod)
  var mat=node.get_active_material(0)
  ok(mat!=null and mat==mug.get_node("Near").get_active_material(0) and mat.normal_enabled and mat.albedo_texture.get_size()==Vector2(1024,512) and mat.normal_texture.get_size()==Vector2(1024,512) and mat.roughness_texture.get_size()==Vector2(1024,512) and mat.metallic==0,"single actual ceramic PBR suite "+lod)
  for tx in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture]:
   var config=ConfigFile.new();ok(config.load(tx.resource_path+".import")==OK and config.get_value("params","mipmaps/generate",false),"actual mipmapped import "+tx.resource_path)
  var x=.20*lodid;var testmesh=mesh.get_faces()
  var cp=model_proxy(testmesh,Vector3(x,0,0));positive.append(cp)
  var bad=model_proxy(testmesh,Vector3(x,0.004,.22));held.append(bad)
  measure[lod]={"native_triangle_count":ix.size()/3,"native_verts":vi.size(),"size_m":str(bb.size),"foot_base_y_m":bb.position.y}
 # Deliberately replace real openings in a third, isolated fixture; existing delivered mesh never touched.
 var bad_center=CylinderMesh.new();bad_center.top_radius=.035;bad_center.bottom_radius=.035;bad_center.height=.001
 var bad_top=model_proxy(bad_center.get_faces(),Vector3(.45,.0835,0))
 var aperture_bad=BoxMesh.new();aperture_bad.size=Vector3(.03,.026,.004)
 var bad_handle=model_proxy(aperture_bad.get_faces(),Vector3(.45+.052,.045,0))
 await physics_frame;await physics_frame
 for lodid in range(2):
  var lod=["Near","Far"][lodid];var x=.20*lodid;var expected=positive[lodid]
  var h=ray(Vector3(x+.0017,.12,.0019),Vector3(x+.0017,-.003,.0019))
  ok(h.get("collider")==expected and abs(h.position.y-.00755)<.00016,"open cup hits actual inner floor not rim "+lod)
  var seated=ray(Vector3(x+.0272,-.006,0),Vector3(x+.0272,.004,0))
  ok(seated.get("collider")==expected and abs(seated.position.y)<.00008,"actual foot ring seated "+lod)
  var underside=ray(Vector3(x,-.004,0),Vector3(x,.005,0))
  ok(underside.get("collider")==expected and underside.position.y>.0028 and underside.position.y<.0033,"recessed underside: centre does not float whole mug "+lod)
  var open_hits=0
  for local in [Vector2(.049,.041),Vector2(.053,.049),Vector2(.056,.052),Vector2(.052,.057)]:
   var gap=ray(Vector3(x+local.x,local.y,-.045),Vector3(x+local.x,local.y,.045))
   if gap.is_empty():open_hits+=1
  ok(open_hits==4,"through both sides of actual handle opening "+lod)
  var farbody=ray(Vector3(x+.086,.048,0),Vector3(x+.044,.048,0));ok(farbody.get("collider")==expected and farbody.position.x-x>.06,"solid outer loop not an invisible hole "+lod)
  var raised=ray(Vector3(x+.0272,-.005,.22),Vector3(x+.0272,.009,.22))
  ok(raised.get("collider")==held[lodid] and abs(raised.position.y-.004)<.00008,"+4mm floating control "+lod)
  measure[lod]["cavity_floor_m"]=h.get("position",Vector3.INF).y
  measure[lod]["through_handle_rays"]=open_hits
  measure[lod]["centre_underside_m"]=underside.get("position",Vector3.INF).y
  measure[lod]["lifted_foot_m"]=raised.get("position",Vector3.INF).y
  measure[lod]["outer_loop_x_m"]=farbody.get("position",Vector3.INF).x-x
 var wrongtop=ray(Vector3(.45,.12,0),Vector3(.45,0,0))
 ok(wrongtop.get("collider")==bad_top and wrongtop.position.y>.083 and abs(wrongtop.position.y-.00755)>.07,"capped cavity negative rejected")
 var wronghole=ray(Vector3(.502,.045,-.04),Vector3(.502,.045,.04))
 ok(wronghole.get("collider")==bad_handle,"solid fake handle negative rejected")
 ok(mug.get_node("Near").visibility_range_end==2.25 and mug.get_node("Far").visibility_range_begin==2.25 and mug.get_node("Far").visibility_range_end==18.,"LOD pair/cull")
 print(JSON.stringify({"pass":errors.is_empty(),"checks":checks,"errors":errors,"meshes":measure,"intent":"Detached imported visual ArrayMesh measured with uniformly mm-normalized TriangleMesh surface witnesses, not live physics interaction. Shipped asset intentionally has no collision. Not a game/GPU/performance pass."}))
 participants.clear()
 mug.free();quit(0 if errors.is_empty() else 1)
