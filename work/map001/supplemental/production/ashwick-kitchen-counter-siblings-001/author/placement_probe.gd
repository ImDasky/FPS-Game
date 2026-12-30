extends SceneTree
var checks:Array=[]
var native_arrays:Dictionary={}
func rec(n:String,ok:bool,v:Variant)->void: checks.append({"name":n,"pass":ok,"observed":v})
func arrays(m:Mesh)->Dictionary:
 var v=PackedVector3Array();var ix=PackedInt32Array();var uv=PackedVector2Array();var no=PackedVector3Array();var ta=PackedFloat32Array()
 for s in range(m.get_surface_count()):
  var a=m.surface_get_arrays(s);var vv:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  if ii.is_empty():
   ii.resize(vv.size())
   for i in range(vv.size()):ii[i]=i
  var st=v.size();v.append_array(vv)
  for i in ii:ix.append(st+i)
  uv.append_array(a[Mesh.ARRAY_TEX_UV]);no.append_array(a[Mesh.ARRAY_NORMAL]);ta.append_array(a[Mesh.ARRAY_TANGENT])
 return {"v":v,"i":ix,"uv":uv,"n":no,"t":ta}
func hits(v:PackedVector3Array,ix:PackedInt32Array,ax:int,p:Vector2)->Array:
 var oth=[0,1,2];oth.erase(ax);var out:Array=[]
 for k in range(0,ix.size(),3):
  var a=v[ix[k]];var b=v[ix[k+1]];var c=v[ix[k+2]];var j=oth[0];var h=oth[1]
  if p.x<minf(a[j],minf(b[j],c[j]))-1e-7 or p.x>maxf(a[j],maxf(b[j],c[j]))+1e-7 or p.y<minf(a[h],minf(b[h],c[h]))-1e-7 or p.y>maxf(a[h],maxf(b[h],c[h]))+1e-7:continue
  var u=Vector2(b[j]-a[j],b[h]-a[h]);var w=Vector2(c[j]-a[j],c[h]-a[h]);var q=p-Vector2(a[j],a[h]);var d=u.cross(w)
  if absf(d)<1e-12:continue
  var m=q.cross(w)/d;var z=u.cross(q)/d
  if m>=-1e-6 and z>=-1e-6 and m+z<=1.000001:out.append(a[ax]+m*(b[ax]-a[ax])+z*(c[ax]-a[ax]))
 out.sort();return out
func _initialize()->void:call_deferred("run")
func run()->void:
 var cc=JSON.parse_string(FileAccess.get_file_as_string("res://counter-family-cfg.json"));var cfg=cc.assets[1];assert(cfg.asset_id=="C-KITCHEN_COUNTER-003")
 var floor_scene=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn")
 var fv=PackedVector3Array();var fi=PackedInt32Array()
 for z in [-2.,0.]:
  var floor:Node3D=floor_scene.instantiate();floor.position=Vector3(-1.,0.,z);root.add_child(floor)
  for nm in ["Near","JointFill"]:
   var part:MeshInstance3D=floor.get_node(nm);var m=arrays(part.mesh);var base=fv.size()
   for v in m.v:fv.append(floor.position+part.position+v)
   for i in m.i:fi.append(base+i)
 var ps=load("res://"+cfg.runtime_scene_path);var inst:Node3D=ps.instantiate();root.add_child(inst)
 var variants:Array=[]
 # Predeclared meaningful whole-body horizontal move off real scored joint, never y/scale/shape/tolerance change.
 for x in [0.,.06,-.06,.12,-.12]:
  var tier_rows:Array=[]
  for lod in ["Near","Far"]:
   var allv=PackedVector3Array();var alli=PackedInt32Array()
   for role in ["wood","laminate"]:
    var m=arrays(inst.get_node(lod+"_"+role).mesh);var st=allv.size();allv.append_array(m.v)
    for i in m.i:alli.append(st+i)
   var fails=0;var missing=0;var samples:Array=[]
   for q in cfg.sole_points:
    var hh=hits(allv,alli,1,Vector2(q[0],q[1]));var ff=hits(fv,fi,1,Vector2(q[0]+x,q[1]+.61))
    if hh.is_empty() or ff.is_empty():missing+=1;continue
    var g=hh[0]-ff[-1];var ok=g>=-.0004 and g<=.0008 and absf(hh[0])<=.00015
    if not ok:fails+=1
    samples.append({"point":q,"original_floor_top":ff[-1],"actual_source_bottom":hh[0],"actual_gap_m":g,"pass":ok})
   var bb=AABB(allv[0],Vector3.ZERO)
   for v in allv:bb=bb.expand(v)
   var bfail=0;var bn=0;var bmiss=0;var bmin=99.
   for i in range(11):
    for j in range(11):
     var px=lerpf(bb.position.x+.015,bb.end.x-.015,float(i)/10.);var pz=lerpf(bb.position.z+.015,bb.end.z-.015,float(j)/10.);var hh=hits(allv,alli,1,Vector2(px,pz))
     if hh.is_empty():continue
     var ff=hits(fv,fi,1,Vector2(px+x,pz+.61))
     if ff.is_empty():bmiss+=1;continue
     var g=hh[0]-ff[-1];bn+=1;bmin=minf(bmin,g)
     if g<-.0004:bfail+=1
   tier_rows.append({"lod":lod,"sole_failures":fails,"sole_missing":missing,"minmax_gap_m":[samples.map(func(v):return v.actual_gap_m).min(),samples.map(func(v):return v.actual_gap_m).max()],"source_samples":samples,"whole_samples":bn,"whole_failures":bfail,"whole_missing":bmiss,"whole_min_gap_m":bmin,"pass":fails==0 and missing==0 and bfail==0 and bmiss==0 and bn>=50})
  variants.append({"x_m":x,"z_m":.61,"y_m":0.,"source_tests":tier_rows,"pass":tier_rows.all(func(t):return t.pass)})
 var q={"scope":"Exact imported original source and receiver native indexed geometry; actual original score groove and predeclared meaningful whole-body horizontal relocation only. Y, source and thresholds fixed. Final actual native static collision still separately required.","variants":variants}
 var f=FileAccess.open(OS.get_environment("COUNTER_PLACEMENT_REPORT"),FileAccess.WRITE);f.store_string(JSON.stringify(q,"  "));f.close()
 print(JSON.stringify(variants.map(func(v):return [v.x_m,v.pass,v.source_tests.map(func(t):return [t.sole_failures,t.whole_failures,t.minmax_gap_m])])))
 quit(0)
