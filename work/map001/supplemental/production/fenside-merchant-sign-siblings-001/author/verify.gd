extends SceneTree
var checks:Array=[]
var native_arrays:Dictionary={}
var records:Array=[]
func ck(n:String,ok:bool,v:Variant)->void:checks.append({"name":n,"pass":ok,"observed":v})
func a3(v:Vector3)->Array:return [v.x,v.y,v.z]
func r3(a:Array)->Vector3:return Vector3(a[0],a[1],a[2])
func hits(v:PackedVector3Array,axis:int,p:Vector2)->Array:
 var rem=[0,1,2];rem.erase(axis);var j=rem[0];var k=rem[1];var out:Array=[]
 for i in range(0,v.size(),3):
  var a=v[i];var b=v[i+1];var c=v[i+2]
  if p.x<minf(a[j],minf(b[j],c[j]))-1e-7 or p.x>maxf(a[j],maxf(b[j],c[j]))+1e-7 or p.y<minf(a[k],minf(b[k],c[k]))-1e-7 or p.y>maxf(a[k],maxf(b[k],c[k]))+1e-7:continue
  var u=Vector2(b[j]-a[j],b[k]-a[k]);var w=Vector2(c[j]-a[j],c[k]-a[k]);var q=p-Vector2(a[j],a[k]);var den=u.cross(w)
  if absf(den)<1e-13:continue
  var s=q.cross(w)/den;var t=u.cross(q)/den
  if s>=-1e-6 and t>=-1e-6 and s+t<=1.000001:out.append(a[axis]+s*(b[axis]-a[axis])+t*(c[axis]-a[axis]))
 out.sort();return out
func arrays(m:Mesh)->Dictionary:
 var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var i:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if i.is_empty():
  i.resize(v.size())
  for j in range(v.size()):i[j]=j
 return {"v":v,"i":i,"uv":a[Mesh.ARRAY_TEX_UV],"n":a[Mesh.ARRAY_NORMAL],"t":a[Mesh.ARRAY_TANGENT]}
func role(p:Vector2)->String:
 var x=p.x;var y=1.-p.y
 if x>=.59399 and x<=.77901 and y>=.03999 and y<=.96001:return "paint"
 if x>=.80999 and x<=.90601 and y>=.06999 and y<=.93001:return "letter"
 if x>=.96899 and x<=.99201 and y>=.04999 and y<=.95001:return "pad"
 return ""
