extends SceneTree
# Independent authoritative exact indexed visual source array audit, no physics
# cast fallback and no changing predeclared fit thresholds. We compare original
# Jolt-derived visual witness holes against actual native source triangle coverage.
var cell_size=.050
var grid:Dictionary={}
var vertices:PackedVector3Array
var indices:PackedInt32Array
func source_cell(x:float,z:float)->Vector2i:
 return Vector2i(floori(x/cell_size),floori(z/cell_size))
func ray_exact(x:float,z:float)->Variant:
 var key=source_cell(x,z)
 var top=-999.
 for i in grid.get(key,[]):
  var a=vertices[indices[i]];var b=vertices[indices[i+1]];var c=vertices[indices[i+2]]
  var u=Vector2(b.x-a.x,b.z-a.z);var v=Vector2(c.x-a.x,c.z-a.z);var q=Vector2(x-a.x,z-a.z);var d=u.cross(v)
  if abs(d)<1e-14:continue
  var j=q.cross(v)/d;var k=u.cross(q)/d
  if j>=-1e-7 and k>=-1e-7 and j+k<=1.0000001:top=maxf(top,a.y+j*(b.y-a.y)+k*(c.y-a.y))
 return top if top> -998. else null
func _initialize()->void:
 var mesh=load("res://assets/map001/architecture/A-FLOOR-001/SM_URB_RowanBakedFingers_Near_001.res")
 var arr=mesh.surface_get_arrays(0)
 vertices=arr[Mesh.ARRAY_VERTEX];indices=arr[Mesh.ARRAY_INDEX]
 if indices.is_empty():
  indices.resize(vertices.size())
  for j in range(vertices.size()):indices[j]=j
 for i in range(0,indices.size(),3):
  var a=vertices[indices[i]];var b=vertices[indices[i+1]];var c=vertices[indices[i+2]]
  var x0=floori((minf(a.x,minf(b.x,c.x))-.000002)/cell_size);var x1=floori((maxf(a.x,maxf(b.x,c.x))+.000002)/cell_size)
  var z0=floori((minf(a.z,minf(b.z,c.z))-.000002)/cell_size);var z1=floori((maxf(a.z,maxf(b.z,c.z))+.000002)/cell_size)
  for x in range(x0,x1+1):
   for z in range(z0,z1+1):
    var key=Vector2i(x,z)
    if not grid.has(key):grid[key]=[]
    grid[key].append(i)
 var prev=JSON.parse_string(FileAccess.get_file_as_string("res://initial-receiver-observations.json"))
 var output:Array=[]
 for r in prev.receiver_records:
  if r.lod!="Near":continue
  var miss=0;var found_jolt_missing=0;var both_missing=0;var high=-999.;var low=999.;var new_obs:Array=[]
  var exceed=0;var support=0;var quadrants=[0,0,0,0];var qs=[0,0,0,0];var deltas:Array=[]
  for q in r.observations:
   var x:float=q.x;var z:float=q.z
   var k=int(x>=0)*2+int(z>=0);quadrants[k]+=1
   var a:Variant=ray_exact(x+1.,z+2.) if z<=.0000001 else null
   var b:Variant=ray_exact(x+1.,z) if z>=-.0000001 else null
   var h:Variant=null
   if a!=null:h=a
   if b!=null:h=b if h==null else maxf(float(h),float(b))
   var j:Variant=q.get("exact_source_visual_y")
   if h==null:
    miss+=1
    if j==null:both_missing+=1
   else:
    if j==null:found_jolt_missing+=1
    else:deltas.append(abs(float(h)-float(j)))
    high=maxf(high,float(h));low=minf(low,float(h))
    var gap=float(q.native_rug_bottom)-float(h)
    if gap<-.0004 or gap>.015:exceed+=1
    if gap>=-.0004 and gap<=.0005:support+=1;qs[k]+=1
   new_obs.append({"x":x,"z":z,"direct_native_visual_y":h,"initial_source_derived_jolt_visual_y":j,"rug_bottom_at_original_grade":q.native_rug_bottom})
  output.append({"id":r.id,"actual_exact_source_direct_samples":new_obs.size(),"native_source_direct_missing":miss,"initial_source_Jolt_missing_but_direct_source_found":found_jolt_missing,"both_missing":both_missing,"max_visual_y":high,"min_visual_y":low,"unshifted_support":support,"unshifted_excessive_intersection_or_gap":exceed,"quadrants":quadrants,"unshifted_supported_quadrants":qs,"matched_jolt_source_max_abs_delta":deltas.max() if not deltas.is_empty() else null,"observations":new_obs})
 var rec={"scope":"Actual direct native original Rowan indexed ArrayMesh source triangles compared to separate source-derived Jolt visual diagnostic ray. No floor approximation, no new placement or threshold, not target map render.","native_original_triangles":indices.size()/3,"native_original_vertices":vertices.size(),"original_resource_path":mesh.resource_path,"spatial_bins":grid.size(),"assets":output}
 var f=FileAccess.open("res://direct-rowan-source-array-audit.json",FileAccess.WRITE);f.store_string(JSON.stringify(rec,"  "));f.close()
 print(JSON.stringify(output.map(func(r):var q=r.duplicate();q.erase("observations");return q)))
 quit()
