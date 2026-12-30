extends SceneTree
const SAMPLE_OFFSETS=[-.040,-.020,-.010,-.005,-.002,-.001,0.0,.001,.002,.005,.010,.020,.040]
var passes=0
var fails:Array=[]
func ck(ok:bool,tag:String)->void:
 if ok:passes+=1
 else:fails.append(tag)
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func row(d:Array,i:int)->PackedByteArray:
 var p:Vector3=d[Mesh.ARRAY_VERTEX][i];var n:Vector3=d[Mesh.ARRAY_NORMAL][i];var u:Vector2=d[Mesh.ARRAY_TEX_UV][i];var t:PackedFloat32Array=d[Mesh.ARRAY_TANGENT]
 return PackedFloat32Array([p.x,p.y,p.z,n.x,n.y,n.z,u.x,u.y,t[i*4],t[i*4+1],t[i*4+2],t[i*4+3]]).to_byte_array()
func subset(v:PackedVector3Array,yaw:float,front:float,y:float)->PackedVector3Array:
 var out=PackedVector3Array()
 for j in range(0,v.size(),3):
  var a=v[j].rotated(Vector3.UP,-yaw);var b=v[j+1].rotated(Vector3.UP,-yaw);var c=v[j+2].rotated(Vector3.UP,-yaw)
  if minf(a.y,minf(b.y,c.y))>y+.00002 or maxf(a.y,maxf(b.y,c.y))<y-.00002:continue
  if minf(a.z,minf(b.z,c.z))>front+.40 or maxf(a.z,maxf(b.z,c.z))<front-.40:continue
  out.append_array(PackedVector3Array([a,b,c]))
 return out
func depth(v:PackedVector3Array,p:Vector2,front:float)->float:
 var hit=-INF
 for k in range(0,v.size(),3):
  var a=Vector2(v[k].x,v[k].y);var b=Vector2(v[k+1].x,v[k+1].y);var c=Vector2(v[k+2].x,v[k+2].y)
  var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(b-a).cross(p-a)/d
  if s>=-.00001 and t>=-.00001 and s+t<=1.00001:
   var z=v[k].z+s*(v[k+1].z-v[k].z)+t*(v[k+2].z-v[k].z)
   if absf(z-front)<.4:hit=maxf(hit,z)
 return (front-hit)*1000.0
