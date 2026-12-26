extends SceneTree
var checks: Array = []
var rejected: Array = []
var data: Dictionary = {}
var world: Node3D
func check(n: String, b: bool):
 checks.append({"check":n,"pass":b})
 if not b:rejected.append(n)
func _initialize(): call_deferred("run")
func run():
 world=Node3D.new()
 root.add_child(world)
 var res=load("res://work/map001/assets/04/F-DAMAGED_CARDBOARD-002/r4/production/F-DAMAGED_CARDBOARD-002.tscn") as PackedScene
 check("actual_packed_scene",res!=null)
 if not res:quit(3);return
 var obj:Node3D=res.instantiate()
 world.add_child(obj)
 check("asset_id",obj.get_meta("asset_id")=="F-DAMAGED_CARDBOARD-002")
 check("passive_no_character_collision",obj.find_children("*","CollisionObject3D").size()==0)
 var totals={}
 var bounds={}
 for tier in ["Near","Far"]:
  var bb:AABB
  var count=0
  for k in ["Outer","Inner","Core","Tape"]:
   var mi=obj.get_node(str(tier)+"_"+str(k)) as MeshInstance3D
   var me=mi.mesh as ArrayMesh
   check(str(tier)+"_"+str(k)+"_mesh",me!=null and me.get_surface_count()==1)
   var arr=me.surface_get_arrays(0)
   var nrm:PackedVector3Array=arr[Mesh.ARRAY_NORMAL]
   var vert:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
   var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV]
   var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
   var ok:bool=nrm.size()==vert.size() and uv.size()==vert.size()
   for i in vert.size():
    if not vert[i].is_finite() or not uv[i].is_finite() or not nrm[i].is_finite() or nrm[i].length_squared()<.75:ok=false;break
   check(str(tier)+"_"+str(k)+"_native_UV_normal",ok)
   var m=mi.material_override as StandardMaterial3D
   check(str(tier)+"_"+str(k)+"_original_pbr",m!=null and m.albedo_texture!=null and m.normal_texture!=null and m.roughness_texture!=null and is_zero_approx(m.metallic) and m.normal_enabled)
   check(str(tier)+"_"+str(k)+"_lod_setting",is_equal_approx(mi.visibility_range_end,2.8 if tier=="Near" else 21.0))
   if k=="Outer":bb=me.get_aabb()
   else:bb=bb.merge(me.get_aabb())
   count+=(idx.size() if idx.size()>0 else vert.size())/3
  totals[tier]=count
  bounds[tier]={"min":[bb.position.x,bb.position.y,bb.position.z],"max":[bb.end.x,bb.end.y,bb.end.z]}
  check(str(tier)+"_scale",bb.size.x>.46 and bb.size.x<.66 and bb.size.z>.28 and bb.size.z<.52 and bb.size.y>.22 and bb.size.y<.38)
 check("two_tier_mesh_reduction",totals.Far<totals.Near*.15)
 data["triangles"]=totals;data["bounds_m"]=bounds
 var imgvals={}
 for stock in ["Outer","Inner","PressedInner"]:
  for ch in ["Color","Rough","Normal"]:
   var path="res://work/map001/assets/04/F-DAMAGED_CARDBOARD-002/r4/production/maps/"+stock+"_"+ch+".png"
   var tx=load(path) as Texture2D
   var img=tx.get_image() if tx!=null else null
   var original=Image.new()
   var source_decode=original.load_png_from_buffer(FileAccess.get_file_as_bytes(path))
   var ok=img!=null and source_decode==OK and not img.is_empty() and not original.is_empty()
   var same=false;var mips=0
   if ok:
    mips=img.get_mipmap_count()
    if img.is_compressed():img.decompress()
    img.clear_mipmaps()
    img.convert(Image.FORMAT_RGBA8);original.convert(Image.FORMAT_RGBA8)
    same=(img.get_data()==original.get_data())
   imgvals[stock+"_"+ch]={"exact_base":same,"mip_count":mips,"dimensions":[tx.get_width(),tx.get_height()]}
   check(stock+"_"+ch+"_actual_imported_data",same)
   check(stock+"_"+ch+"_actual_mips",mips>=9)
 data["native_textures"]=imgvals
 var rt=load("res://host/D-SIDEWALK-003.tscn") as PackedScene
 check("exact_receiver_available",rt!=null)
 if rt:
  var floorpiece:Node3D=rt.instantiate()
  world.add_child(floorpiece)
  await physics_frame;await physics_frame
  check("receiver_has_real_mesh_grade",floorpiece.get_node("Near").mesh!=null and floorpiece.get_node("WalkGrade")!=null)
  var ds=world.get_world_3d().direct_space_state
  obj.position=Vector3(.60,.100,-1.53)
  var surveyed=[];var all_good=true
  for iz in [-.119,0.,.119]:
   for ix in [-.179,-.09,0.,.09,.179]:
    var c=obj.position+Vector3(ix,.37,iz)
    var q=PhysicsRayQueryParameters3D.create(c,c-Vector3.UP*.48,1)
    var hit=ds.intersect_ray(q)
    if hit.is_empty() or abs(hit.position.y-.100)>.0002 or hit.normal.dot(Vector3.UP)<.999:all_good=false
    if not hit.is_empty():surveyed.append(float(hit.position.y))
  check("fifteen_independent_pad_grade_rays",all_good and surveyed.size()==15)
  var verts:PackedVector3Array=floorpiece.get_node("Near").mesh.get_faces()
  var real_surface=[]
  for iz in [-.119,0.,.119]:
   for ix in [-.179,-.09,0.,.09,.179]:
    var a=obj.position+Vector3(ix,.2,iz);var b=a-Vector3.UP*.32;var highest=-INF
    for fi in range(0,verts.size(),3):
     var hit=Geometry3D.segment_intersects_triangle(a,b,verts[fi],verts[fi+1],verts[fi+2])
     if hit!=null:highest=maxf(highest,hit.y)
    real_surface.append(highest if is_finite(highest) else -99.0)
  var spread=float(real_surface.max())-float(real_surface.min())
  check("fifteen_actual_visible_paving_top_samples",real_surface.size()==15 and float(real_surface.min())>.0996 and float(real_surface.max())<.1004 and spread<.0004)
  data["native_visible_paving_y_m"]=real_surface
  var out=ds.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(.09,.55,-1.53),Vector3(.09,-.15,-1.53),1))
  check("outside_receiver_no_phantom_carton_floor",out.is_empty())
  var bottom=float(bounds.Near.min[1])
  check("source_bottom_near_actual_grade",abs(obj.position.y+bottom-.1)<.0017)
  check("deliberate_plus10mm_float_rejected",abs(obj.position.y+.01+bottom-.1)>.008)
  data["native_grade_y_m"]=surveyed
 var result={"engine":Engine.get_version_info().string,"checks":checks,"count":checks.size(),"failed":rejected,"data":data,"scope":"Actual detached native headless import and sidewalk grade; no drawn pixels, target GPU, installed map or art score."}
 var f=FileAccess.open("user://carton-native.json",FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")); f.close()
 print("HARROW_NATIVE_RESULT ",JSON.stringify(result))
 quit(0 if rejected.is_empty() else 2)
