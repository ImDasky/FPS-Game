extends SceneTree
func _initialize():call_deferred("execute")
func weighted_median(a:Array)->float:
 a.sort_custom(func(v,w):return v[0]<w[0]);var t=0.;var run=0.
 for v in a:t+=v[1]
 for v in a:
  run+=v[1]
  if run>=t*.5:return v[0]
 return -1.
func execute():
 var obj=load("res://calver/PF_URB_Calver_Yard_T_Junction.tscn").instantiate();root.add_child(obj);await process_frame
 var report={};var failures=[];var revised="R3" in OS.get_cmdline_user_args()
 for tier in ["Near","Far"]:
  var entries=[]
  for side in ["South","North"]:
   var w=obj.get_node("Core/"+tier).find_child(side+"WalkBody",true,false)as MeshInstance3D;var ar=w.mesh.surface_get_arrays(0);var verts:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var normal:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var bands=[[],[],[],[]];var areas=[0.,0.,0.,0.]
   for k in range(0,ix.size(),3):
    var ia=ix[k];var ib=ix[k+1];var ic=ix[k+2];var a=verts[ia];var b=verts[ib];var c=verts[ic];var center=(a+b+c)/3.
    if minf(normal[ia].y,minf(normal[ib].y,normal[ic].y))<.9 or center.y<=.075:continue
    var st=Vector2(10.5,-1.5 if side=="South"else -14.5);var u=2.5-Vector2(center.x,center.z).distance_to(st);var band=0 if u>=.20 and u<.60 else 1 if u>=.6 and u<1.4 else 2 if u>=1.4 and u<1.75 else 3 if u>=1.75 and u<=2.001 else -1
    if band<0:continue
    var v=Vector2(b.x-a.x,b.z-a.z);var z=Vector2(c.x-a.x,c.z-a.z);var det=v.cross(z);var area=absf(det)/2.
    if area<.0000002:continue
    var s=(uv[ib]-uv[ia])*2048.;var t=(uv[ic]-uv[ia])*2048.;var dx=(s*z.y-t*v.y)/det;var dz=(-s*z.x+t*v.x)/det;var tr=dx.length_squared()+dz.length_squared();var discr=sqrt(maxf(0.,tr*tr-4.*pow(dx.cross(dz),2)));var hi=sqrt(.5*(tr+discr));var lo=sqrt(.5*(tr-discr))
    if lo<1:continue
    bands[band].append([hi/lo,area]);areas[band]+=area
   var results=[]
   for z in range(4):
    var stretch=weighted_median(bands[z]);results.append({"triangles":bands[z].size(),"area_m2":areas[z],"median_principal_stretch_ratio":stretch})
    if (revised and absf(stretch-1.)>.006)or (not revised and z==3 and stretch<3.5):failures.append([tier,side,z,stretch])
   entries.append({"side":side,"bands":results})
  report[tier]=entries
 print(JSON.stringify({"release_tag":"R3"if revised else "R2","native_physical_charts":report,"failures":failures,"evidence":"Direct principal stretches on nearly horizontal Godot ArrayMesh triangles of both curved walks, area weighted in four measured lateral strips. Shared 2048px source; not a GPU screenshot."}));quit(0 if failures.is_empty()else 1)
