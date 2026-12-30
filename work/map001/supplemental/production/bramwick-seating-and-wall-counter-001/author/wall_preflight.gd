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
 var path="res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn";var p=load(path);var wall:Node3D=p.instantiate();root.add_child(wall)
 var floor=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn").instantiate();root.add_child(floor);floor.position=Vector3(0,0,.15)
 var wb:StaticBody3D=wall.get_node("StaticPartition");wb.collision_layer=2
 var fb:StaticBody3D=floor.get_node("FloorContact");fb.collision_layer=4
 await physics_frame;await physics_frame
 var ps=wall.get_world_3d().direct_space_state
 var rows=[];var errors=[]
 for lod in ["Near","Far"]:
  var item:MeshInstance3D=wall.get_node(lod+"/FrontBoard");var arr=arrays(item.mesh);var pts=[]
  for x in [.58,1.,1.42]:
   for y in [.62,.70,.78,.835,.88,.93]:
    var hi=hits(arr.v,arr.i,2,Vector2(x,y));var rr=ps.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,y,.40),Vector3(x,y,-.10),2))
    var ok=not hi.is_empty() and absf(hi[-1]-.15)<.00015 and not rr.is_empty() and rr.collider==wb and absf(rr.position.z-.15)<.00015
    if not ok:errors.append([lod,x,y,hi,rr.get("position")])
    pts.append({"x_y_m":[x,y],"actual_native_wall_mesh_surfaces_z_m":hi,"actual_native_original_wall_static_hit":str(rr.get("position")),"pass":ok})
  rows.append({"lod":lod,"actual_native_visual_front_board_triangles":arr.i.size()/3,"actual_material":item.material_override.resource_path,"actual_samples":pts})
 var f=ps.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(1,.05,.40),Vector3(1,-.05,.40),4));var ground=!f.is_empty() and f.collider==fb and absf(f.position.y)<.00015
 if not ground:errors.append("original grade failed")
 var report={"scope":"Exact original actual A-INT003 native visual material-bearing source FrontBoard mesh and original static collision, planned wall breakfast worktop lower-band mount. Actual source floor native nominal grade fixture; no optical claim.","actual_rows":rows,"actual_floor_grade":str(f.get("position")),"passed":errors.is_empty(),"failures":errors}
 var out=FileAccess.open(OS.get_environment("WALL_PREFLIGHT_REPORT"),FileAccess.WRITE);out.store_string(JSON.stringify(report,"  "));out.close();print(JSON.stringify({"passed":errors.is_empty(),"actual_samples":36,"errors":errors}));quit(0 if errors.is_empty()else 1)
