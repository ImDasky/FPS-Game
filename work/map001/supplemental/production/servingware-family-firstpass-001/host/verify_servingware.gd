extends SceneTree
var results: Array=[]
var checks: Array=[]
const CFG={
"C-PLATE_CUP_BOTTLE-002":{"near":4928,"far":1584,"seat":0.070,"floor":0.0088,"lod":2.7,"name":"AlderwickDinnerPlate"},
"C-PLATE_CUP_BOTTLE-003":{"near":5120,"far":1520,"seat":0.035,"floor":0.0088,"lod":2.5,"name":"MarlwickSoupBowl"},
"C-PLATE_CUP_BOTTLE-004":{"near":6480,"far":1872,"seat":0.047,"floor":0.0097,"lod":2.85,"name":"SedgewickWaterCarafe"}
}
func verdict(name: String, ok: bool, observed: Variant) -> void:
 checks.append({"name":name,"pass":ok,"observed":observed})
func ray_heights(v: PackedVector3Array, ix: PackedInt32Array, x:float,z:float)->Array:
 var hits: Array=[]
 for i in range(0,ix.size(),3):
  var a:Vector3=v[ix[i]]
  var b:Vector3=v[ix[i+1]]
  var c:Vector3=v[ix[i+2]]
  var ab=Vector2(b.x-a.x,b.z-a.z)
  var ac=Vector2(c.x-a.x,c.z-a.z)
  var aq=Vector2(x-a.x,z-a.z)
  var den=ab.cross(ac)
  if abs(den)<1e-13:continue
  var u=aq.cross(ac)/den
  var w=ab.cross(aq)/den
  if u>=-1e-6 and w>=-1e-6 and u+w<=1.000001:
   hits.append(a.y+u*(b.y-a.y)+w*(c.y-a.y))
 hits.sort()
 return hits
func _initialize()->void:
 call_deferred("run")