func run()->void:
 var a=load("res://civic-distant-building-drafts/PF_URB_WeldmereGabledTerrace.tscn").instantiate()
 var b=load("res://civic-background-bay-joint-candidate/PF_URB_WeldmereJointProfileCandidate.tscn").instantiate()
 root.add_child(a);root.add_child(b);await process_frame
 var output={}
 for tier in ["Near","Far"]:
  var vv0=PackedVector3Array();var vv1=PackedVector3Array();var controls={};var total=0;var mismatch=0;var new_count=0;var new_triangles=0
  for m:MeshInstance3D in a.get_node(tier).get_children():
   var name=str(m.name);var n:MeshInstance3D=b.get_node(tier).get_node(name)
   vv0.append_array(m.mesh.get_faces());vv1.append_array(n.mesh.get_faces())
   ck(m.mesh.surface_get_material(0)==n.mesh.surface_get_material(0) and m.visibility_range_begin==n.visibility_range_begin and m.visibility_range_end==n.visibility_range_end and m.custom_aabb==n.custom_aabb,tier+" unchanged role source material/visibility/custom AABB "+name)
   var p=m.mesh.surface_get_arrays(0);var q=n.mesh.surface_get_arrays(0)
   var old=a.actual_records[tier].roles[name];var all=b.actual_records[tier].roles[name];var kept=[];var added=[]
   for r in all:
    if str(r.part).begins_with("Source-confirmed bay joint backing"):added.append(r)
    else:kept.append(r)
   ck(old.size()==kept.size(),tier+" unchanged count of original source components "+name)
   var c=0;var mm=0;var good=true;var digest0=HashingContext.new();var digest1=HashingContext.new();digest0.start(HashingContext.HASH_SHA256);digest1.start(HashingContext.HASH_SHA256)
   for j in range(mini(old.size(),kept.size())):
    var x=old[j];var y=kept[j]
    if x.part!=y.part or int(x.triangles)!=int(y.triangles):good=false;continue
    for k in range(int(x.triangles)*3):
     var z0=row(p,p[Mesh.ARRAY_INDEX][int(x.first_triangle)*3+k]);var z1=row(q,q[Mesh.ARRAY_INDEX][int(y.first_triangle)*3+k])
     digest0.update(z0);digest1.update(z1)
     c+=1;mm+=int(z0!=z1)
   ck(good and mm==0,tier+" exact preserved original expanded positions+normals+UV0+tangent rows "+name)
   ck((name=="Cast" and tier=="Near" and added.size()==16) or (not(name=="Cast" and tier=="Near") and added.is_empty()),tier+" new source only 16 actual Near Cast seam backing role "+name)
   var nt=0
   for x in added:nt+=int(x.triangles)
   new_count+=added.size();new_triangles+=nt
   total+=c;mismatch+=mm
   controls[name]={"actual_original_components":old.size(),"actual_unchanged_original_expanded_rows":c,"actual_original_row_mismatches":mm,"actual_original_expanded_semantic_sha256":digest0.finish().hex_encode(),"actual_preserved_expanded_semantic_sha256":digest1.finish().hex_encode(),"actual_added_strip_components":added.size(),"actual_added_triangles":nt}
  var rays=[];var before_max=0.0;var after_max=0.0;var control_delta=0.0
  for side in range(4):
   var yaw=PI*.5*side;var front=4.0 if side%2==0 else 6.0;var seams=[-4.0,-2.0,0.0,2.0,4.0] if side%2==0 else [-2.0,0.0,2.0]
   for y in [1.93,4.84,7.75]:
    var x0=subset(vv0,yaw,front,y);var x1=subset(vv1,yaw,front,y)
    for x in seams:
     var d0=[];var d1=[]
     for off in SAMPLE_OFFSETS:
      var u=depth(x0,Vector2(x+off,y),front);var v=depth(x1,Vector2(x+off,y),front)
      d0.append(u);d1.append(v);before_max=maxf(before_max,u);after_max=maxf(after_max,v)
      ck(is_finite(u) and is_finite(v),tier+" all actual matched source ray contacts")
      if tier=="Near":ck(v<=7.0 and v>=-.20,tier+" physical corrected joint maximum valley and no protrusion")
      else:ck(u==v,tier+" Far actual source ray depth exactly unchanged")
      if absf(off)==.040:
       ck(absf(u-v)<=.20,tier+" nearby unaffected wall ray control");control_delta=maxf(control_delta,absf(u-v))
     ck(d0[6]>15.0 if tier=="Near" else absf(d0[6])<.20,tier+" exact original depth defect or flush negative")
     rays.append({"side":side,"station_x":x,"sample_y":y,"original_depth_mm":d0,"candidate_depth_mm":d1})
  ck(new_count==(16 if tier=="Near" else 0),tier+" exact intended new physical component count")
  ck(new_triangles==(1024 if tier=="Near" else 0),tier+" exact intended added source triangle count")
  output[tier]={"original_component_semantic_rows":total,"original_component_mismatch_count":mismatch,"new_backing_components":new_count,"new_triangles":new_triangles,"role_comparisons":controls,"actual_matched_stations":rays.size(),"original_max_seam_depth_mm":before_max,"candidate_max_seam_depth_mm":after_max,"nearby_wall_control_max_delta_mm":control_delta,"actual_profiles":rays}
 var result={"engine":Engine.get_version_info().string,"scope":"Existing Weldmere original source vs separately authored physical narrow same-Cast Near seam-infill candidate. No optical or performance claim; actual source/attributes and native geometry only.","actual_pass_count":passes,"failures":fails,"actual_tier_comparisons":output}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close();print("WELDMERE_JOINT_SOURCE_CANDIDATE ",passes," failed ",fails.size()," ",fails.slice(0,12));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")
