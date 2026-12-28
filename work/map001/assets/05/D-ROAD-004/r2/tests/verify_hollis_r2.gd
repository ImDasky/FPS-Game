extends SceneTree
var bad:Array[String]=[]
var checks:=0
func need(ok:bool,s:String)->void:
 checks+=1
 if not ok:bad.append(s)
func _initialize():call_deferred("run")
func grade(x:float,z:float)->Dictionary:
 return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.25,z),Vector3(x,-.15,z),1))
func top_hit(x:float,t:float,mes:MeshInstance3D)->Dictionary:
 # Query actual render triangles, not a collider or a serialized source answer. Keep only X/-Z projections of non-degenerate triangles.
 var arr=mes.mesh.surface_get_arrays(0);var p:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
 var hits:Array[float]=[];var q=Vector2(x,t)
 for k in range(0,idx.size(),3):
  var a=p[idx[k]];var b=p[idx[k+1]];var c=p[idx[k+2]]
  if x<minf(a.x,minf(b.x,c.x))-.000001 or x>maxf(a.x,maxf(b.x,c.x))+.000001 or -t<minf(a.z,minf(b.z,c.z))-.000001 or -t>maxf(a.z,maxf(b.z,c.z))+.000001:continue
  var av=Vector2(a.x,-a.z);var ab=Vector2(b.x-a.x,-b.z+a.z);var ac=Vector2(c.x-a.x,-c.z+a.z);var dd=ab.cross(ac)
  if absf(dd)<1e-10:continue
  var w=(q-av).cross(ac)/dd;var r=ab.cross(q-av)/dd
  if w>=-.0001 and r>=-.0001 and w+r<=1.0001:hits.append(a.y+w*(b.y-a.y)+r*(c.y-a.y))
 return {"count":hits.size(),"y":hits.max()if hits.size()else -100.}
func curved_samples(tier:String,name:String,role:MeshInstance3D)->Dictionary:
 var a=role.mesh.surface_get_arrays(0);var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var cx=4.79 if name=="Rect"else 6.02;var ct=2.05 if name=="Rect"else 1.65;var ys=[]
 var halfw=.265 if name=="Rect"else .195;var halfd=.39 if name=="Rect"else .205
 for v in p:
  if absf(v.x-cx)<halfw and absf(-v.z-ct)<halfd:ys.append(v.y)
 var avg=0.;for y in ys:avg+=y
 avg/=maxi(1,ys.size());var sd=0.;for y in ys:sd+=(y-avg)*(y-avg)
 sd=sqrt(sd/maxi(1,ys.size()))
 need(ys.size()>300 and sd>.00065 and ys.max()-ys.min()>.004,tier+" "+name+" real tread relief survives clay")
 var contra:Array=a.duplicate(true)
 var vertices:PackedVector3Array=contra[Mesh.ARRAY_VERTEX].duplicate()
 for i in range(vertices.size()):var v=vertices[i];v.y=-.00050;vertices.set(i,v)
 contra[Mesh.ARRAY_VERTEX]=vertices
 var flat_mesh=ArrayMesh.new()
 flat_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,contra)
 var ctrl:PackedVector3Array=flat_mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
 var flo=1.;var fhi=-1.
 for v in ctrl:flo=minf(flo,v.y);fhi=maxf(fhi,v.y)
 var flat_range=fhi-flo
 need(ctrl.size()==p.size() and flat_range<.0001 and not (flat_range>.004),tier+" "+name+" actual intentionally flattened control ArrayMesh fails relief")
 return {"interior_vertices":ys.size(),"min_mm":ys.min()*1000,"max_mm":ys.max()*1000,"std_mm":sd*1000.,"flattened_range_mm":flat_range*1000.}
