extends SceneTree
func tris(p:Node3D,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for m:MeshInstance3D in p.find_children("*","MeshInstance3D",true,false):
  if m.mesh==null:continue
  var path=str(p.get_path_to(m))
  # Original directly authored Near/Far and inherited native pieces. Match visible source tier.
  var lower=path.to_lower()
  if tier=="Near" and (lower.contains("/far/") or lower.begins_with("far/") or lower.contains("lod1")):continue
  if tier=="Far" and (lower.contains("/near/") or lower.begins_with("near/") or lower.contains("lod0")):continue
  if tier=="Near" and m.visibility_range_begin>0.0:continue
  if tier=="Far" and m.visibility_range_end>0.0:continue
  for v in m.mesh.get_faces():out.append(m.to_global(v))
 return out
func planar(v:PackedVector3Array,p:Vector2,axis:int)->Array[float]:
 var out:Array[float]=[];var i=1 if axis==0 else 0;var j=1 if axis==2 else 2
 for k in range(0,v.size(),3):
  var a=Vector2(v[k][i],v[k][j]);var b=Vector2(v[k+1][i],v[k+1][j]);var c=Vector2(v[k+2][i],v[k+2][j]);var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(b-a).cross(p-a)/d
  if s>=-.000001 and t>=-.000001 and s+t<=1.000001:out.append(v[k][axis]+s*(v[k+1][axis]-v[k][axis])+t*(v[k+2][axis]-v[k][axis]))
 return out
var passes=0
var fails:Array=[]
var room:Node3D
func ck(ok:bool,label:String)->void:
 if ok:passes+=1
 else:fails.append(label)
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func pt(v:Vector3)->String:return "%d,%d,%d"%[roundi(v.x*1000000.0),roundi(v.y*1000000.0),roundi(v.z*1000000.0)]
func edge(a:Vector3,b:Vector3)->String:
 var x=pt(a);var y=pt(b);return x+"|"+y if x<y else y+"|"+x
func test_mesh(p:Node3D,tier:String,n:float)->Dictionary:
 var m:MeshInstance3D=p.get_node(tier+"/Plaster");var a=m.mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var no:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var t:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var mat=m.mesh.surface_get_material(0);var label=str(p.name)+tier
 ck(mat.resource_path=="res://MAT_URB_Plaster_Painted_001.tres" and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,label+" exact original plaster source material")
 ck(v.size()==no.size() and v.size()==uv.size() and t.size()==v.size()*4 and ix.size()==int(p.actual_records[tier].triangle_counts.Plaster)*3,label+" actual native complete source mesh attributes")
 var ed={};var vol=0.0;var valid=true
 for k in range(0,ix.size(),3):
  var aa=v[ix[k]];var bb=v[ix[k+1]];var cc=v[ix[k+2]];var f=(bb-aa).cross(cc-aa)
  vol-=aa.dot(bb.cross(cc))/6.0;valid=valid and f.length_squared()>1e-18 and -f.normalized().dot(no[ix[k]])>.999
  for j in [ix[k],ix[k+1],ix[k+2]]:
   valid=valid and v[j].is_finite() and no[j].is_finite() and uv[j].is_finite()
   for jj in range(4):valid=valid and is_finite(t[j*4+jj])
  for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:ed[e]=int(ed.get(e,0))+1
 ck(valid and vol>1e-9 and ed.values().all(func(c):return c==2),label+" actual closed outward nondegenerate geometry")
 var c=p.exact_compaction[tier]["Plaster"]
 if c.get("accepted_exact_compaction",false):
  ck(c.actual_expanded_encoded_corner_row_mismatches==0 and c.actual_expanded_attribute_row_mismatches==0 and c.max_normal_delta==0.0 and c.max_uv_delta==0.0 and c.max_tangent_delta==0.0 and c.candidate_actual_encoded_buffer_bytes<c.prior_actual_encoded_buffer_bytes,label+" actual exact reduced native encoded attributes")
 else:ck(c.has("accepted_exact_compaction") and (c.has("reason") or c.prior_vertices==v.size()),label+" guard preserved original native source when no exact gain")
 var box=m.mesh.get_aabb()
 ck(absf(box.position.x)<1e-6 and absf(box.end.x-n)<1e-6,label+" actual exact nominal module length and head pivot")
 ck(m.visibility_range_begin==(0.0 if tier=="Near" else 11.0) and m.visibility_range_end==(11.0 if tier=="Near" else 0.0),label+" actual module native LOD switch")
 return {"actual_triangles":ix.size()/3,"actual_unique_native_vertices":v.size(),"actual_positive_volume_m3":vol,"actual_raw_vertex_sha256":sha(v.to_byte_array()),"actual_raw_index_sha256":sha(ix.to_byte_array()),"actual_exact_compaction":c}
func shifted(v:PackedVector3Array,d:Vector3)->PackedVector3Array:
 var out=PackedVector3Array()
 for p in v:out.append(p+d)
 return out
func native_ray(a:Vector3,b:Vector3)->Dictionary:
 return room.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func native_rays()->Array:
 var queries=[
 [Vector3(2,2.84,-2),Vector3(2,3.3,-2)],
 [Vector3(2.1,2.84,-2),Vector3(2.1,3.3,-2)],
 [Vector3(.7,3.30,-3.859),Vector3(.7,2.7,-3.859)],
 [Vector3(.7,2.96,-.2),Vector3(.7,2.96,.3)],
 [Vector3(.7,2.8,-3.4),Vector3(.7,2.8,-4.2)]]
 var out=[]
 for s in queries:out.append(native_ray(s[0],s[1]))
 return out
func run()->void:
 room=Node3D.new();root.add_child(room)
 var p0=load("res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn").instantiate();p0.name="OriginalPartitionA";room.add_child(p0);p0.position=Vector3(0,0,-4)
 var p1=load("res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn").instantiate();p1.name="OriginalPartitionB";room.add_child(p1);p1.position=Vector3(2,0,-4)
 var c=load("res://assets/map001/architecture/A-CEILING-002/PF_URB_MerrinRoundServiceCeiling_002.tscn").instantiate();c.name="OriginalCeiling";room.add_child(c);c.position=Vector3(0,3,-4)
 var f=load("res://assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn").instantiate();f.name="OriginalFacade";room.add_child(f)
 await physics_frame;await physics_frame
 var originals={};var native_before=native_rays()
 for t in ["Near","Far"]:
  for n in [p0,p1,c,f]:originals[str(n.name)+t]=tris(n,t)
 var a0=load("res://civic-head-transition-drafts/PF_URB_MerrifieldPartitionHeadClosure.tscn").instantiate();a0.name="HeadClosureA";room.add_child(a0);a0.position=Vector3(0,3,-4)
 var a1=load("res://civic-head-transition-drafts/PF_URB_MerrifieldPartitionHeadClosure.tscn").instantiate();a1.name="HeadClosureB";room.add_child(a1);a1.position=Vector3(2,3,-4)
 var b=load("res://civic-head-transition-drafts/PF_URB_WickmereFacadeSoffitCove.tscn").instantiate();b.name="FacadeCove";room.add_child(b);b.position=Vector3(0,3,0)
 await physics_frame;await physics_frame
 var mesh_records={}
 for a in [a0,a1,b]:
  ck(a.find_children("*","CollisionObject3D",true,false).is_empty(),str(a.name)+" art transition adds no collider")
  var length=4.0 if a==b else 2.0
  ck(a.get_node("NextHeadDatum").position==Vector3(length,0,0) and a.get_node("StartHeadDatum").position==Vector3.ZERO,str(a.name)+" exact local source mated modular head datums")
  var rr={}
  for tier in ["Near","Far"]:rr[tier]=test_mesh(a,tier,length)
  ck(rr.Near.actual_triangles>rr.Far.actual_triangles,str(a.name)+" actual lower Far contour source geometry")
  mesh_records[str(a.name)]=rr
 var native_after=native_rays();var physics_records=[]
 for i in range(native_before.size()):
  var old=native_before[i];var new=native_after[i]
  var same=old.is_empty()==new.is_empty() and (old.is_empty() or (old.rid==new.rid and old.position==new.position))
  ck(same,"actual unchanged original native collision ray "+str(i))
  physics_records.append({"ray_index":i,"actual_original_hit":not old.is_empty(),"actual_native_collider_same":same,"actual_original_hit_position":[old.position.x,old.position.y,old.position.z] if not old.is_empty() else null})
 ck(native_after[0].is_empty() and not native_after[1].is_empty(),"actual original service aperture and adjacent positive native collider unchanged")
 var original_digests={}
 for t in ["Near","Far"]:
  for n in [p0,p1,c,f]:
   var k=str(n.name)+t;var now=tris(n,t)
   ck(now.to_byte_array()==originals[k].to_byte_array(),"actual original source mesh triangle arrays unchanged "+k)
   original_digests[k]=sha(now.to_byte_array())
 var records=[];var closure_count=0;var cove_wall_count=0;var cove_ceil_count=0;var lo0=INF;var hi0=-INF;var lo1=INF;var hi1=-INF
 for walltier in ["Near","Far"]:
  for ct in ["Near","Far"]:
   var ceil:PackedVector3Array=originals["OriginalCeiling"+ct];var facade:PackedVector3Array=originals["OriginalFacade"+walltier]
   for mt in ["Near","Far"]:
    var r={"wall_tier":walltier,"ceiling_tier":ct,"module_tier":mt,"partition_skin":[],"cove_wall":[],"cove_ceiling":[]}
    for i in range(2):
     var wall:PackedVector3Array=originals[("OriginalPartitionA" if i==0 else "OriginalPartitionB")+walltier]
     var a= a0 if i==0 else a1;var av=tris(a,mt);var moved=shifted(av,Vector3.UP*.025)
     for u in [.2,.7,1.3,1.8]:
      var x=u+2*i;var z=-4+.141;var w=planar(wall,Vector2(x,z),1);var h=planar(ceil,Vector2(x,z),1);var ins=planar(av,Vector2(x,z),1);var neg=planar(moved,Vector2(x,z),1)
      var ok=not w.is_empty() and not h.is_empty() and not ins.is_empty() and not neg.is_empty()
      var low=(w.max()-ins.min())*1000 if ok else -INF;var high=(ins.max()-h.min())*1000 if ok else -INF;var gap=(neg.min()-w.max())*1000 if ok else -INF
      ck(ok and low>=.7 and low<=3.0 and high>=.7 and high<=5.0,"actual front skin closure physically meets original wall and ceiling")
      ck(gap>21.5,"actual rigidly lifted head-skin source negative")
      var rear=planar(av,Vector2(x,-4+.0065),1);var core=planar(av,Vector2(x,-4+.10),1)
      ck(rear.is_empty() and core.is_empty(),"actual new source does not alter seated rear skin or hollow core")
      lo0=minf(lo0,low);hi0=maxf(hi0,low);lo1=minf(lo1,high);hi1=maxf(hi1,high);closure_count+=1
      r.partition_skin.append({"instance":i,"local_x":u,"actual_original_gap_mm":(h.min()-w.max())*1000 if ok else null,"actual_lower_seat_overlap_mm":low,"actual_upper_seat_overlap_mm":high,"actual_lifted_negative_gap_mm":gap})
    var av0=tris(a0,mt);var av1=tris(a1,mt)
    var x0=planar(av0,Vector2(3.0025,-4+.141),0);var x1=planar(av1,Vector2(3.0025,-4+.141),0)
    ck(not x0.is_empty() and not x1.is_empty() and absf(x0.max()-2.0)<1e-6 and absf(x1.min()-2.0)<1e-6,"actual two adjacent 2m modules exact end face mate")
    var cv=tris(b,mt);var shifted_z=shifted(cv,Vector3(0,0,-.025));var shifted_y=shifted(cv,Vector3(0,-.025,0))
    for x in [.20,.70,1.30,1.80,2.20,2.70,3.30,3.80]:
     for y in [2.94,2.97]:
      var w=planar(facade,Vector2(x,y),2);var m=planar(cv,Vector2(x,y),2);var neg=planar(shifted_z,Vector2(x,y),2)
      var valid=not w.is_empty() and not m.is_empty() and not neg.is_empty()
      var overlap=(m.max()-w.min())*1000 if valid else -INF;var gap=(w.min()-neg.max())*1000 if valid else -INF
      ck(overlap>=.7 and overlap<=2.5,"actual orthogonal rear face cove seat on original Wicklow")
      ck(gap>22.0,"actual rigidly moved facade-cove wall-axis negative")
      cove_wall_count+=1;r.cove_wall.append({"x":x,"y":y,"actual_wall_seat_overlap_mm":overlap,"actual_virtual_moved_negative_mm":gap})
     for z in [-.02,-.04,-.058]:
      var c0=planar(ceil,Vector2(x,z),1);var m=planar(cv,Vector2(x,z),1);var neg=planar(shifted_y,Vector2(x,z),1)
      var valid=not c0.is_empty() and not m.is_empty() and not neg.is_empty()
      var overlap=(m.max()-c0.min())*1000 if valid else -INF;var gap=(c0.min()-neg.max())*1000 if valid else -INF
      ck(overlap>=.7 and overlap<=3.0,"actual orthogonal cove horizontal original Merrin ceiling seat")
      ck(gap>22.0,"actual rigidly moved cove ceiling-axis negative")
      cove_ceil_count+=1;r.cove_ceiling.append({"x":x,"z":z,"actual_ceiling_seat_overlap_mm":overlap,"actual_virtual_moved_negative_mm":gap})
    records.append(r)
 var o={"engine":Engine.get_version_info().string,"actual_pass_count":passes,"failures":fails,"actual_partition_front_skin_closure_samples":closure_count,"actual_partition_lower_seat_overlap_mm_range":[lo0,hi0],"actual_partition_upper_seat_overlap_mm_range":[lo1,hi1],"actual_cove_wall_seat_samples":cove_wall_count,"actual_cove_ceiling_seat_samples":cove_ceil_count,"actual_original_native_collision_ray_controls":physics_records,"actual_original_mesh_triangle_sha256_unchanged":original_digests,"actual_candidate_meshes":mesh_records,"actual_mixed_source_contact_records":records,"scope":"Original detached exact native original wall/facade and ceiling geometry unchanged. New physical source joint transition accessories and contact/moved negatives only. No original room gate replacement, no original facade gap claim, no added collider, optics/GPU/performance/final approval."}
 var file=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);file.store_string(JSON.stringify(o,"  "));file.close();print("HEAD_TRANSITION_ACTUAL ",passes," fails ",fails.size()," ",fails.slice(0,20));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")