func ray(space,a:Vector3,b:Vector3,mask:int,ex:Array[RID]=[])->Dictionary:return space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask,ex))
func _initialize()->void:call_deferred("run")
func run()->void:
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://sign-cfg.json"));var mat=load("res://Map001/Props/B-MAILBOX-001/FensideEnamel.tres")
 ck("Actual exact existing authored Fenside native material with original marked PBR roles",mat is StandardMaterial3D and mat.normal_enabled and mat.metallic_texture!=null,[mat.resource_path,mat.normal_scale,mat.metallic])
 for t in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture,mat.metallic_texture]:
  var src=Image.new();var e=src.load_png_from_buffer(FileAccess.get_file_as_bytes(t.resource_path));var im=t.get_image();ck("Actual original role atlas source and native texture "+t.resource_path,e==OK and not im.is_empty()and im.get_width()==src.get_width()and im.get_height()==src.get_height(),[t.resource_path,im.get_width(),im.get_height(),im.get_mipmap_count()])
 var w:Node3D=load("res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn").instantiate();root.add_child(w);var masonry:StaticBody3D=w.get_node("Masonry");masonry.collision_layer=4
 var wallstocks={}
 for t in ["Near","Far"]:
  var n:MeshInstance3D=w.get_node(t+"/PiercedRenderedShell");wallstocks[t]=n.mesh.get_faces();ck("Full original actual Ridgemere material-bearing selected visual geometry "+t,n.material_override.resource_path=="res://MAT_URB_Plaster_Painted_001.tres" and wallstocks[t].size()/3>1000,[wallstocks[t].size()/3,n.material_override.resource_path])
 var walks=[];var g=Node3D.new();root.add_child(g)
 for i in range(3):
  var s:Node3D=load("res://D-SIDEWALK-001.tscn").instantiate();g.add_child(s);s.position=Vector3(0,0,4-i*4);walks.append(s)
 var floorstocks={}
 for t in ["Near","Far"]:
  var vv=PackedVector3Array()
  for f in walks:
   for n:MeshInstance3D in f.get_node(t).find_children("*","MeshInstance3D",true,false):
    for q in n.mesh.get_faces():vv.append(n.to_global(q))
  floorstocks[t]=vv;ck("Exact original retained native sidewalk visual receiver "+t,vv.size()/3>1000,vv.size()/3)
 await physics_frame;await physics_frame
 var space=w.get_world_3d().direct_space_state
 for q in cfg.assets:
  var aid=q.asset_id;var p=q.source_profile;var inst:Node3D=load("res://"+q.runtime_scene_path).instantiate();root.add_child(inst);inst.position=r3(p.receiver_position);native_arrays[aid]={}
  var body:StaticBody3D=inst.get_node("StaticDecorativeStructure");ck(aid+" actual fixed decorative static source body collision count, no moving mechanism",body.collision_layer==1 and body.collision_mask==0 and body.get_child_count()==p.collision.size(),body.get_child_count())
  for c in p.collision:
   var col:CollisionShape3D=body.get_node(c.name);var pts:PackedVector3Array=col.shape.points;var ok=col.shape is ConvexPolygonShape3D and pts.size()==c.actual_source_far_points.size()
   if ok:
    for i in range(pts.size()):
     if pts[i].distance_to(r3(c.actual_source_far_points[i]))>2e-7:ok=false
   ck(aid+" actual exact original source-derived passive convex "+c.name,ok,pts.size())
  await physics_frame;await physics_frame
  var ex:Array[RID]=[body.get_rid()]
  for lod in ["Near","Far"]:
   var prefix=aid+"/"+lod+" ";var node:MeshInstance3D=inst.get_node(lod);var m=arrays(node.mesh);var faces=node.mesh.get_faces();var bb=node.mesh.get_aabb();var src=q.tiers[lod]
   ck(prefix+" actual original exact native mesh, material and triangle count",node.material_override==mat and node.mesh.get_surface_count()==1 and m.i.size()/3==src.triangles,[node.material_override.resource_path,m.i.size()/3])
   var bad=0;var ga=0;var ua=0;var rolebad=0;var mixed=0;var groups={"paint":0,"letter":0,"pad":0};var exp={"paint":0,"letter":0,"pad":0}
   for c in src.components:exp[c.role]+=int(c.triangles)
   for i in range(m.v.size()):
    if not m.v[i].is_finite()or not m.uv[i].is_finite()or not m.n[i].is_finite()or absf(m.n[i].length()-1.)>.006:bad+=1
   for n in m.t:
    if not is_finite(n):bad+=1
   for i in range(0,m.i.size(),3):
    var x=m.i[i];var y=m.i[i+1];var z=m.i[i+2]
    if (m.v[y]-m.v[x]).cross(m.v[z]-m.v[x]).length()<1e-12:ga+=1
    if absf((m.uv[y]-m.uv[x]).cross(m.uv[z]-m.uv[x]))<1e-12:ua+=1
    var rr=[role(m.uv[x]),role(m.uv[y]),role(m.uv[z])]
    if rr.has(""):rolebad+=1
    elif rr[0]!=rr[1]or rr[0]!=rr[2]:mixed+=1
    else:groups[rr[0]]+=1
   ck(prefix+" actual native finite aligned normals/tangents/UV no zero-area triangle",bad==0 and ga==0 and ua==0 and m.v.size()==m.uv.size()and m.v.size()==m.n.size()and m.t.size()==m.v.size()*4,[bad,ga,ua,m.v.size()])
   ck(prefix+" exact existing original guarded atlas physical role triangle counts, no mixed UV branch",rolebad==0 and mixed==0 and exp==groups,[groups,exp,rolebad,mixed])
   ck(prefix+" actual exact authored physical bounds",bb.position.distance_to(r3(src.actual_serialized_bounds_m[0]))<2e-7 and bb.end.distance_to(r3(src.actual_serialized_bounds_m[1]))<2e-7,[str(bb.position),str(bb.end)])
   ck(prefix+" actual adjacent authored Near/Far LOD",absf(node.visibility_range_begin-(0. if lod=="Near"else p.lod))<1e-5 and absf(node.visibility_range_end-(p.lod if lod=="Near"else 35.))<1e-5,[node.visibility_range_begin,node.visibility_range_end])
   var vv=[];var ii=[];var uu=[]
   for x in m.v:vv.append(a3(x))
   for x in m.uv:uu.append([x.x,x.y])
   for i in range(0,m.i.size(),3):ii.append([m.i[i],m.i[i+1],m.i[i+2]])
   native_arrays[aid][lod]={"native_vertices":vv,"native_indices":ii,"native_uv":uu}
   var result={"asset_id":aid,"lod":lod,"actual_role_counts":groups,"native_original_receiver_samples":[],"native_original_body_envelope":[],"actual_static_grade_hits":0}
   if p.mode=="wall":
    for st in ["Near","Far"]:
     var failures=0;var misses=0;var phfail=0;var nbad=0;var samples=[]
     for r in p.mount_samples:
      var hh=hits(faces,2,Vector2(r[0],r[1]));var v=inst.to_global(Vector3(r[0],r[1],0));var h=hits(wallstocks[st],2,Vector2(v.x,v.y))
      var ph=ray(space,v+Vector3.BACK*.7,v-Vector3.BACK*.3,4);var ch=ray(space,v-Vector3.BACK*.035,v+Vector3.BACK*.045,1)
      if ph.is_empty()or ph.collider!=masonry or absf(ph.position.z-.25)>.0002 or ch.is_empty()or ch.collider!=body or absf(inst.to_local(ch.position).z)>.0002:phfail+=1
      if hh.is_empty()or h.is_empty():misses+=1;continue
      var gap=inst.to_global(Vector3(r[0],r[1],hh[0])).z-h[-1];if absf(gap)>.001:failures+=1
      if gap+.025<.024:nbad+=1
      samples.append({"receiver_tier":st,"actual_mount_local_xy":r,"actual_original_wall_front_z_m":h[-1],"actual_source_sign_back_z_m":hh[0],"actual_native_signed_gap_m":gap,"actual_moved_away_gap_m":gap+.025})
     ck(prefix+st+" real own pad rear to original material-bearing geometric wall and actual native static shapes",failures==0 and misses==0 and phfail==0 and samples.size()==p.mount_samples.size(),[failures,misses,phfail,samples.size()])
     ck(prefix+st+" actual moving away +25mm loses original source wall contact",nbad==0,nbad)
     result.native_original_receiver_samples.append_array(samples)
     var cnt=0;var ef=0;var em=0;var low=99.
     for i in range(9):
      for j in range(11):
       var x=lerpf(bb.position.x+.003,bb.end.x-.003,float(i)/8.);var y=lerpf(bb.position.y+.003,bb.end.y-.003,float(j)/10.);var a=hits(faces,2,Vector2(x,y))
       if a.is_empty():continue
       var world=inst.to_global(Vector3(x,y,a[0]));var f=hits(wallstocks[st],2,Vector2(world.x,world.y))
       if f.is_empty():em+=1;continue
       var gap=world.z-f[-1];cnt+=1;low=minf(low,gap)
       if gap<-.001:ef+=1
     ck(prefix+st+" actual whole body native wall envelope no material intrusion beyond prior physical tolerance",cnt>=25 and em==0 and ef==0,[cnt,em,ef,low]);result.native_original_body_envelope.append({"receiver_tier":st,"samples":cnt,"min_gap_m":low})
    var shield=hits(faces,0,Vector2(-.022,.325));ck(prefix+" original merchant blade closed perpendicular solid faces and independent rear face plates",shield.size()>=4 and shield[0]<-.0209 and shield[-1]>.0209,shield)
   else:
    var foot_bad=0;var proxy_bad=0;var wrong=0;var feet=[]
    for r in p.sole_points:
     var a=hits(faces,1,Vector2(r[0],r[1]));if a.is_empty()or absf(a[0])>1e-7:foot_bad+=1;continue
     var world=inst.to_global(Vector3(r[0],0,r[1]));var ph=ray(space,world+Vector3.UP*1.1,world-Vector3.UP*.1,1,ex)
     if ph.is_empty()or absf(ph.position.y-world.y)>.0002:proxy_bad+=1
     for st in ["Near","Far"]:
      var h=hits(floorstocks[st],1,Vector2(world.x,world.z));if h.is_empty():foot_bad+=1;continue
      var gap=(world.y-h[-1])*1000.
      if gap<-2.2 or gap>.75:foot_bad+=1
      if gap+25.<22.8:wrong+=1
      feet.append({"receiver_tier":st,"actual_local_foot_xz":r,"actual_native_original_visual_gap_mm":gap})
    ck(prefix+" actual source foot contact and original native hardscape visual and static grade",foot_bad==0 and proxy_bad==0 and feet.size()==p.sole_points.size()*2,[foot_bad,proxy_bad,feet.size()])
    ck(prefix+" actual +25mm raised source negative on original grade",wrong==0,wrong);result.native_original_receiver_samples=feet
    for st in ["Near","Far"]:
     var cnt=0;var miss=0;var bad0=0;var gm=99.
     for i in range(11):
      for j in range(11):
       var x=lerpf(bb.position.x+.006,bb.end.x-.006,float(i)/10.);var z=lerpf(bb.position.z+.006,bb.end.z-.006,float(j)/10.);var a=hits(faces,1,Vector2(x,z))
       if a.is_empty():continue
       var world=inst.to_global(Vector3(x,a[0],z));var h=hits(floorstocks[st],1,Vector2(world.x,world.z))
       if h.is_empty():miss+=1;continue
       var gap=(world.y-h[-1])*1000.;gm=minf(gm,gap);cnt+=1
       if gap<-2.2:bad0+=1
     ck(prefix+st+" actual whole original fixture body footprint grade nonpenetration",cnt>=40 and miss==0 and bad0==0,[cnt,miss,bad0,gm]);result.native_original_body_envelope.append({"receiver_tier":st,"samples":cnt,"min_gap_mm":gm})
    var open=hits(faces,2,Vector2(0,.15));var panels=hits(faces,2,Vector2(.20,.56));var p0=hits(faces,2,Vector2(.20,.36));var sep0=panels[-1]-panels[0]if panels.size()>=4 else 0.;var sep1=p0[-1]-p0[0]if p0.size()>=4 else 0.
    ck(prefix+" actual original fixed A-frame with two physically sloped separated boards and clear underside",open.is_empty()and panels.size()>=4 and p0.size()>=4 and sep1-sep0>.06,[open,panels,p0])
   records.append(result)
  if p.mode=="wall":
   var pos=inst.position;inst.position.z+=.025;await physics_frame;await physics_frame
   var p0=pos+Vector3(0,.125,-.025);var r=ray(space,p0,p0+Vector3.BACK*.12,1);ck(aid+" actual native moved wall mount wrong positive gap",not r.is_empty()and r.collider==body and absf(r.position.z-pos.z-.025)<.0003,r.get("position"))
   inst.position=pos;await physics_frame;await physics_frame
   var r0=ray(space,p0,p0+Vector3.BACK*.12,1);ck(aid+" actual native wall mounting restored",not r0.is_empty()and r0.collider==body and absf(r0.position.z-pos.z)<.0003,r0.get("position"))
  else:
   var pos=inst.position;var foot=inst.to_global(Vector3(.26,0,.205));var p0=foot-Vector3.UP*.01;var p1=foot+Vector3.UP*.006
   var first=ray(space,p0,p1,1);ck(aid+" source-derived actual static ground shoe collider seats",not first.is_empty()and first.collider==body,first.get("position"))
   inst.position.y+=.025;await physics_frame;await physics_frame
   var bad=ray(space,p1,p0,1);ck(aid+" actual raised sign shoe no original shape in initial static location",bad.is_empty()or bad.collider!=body,bad.get("position"))
   inst.position=pos;await physics_frame;await physics_frame
   var r=ray(space,p0,p1,1);ck(aid+" restored actual native foot shoe contact",not r.is_empty()and r.collider==body,r.get("position"))
  inst.queue_free();await process_frame;await physics_frame
 var ff=FileAccess.open(OS.get_environment("SIGN_NATIVE_ARRAYS"),FileAccess.WRITE);ff.store_string(JSON.stringify(native_arrays));ff.close();var fails=checks.filter(func(x):return not x.pass);var out={"engine":Engine.get_version_info().string,"scope":"Full actual original Ridgemere facade and native hardscape receiver, new independent original merchant physical source signage, guarded source role actual native checks. No traffic, working system, safety/installation engineering, optical/performance/game approval.","checks_total":checks.size(),"checks_failed":fails.size(),"checks":checks,"records":records}
 var file=FileAccess.open(OS.get_environment("SIGN_NATIVE_REPORT"),FileAccess.WRITE);file.store_string(JSON.stringify(out,"  "));file.close();print(JSON.stringify({"total":checks.size(),"failed":fails}));quit(0 if fails.is_empty()else 1)
