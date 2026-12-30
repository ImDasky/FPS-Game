extends SceneTree
const SAMPLES=[-.040,-.020,-.010,-.005,-.002,-.001,0.0,.001,.002,.005,.010,.020,.040]
func hits(v:PackedVector3Array,p:Vector2,front:float)->Array[float]:
 var out:Array[float]=[]
 for k in range(0,v.size(),3):
  var a=Vector2(v[k].x,v[k].y);var b=Vector2(v[k+1].x,v[k+1].y);var c=Vector2(v[k+2].x,v[k+2].y)
  var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(b-a).cross(p-a)/d
  if s>=-.00001 and t>=-.00001 and s+t<=1.00001:
   var z=v[k].z+s*(v[k+1].z-v[k].z)+t*(v[k+2].z-v[k].z)
   if absf(z-front)<.40:out.append(z)
 return out
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func run()->void:
 var cases=[
  {"id":"J-DISTANT_BUILDING-002","src":"res://civic-distant-building-drafts/PF_URB_WeldmereGabledTerrace.tscn","faces":[{"yaw":0.0,"front":4.0,"seams":[-4.0,-2.0,0.0,2.0,4.0],"ys":[1.93,4.84,7.75]},{"yaw":PI*.5,"front":6.0,"seams":[-2.0,0.0,2.0],"ys":[1.93,4.84,7.75]}]},
  {"id":"J-DISTANT_BUILDING-003","src":"res://civic-distant-building-drafts/PF_URB_CairnwickSawtoothHall.tscn","faces":[{"yaw":0.0,"front":6.0,"seams":[-4.0,0.0,4.0],"ys":[2.15,5.1]},{"yaw":PI*.5,"front":8.0,"seams":[-2.0,2.0],"ys":[2.15,5.1]}]},
  {"id":"J-DISTANT_BUILDING-006","src":"res://civic-connected-curved-backdrops/PF_URB_ElmbridgeTwinGallery.tscn","faces":[{"yaw":0.0,"front":3.0,"seams":[-4.65,4.65],"ys":[1.5,4.7,7.6]}]}
 ]
 var out=[]
 for c in cases:
  var p=load(c.src).instantiate();root.add_child(p);await process_frame
  var result={"id":c.id,"source":c.src,"tier_reports":{}}
  for tier in ["Near","Far"]:
   var combined=PackedVector3Array();var roles={}
   for m:MeshInstance3D in p.get_node(tier).get_children():
    var vv=m.mesh.get_faces();combined.append_array(vv);roles[str(m.name)]=sha(vv.to_byte_array())
   var rows=[];var miss=0;var center_miss=0;var deep=0;var broad=0;var max_depth=0.0
   for f in c.faces:
    var rotated=PackedVector3Array()
    for v in combined:rotated.append(v.rotated(Vector3.UP,-f.yaw))
    for x in f.seams:
     for y in f.ys:
      var depths=[];var frame_hit_ct=0;var low=0
      for off in SAMPLES:
       var ray=hits(rotated,Vector2(x+off,y),f.front)
       if ray.is_empty():
        depths.append(null);miss+=1
        if off==0.0:center_miss+=1
        if absf(off)>=.002 and absf(off)<=.01:low+=1
       else:
        var depth=(f.front-ray.max())*1000.0;depths.append(depth)
        max_depth=maxf(max_depth,depth)
        if depth>15.0:deep+=1
        if depth>15.0 and absf(off)>=.002 and absf(off)<=.01:low+=1
       if absf(off)==.040 and not ray.is_empty() and absf(f.front-ray.max())<.02:frame_hit_ct+=1
      if low>0:broad+=1
      rows.append({"x":x,"y":y,"yaw":f.yaw,"front_datum_m":f.front,"depth_mm_by_offset":depths,"nearby_wall_control_hit_count":frame_hit_ct,"noncenter_gap_deep_count":low})
   result.tier_reports[tier]={"actual_triangle_arrays_role_sha256":roles,"actual_joint_stations":rows.size(),"actual_missed_rays":miss,"actual_exact_center_misses":center_miss,"actual_depth_gt15mm_rays":deep,"actual_station_with_noncenter_gap_or_gt15mm_depth":broad,"actual_max_depth_mm":max_depth,"rows":rows}
  out.append(result);p.free();await process_frame
 var result={"scope":"Actual prior immutable native source mesh triangle front-depth seam probe. Numeric source-only, no visual defect claim unless actual broad noncenter evidence. Existing authored pilaster positive control Elmbridge.","source_offsets_m":SAMPLES,"cases":out}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close();print("BAY_JOINT_NATIVE_SOURCE_PROBE ",out.size());quit()
func _initialize()->void:call_deferred("run")