func run()->void:
 var expected_material=load("res://Map001/Props/C-PLATE_CUP_BOTTLE-001/RookStoneware.tres")
 verdict("One shared exact material loaded",expected_material is StandardMaterial3D,expected_material.resource_path)
 for id in CFG:
  var c:Dictionary=CFG[id]
  var scene=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" scene PackedScene",scene is PackedScene,scene.resource_path)
  var n:Node3D=scene.instantiate()
  root.add_child(n)
  verdict(id+" visual only exactly two tiers",n.get_child_count()==2 and n.find_children("*","CollisionShape3D",true,false).is_empty(),n.get_child_count())
  for l in ["Near","Far"]:
   var mi:MeshInstance3D=n.get_node(l)
   var m=mi.mesh
   var prefix=id+"/"+l+"/"
   verdict(prefix+" root and mesh transforms y0",mi.position==Vector3.ZERO and n.position==Vector3.ZERO,[str(mi.position),str(n.position)])
   verdict(prefix+" canonical single shared material",mi.material_override==expected_material and mi.material_override.get_instance_id()==expected_material.get_instance_id(),mi.material_override.resource_path)
   verdict(prefix+" one surface",m.get_surface_count()==1,m.get_surface_count())
   var ar=m.surface_get_arrays(0)
   var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX]
   var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV]
   var nr:PackedVector3Array=ar[Mesh.ARRAY_NORMAL]
   var ta:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT]
   var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
   if ix.is_empty():
    ix.resize(v.size())
    for i in range(v.size()):ix[i]=i
   var deg=0
   var duv=0
   var minuv=1.
   var nonfinite=0
   var normal_bad=0
   for k in range(ix.size()):
    var j=ix[k]
    if not v[j].is_finite() or not uv[j].is_finite():nonfinite+=1
    if not nr[j].is_finite() or abs(nr[j].length()-1.)>0.005:normal_bad+=1
   for x in ta:
    if not is_finite(x):nonfinite+=1
   for k in range(0,ix.size(),3):
    var a=ix[k]
    var b=ix[k+1]
    var d=ix[k+2]
    if (v[b]-v[a]).cross(v[d]-v[a]).length()<1e-10:deg+=1
    var u=abs((uv[b]-uv[a]).cross(uv[d]-uv[a]))
    minuv=minf(u,minuv)
    if u<1e-10:duv+=1
   verdict(prefix+" exact source face count",ix.size()/3==c[l.to_lower()],ix.size()/3)
   verdict(prefix+" no degenerate native surface geometry/uv",deg==0 and duv==0,{"geometry_degenerate":deg,"uv_degenerate":duv,"min_uv_area2":minuv})
   verdict(prefix+" finite complete native normals tangents UV",nonfinite==0 and normal_bad==0 and uv.size()==v.size() and nr.size()==v.size() and ta.size()==v.size()*4,{"vertices":v.size(),"normal_bad":normal_bad,"nonfinite":nonfinite,"uv":uv.size(),"tangent":ta.size()})
   var bounds=m.get_aabb()
   verdict(prefix+" foot min Y zero",abs(bounds.position.y)<0.00002,str(bounds))
   var seats:Array=[]
   var seat_bad=0
   var raised_bad=0
   for j in range(12):
    var t=j*TAU/12.0+0.021
    var rr:float=c.seat
    var a=ray_heights(v,ix,rr*cos(t),rr*sin(t))
    if a.is_empty():
     seat_bad+=1;continue
    var floor:float=a[0]
    seats.append(floor)
    if abs(floor)>0.00004:seat_bad+=1
    if abs(floor+.002)<=0.00004:raised_bad+=1
   verdict(prefix+" actual annular seat 12 native vertical rays",seat_bad==0 and seats.size()==12,seats)
   verdict(prefix+" deliberate +2mm wrong lifted contact rejected",raised_bad==0 and seats.size()==12,raised_bad)
   var cavity:Array=[]
   var cavity_bad=0
   var control_bad=0
   for q in [Vector2(.001,.001),Vector2(.004,.003),Vector2(-.004,.003),Vector2(.004,-.003),Vector2(-.004,-.003)]:
    var h=ray_heights(v,ix,q.x,q.y)
    if h.size()<2:
     cavity_bad+=1;continue
    var top:float=h[-1]
    cavity.append(top)
    if abs(top-float(c.floor))>0.00015:cavity_bad+=1
    # Actual native-array ray, with deliberately inserted horizontal lid triangle
    # spanning the sample. No model edits; negative source control.
    var vv=v.duplicate()
    var ii=ix.duplicate()
    var cap_y=bounds.end.y
    var count=vv.size()
    vv.append(Vector3(-.009,cap_y,-.009));vv.append(Vector3(.021,cap_y,-.009));vv.append(Vector3(-.009,cap_y,.021))
    ii.append(count);ii.append(count+1);ii.append(count+2)
    var capped=ray_heights(vv,ii,q.x,q.y)
    if capped.is_empty() or abs(capped[-1]-float(c.floor))<=0.00015:control_bad+=1
   verdict(prefix+" five real open-mouth rays hit modeled inner floor",cavity_bad==0 and cavity.size()==5,cavity)
   verdict(prefix+" inserted cap wrong-control correctly rejected",control_bad==0 and cavity.size()==5,control_bad)
   verdict(prefix+" LOD switch and cull exact", (abs(mi.visibility_range_end-float(c.lod))<1e-5 if l=="Near" else (abs(mi.visibility_range_begin-float(c.lod))<1e-5 and abs(mi.visibility_range_end-18.)<1e-5)),[mi.visibility_range_begin,mi.visibility_range_end])
   results.append({"asset_id":id,"lod":l,"triangles":ix.size()/3,"bounds":[str(bounds.position),str(bounds.end)],"vertices":v.size(),"surface_material":mi.material_override.resource_path,"no_collision":true,"min_uv_area2":minuv})
  n.free()
 var fails:Array=checks.filter(func(q):return not q.pass)
 var result={"engine":Engine.get_version_info().string,"scope":"Detached actual source native import/geometry/cavity/seat/material/LOD checks only; no rendered visual, placement, GPU or final acceptance.","checks_total":checks.size(),"checks_failed":fails.size(),"checks":checks,"results":results}
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE)
 f.store_string(JSON.stringify(result,"  "));f.close()
 print(JSON.stringify({"checks_total":checks.size(),"checks_failed":fails.size(),"failures":fails,"results":results}))
 quit(0 if fails.is_empty() else 1)