func run():
 var project=load("res://hollis_r2/PF_Map001_Hollis_Street_Proof_R2.tscn")
 if not project:push_error("missing native proof scene");quit(2);return
 var fx=project.instantiate();root.add_child(fx);await physics_frame;await physics_frame
 var road=fx.get_node("Hollis");need(road.get_node("EntrySnap").position==Vector3(4,0,0) and road.get_node("ExitSnap").position==Vector3(4,0,-4),"4m original native lane snaps")
 var old=load("res://hollis/PF_URB_Hollis_Utility_Road_4m.tscn").instantiate()
 old.position=Vector3(24,0,0);root.add_child(old);await physics_frame
 var paired_surface_checks=0
 var result={};var counts={};var ring_sample_count=0
 for tier in ["Near","Far"]:
  var roles={};var oldroles={};var tri=0
  for om in old.mesh_nodes(old.get_node(tier)):oldroles[String(om.name)]=om
  for mm in road.mesh_nodes(road.get_node(tier)):
   var key=String(mm.name);roles[key]=mm;var a=mm.mesh.surface_get_arrays(0);var n=a[Mesh.ARRAY_VERTEX].size();tri+=int(a[Mesh.ARRAY_INDEX].size()/3)
   need(mm.mesh.get_surface_count()==1 and n>0 and a[Mesh.ARRAY_NORMAL].size()==n and a[Mesh.ARRAY_TANGENT].size()==n*4 and a[Mesh.ARRAY_TEX_UV].size()==n and a[Mesh.ARRAY_TEX_UV2].size()==n,tier+" "+key+" tangents normals UV/UV2")
   var opt=mm.get_surface_override_material(0)
   if key.ends_with("Receiver") or key.ends_with("EdgeAndUnder"):
    need(opt is ShaderMaterial and opt.get_shader_parameter("molding_normal").get_size()==Vector2(2048,2048) and not opt.get_shader_parameter("use_local_crest") and opt.get_shader_parameter("accessible_contact")==0.,tier+" "+key+" native protected cast iron, not R1 zinc or a single color")
   else:need(opt is StandardMaterial3D and opt.normal_enabled,tier+" "+key+" registered road/sheet material")
   if key=="ExistingRoad" or key=="ExistingAsphaltMicrodetail" or key.ends_with("Tread"):
    var oldarr=oldroles[key].mesh.surface_get_arrays(0)
    if oldarr[Mesh.ARRAY_VERTEX]==a[Mesh.ARRAY_VERTEX] and oldarr[Mesh.ARRAY_INDEX]==a[Mesh.ARRAY_INDEX] and oldarr[Mesh.ARRAY_TEX_UV]==a[Mesh.ARRAY_TEX_UV]:paired_surface_checks+=1
    else:need(false,tier+" "+key+" unrelated original changed unexpectedly")
   need((mm.visibility_range_end==20 if tier=="Near" else mm.visibility_range_begin==20) and mm.custom_aabb==AABB(Vector3(0,-.04,-4),Vector3(8,.055,4)),tier+" "+key+" common 20m LOD origin")
  need(roles.size()==(9 if tier=="Near"else 8) and tri==(65912 if tier=="Near"else 15074),tier+" exact actual imported triangles");counts[tier]=tri
  for name in ["Rect","Square"]:
   var cx=4.79 if name=="Rect"else 6.02;var ct=2.05 if name=="Rect"else 1.65;var w=.62 if name=="Rect"else .48;var d=.90 if name=="Rect"else .50
   var mt=roles[name+"Tread"].get_surface_override_material(0) as StandardMaterial3D
   need(mt.albedo_texture.get_size()==Vector2(1024,1024) and mt.metallic_texture==mt.roughness_texture and mt.roughness_texture==mt.ao_texture and mt.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and mt.metallic_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_BLUE and mt.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED,tier+" "+name+" original packed ARM channels correctly mapped")
   result[tier+name]=curved_samples(tier,name,roles[name+"Tread"])
   need(top_hit(cx,ct,roles["ExistingRoad"]).count==0 and top_hit(cx,ct,roles["RepairBed"]).count==0,tier+" "+name+" actual aperture no underlying asphalt")
   need(top_hit(cx,ct,roles[name+"Tread"]).count>0 and top_hit(cx,ct,roles[name+"Receiver"]).count==0,tier+" "+name+" distinct inset panel and open original receiver")
   var hits=0
   for j in range(7):
    var t=ct+(j-3)*d*.075;var chan=top_hit(cx+w/2+.0025,t,roles[name+"Receiver"]);var rim=top_hit(cx+w/2+.013,t,roles[name+"Receiver"]);var bed=top_hit(cx+w/2+.058,t,roles["RepairBed"])
    if chan.count>0 and absf(chan.y+.017)<.0002 and rim.count>0 and absf(rim.y-.0004)<.00015 and bed.count>0 and top_hit(cx+w/2+.0025,t,roles[name+"Tread"]).count==0:hits+=1
   need(hits==7,tier+" "+name+" physical 17.4mm channel under raking light");ring_sample_count+=hits
   var oldring=top_hit(cx+w/2+.035,ct+.0021,oldroles[name+"Receiver"])
   var newring=top_hit(cx+w/2+.035,ct+.0021,roles[name+"Receiver"])
   var newfill=top_hit(cx+w/2+.035,ct+.0021,roles["RepairBed"])
   var innerdip=top_hit(cx+w/2+.0205,ct+.0021,roles[name+"Receiver"])
   need(oldring.count>0 and newring.count==0 and newfill.count>0 and innerdip.count>0 and absf(innerdip.y+.00245)<.00015,tier+" "+name+" registered broad old face actually replaced with sloping patch tie and lower cast-land groove")
   var rimtop=top_hit(cx+w/2+.013,ct+.0011,roles[name+"Receiver"]);var misplaced=top_hit(cx+w/2+.013+.09,ct+.0011,roles[name+"Receiver"]);need(rimtop.count>0 and misplaced.count==0,tier+" "+name+" intentionally displaced receiver misses shoulder")
 need(paired_surface_checks==7,"7 non-target full imported vertex/triangle/UV arrays byte-equivalent to original")
 var grades=0
 for x in [-1.70,-.14,.04,1.85,4.79,6.02,7.96,8.10,9.6]:
  for z in [3.65,.001,-.001,-1.65,-2.05,-3.999,-4.001,-7.85]:
   var h=grade(x,z);var g=.1 if x<0 or x>8 else 0.
   if not h.is_empty() and absf(h.position.y-g)<.001:grades+=1
 need(grades==72,"72 roadway and adjoining sidewalk grade hits, including both seams")
 var capsule=CharacterBody3D.new();capsule.collision_layer=0;capsule.collision_mask=1;var cs=CollisionShape3D.new();var sh=CapsuleShape3D.new();sh.radius=.30;sh.height=1.70;cs.shape=sh;capsule.add_child(cs);root.add_child(capsule);var walks=[]
 for path in [[Vector3(4.79,.851,1.6),Vector3(0,0,-2),230],[Vector3(6.02,.851,-6),Vector3(0,0,2),230],[Vector3(1,.851,-1.9),Vector3(2,0,0),177]]:
  capsule.position=path[0];await physics_frame;var grounded=0;var walls=0;var start=capsule.position
  for i in range(path[2]):
   await physics_frame;capsule.velocity=path[1]+Vector3(0,-2,0);capsule.move_and_slide()
   if capsule.is_on_floor():grounded+=1
   if capsule.is_on_wall():walls+=1
  var distance=capsule.position.distance_to(start);need(grounded>=path[2]-2 and walls==0 and distance>=path[2]*(1./60.)*1.93,"native character crosses visibly inset utility repair unchanged grade")
  walks.append({"ticks":path[2],"grounded":grounded,"walls":walls,"distance_m":distance})
 print(JSON.stringify({"asset":"D-ROAD-004 Hollis R2","check_count":checks,"passed":checks-bad.size(),"failures":bad,"original_and_candidate_triangles":counts,"unchanged_native_complete_surfaces":paired_surface_checks,"actual_imported_tread_measurements":result,"two_tier_channel_station_hits":ring_sample_count,"joined_grade_hits":grades,"actual_character_walks":walks,"scope":"real Godot 4.8 headless detached 12m street; baseline crossing, visible triangle thickness and registered LOD/PBR verified, not native GPU art or full-match performance"}));quit(0 if bad.is_empty()else 1)
