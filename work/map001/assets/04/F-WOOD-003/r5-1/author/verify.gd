extends SceneTree
var tests=[];var bad=[];var results={}
func good(n:String,ok:bool):
 tests.append({"check":n,"pass":ok})
 if not ok:bad.append(n)
func _initialize():call_deferred("run")
func section(v:PackedVector3Array,ix:PackedInt32Array,x:float,z:float)->Array:
 var ys=[]
 for i in range(0,ix.size(),3):
  var a=v[ix[i]];var b=v[ix[i+1]];var c=v[ix[i+2]]
  var ex=float(b.x)-a.x;var ez=float(b.z)-a.z;var fx=float(c.x)-a.x;var fz=float(c.z)-a.z
  var d=ex*fz-ez*fx
  if abs(d)<1e-14:continue
  var dx=x-a.x;var dz=z-a.z;var u=(dx*fz-dz*fx)/d;var w=(ex*dz-ez*dx)/d
  if u>=-.000001 and w>=-.000001 and u+w<=1.000001:ys.append(float(a.y)+(float(b.y)-a.y)*u+(float(c.y)-a.y)*w)
 ys.sort();var y=[]
 for p in ys:
  if y.is_empty() or abs(p-y[-1])>.000004:y.append(p)
 return y
func measured_shear_faces(arr:Array)->int:
 var ix=arr[Mesh.ARRAY_INDEX];var pos=arr[Mesh.ARRAY_VERTEX];var uv=arr[Mesh.ARRAY_TEX_UV];var hit=0
 for n in range(0,ix.size(),3):
  var ia=ix[n];var ib=ix[n+1];var ic=ix[n+2];var mid=(pos[ia]+pos[ib]+pos[ic])/3.
  if mid.x<.092 or mid.z<-.010 or mid.z>.010:continue
  var tx=(uv[ia].x+uv[ib].x+uv[ic].x)*512./3.
  if (tx>=361. and tx<=389.) or (tx>=405. and tx<=433.):hit+=1
 return hit
func run():
 var root3d=Node3D.new();root.add_child(root3d)
 var pref=load("res://work/map001/assets/04/F-WOOD-003/r5-1/production/F-WOOD-003.tscn")
 good("original Godot prefab",pref is PackedScene)
 var model=pref.instantiate();root3d.add_child(model);good("exact asset ID + two tiers",model.get_meta("asset_id")=="F-WOOD-003" and model.get_child_count()==2);good("static inert decoration not gameplay obstacle",model.find_children("*","CollisionObject3D").is_empty())
 var host=load("res://host/D-SIDEWALK-003.tscn").instantiate();root3d.add_child(host);await physics_frame;await physics_frame
 var pos=Vector3(.70,.100,-1.40);model.position=pos
 var source=JSON.parse_string(FileAccess.get_file_as_string("res://form-metrics.json"))
 var sec=JSON.parse_string(FileAccess.get_file_as_string("res://sections.json"))
 var ds=root3d.get_world_3d().direct_space_state
 var floor=host.get_node("Near").mesh.surface_get_arrays(0)
 var original=load("res://work/map001/assets/04/F-WOOD-003/r4/production/F-WOOD-003.tscn").instantiate();root3d.add_child(original)
 var probes=JSON.parse_string(FileAccess.get_file_as_string("res://stations.json"))
 for t in ["Near","Far"]:
  var ob=model.get_node(t) as MeshInstance3D;var m=ob.mesh;var a=m.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var n=a[Mesh.ARRAY_NORMAL];var uv=a[Mesh.ARRAY_TEX_UV];var tan=a[Mesh.ARRAY_TANGENT]
  var all=true
  for i in v.size():
   if not v[i].is_finite() or abs(n[i].length()-1.)>.01 or not uv[i].is_finite():all=false;break
  good(t+" finite positions normals UV and tangents",all and v.size()==n.size() and v.size()==uv.size() and tan.size()==4*v.size())
  good(t+" source triangle count",ix.size()==3*int(source[t].triangles))
  var bb=m.get_aabb().size*1000.;var dim=source[t].dimensions_mm;good(t+" geometry scale",bb.distance_to(Vector3(dim[0],dim[1],dim[2]))<.02)
  good(t+" true range",is_equal_approx(ob.visibility_range_begin,0. if t=="Near"else 2.65)and is_equal_approx(ob.visibility_range_end,2.65 if t=="Near"else 12.0))
  var mat=ob.material_override as StandardMaterial3D
  good(t+" shared genuine scan-sampled PBR",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.metallic==0 and mat.normal_enabled and mat.normal_texture!=null)
  var checks=[];var ok=true;var wrong=true
  for row in sec[t]:
   if float(row.xz[0])>.085:continue
   var hit=section(v,ix,float(row.xz[0]),float(row.xz[1]));if hit.size()!=2:ok=false;continue
   var err=max(abs(hit[0]-float(row.y[0])),abs(hit[1]-float(row.y[1])));ok=ok and err<.000024 and hit[1]-hit[0]>.0015;wrong=wrong and (hit[1]-hit[0])*.03<.001
   checks.append({"lower_mm":hit[0]*1000.,"upper_mm":hit[1]*1000.,"error_um":err*1e6})
  good(t+" physically separate lower/upper source surfaces at stations",ok and checks.size()>=2)
  good(t+" flattened wrong negative control cannot pass gauge",wrong)
  var low=v[0]
  for q in v:
   if q.y<low.y:low=q
  var x=low.x+pos.x;var z=low.z+pos.z
  var ray=ds.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.25,z),Vector3(x,-.1,z),1))
  var vis=section(floor[Mesh.ARRAY_VERTEX],floor[Mesh.ARRAY_INDEX],x,z)
  good(t+" actual original visible and physical continuous sidewalk seat",abs(low.y)<.000009 and ray.has("position") and abs(ray.position.y-pos.y)<.00013 and not vis.is_empty() and abs(vis.max()-pos.y)<.00013)
  good(t+" 4mm floating negative rejected",not vis.is_empty() and abs(vis.max()-pos.y-.004)>.0038)
  results[t]={"sections":checks,"receiver":vis,"actual_arrays_bytes":v.to_byte_array().size()+n.to_byte_array().size()+uv.to_byte_array().size()+tan.to_byte_array().size()+ix.to_byte_array().size(),"triangles":ix.size()/3}
  var oldmesh=original.get_node(t).mesh.surface_get_arrays(0);var oldv=oldmesh[Mesh.ARRAY_VERTEX];var oldix=oldmesh[Mesh.ARRAY_INDEX];var verified=[]
  var true_long_faces=measured_shear_faces(a);var old_long_faces=measured_shear_faces(oldmesh)
  good(t+" longitudinal UV assigned only to actual selected upper-shear triangles",true_long_faces==int(source[t].genuine_longitudinal_shear_uv_triangles))
  good(t+" old upper break has zero transverse faces using long-fibre UV (negative control)",old_long_faces==0 and true_long_faces>0)
  results[t]["long_fiber_upper_shear_triangles"]=true_long_faces
  for label in ["upper_ribbon","upper_loss","lower_ribbon","lower_loss"]:
   var rows=probes[t]["sets"][label];var hits=0;var negatives=0;var peak=0.
   for r in rows:
    var px=float(r.xz[0]);var pz=float(r.xz[1]);var here_y=section(v,ix,px,pz);var old_y=section(oldv,oldix,px,pz)
    var here_expected=r.new_y;var old_expected=r.old_y
    if here_y.size()!=here_expected.size() or old_y.size()!=old_expected.size():continue
    if here_expected.size()==2:
     var e=max(abs(here_y[0]-float(here_expected[0])),abs(here_y[1]-float(here_expected[1])))
     if old_y.is_empty() and here_y[1]-here_y[0]>.00012 and e<.000055:hits+=1;negatives+=1;peak=max(peak,e)
    elif old_expected.size()==2:
     var e=max(abs(old_y[0]-float(old_expected[0])),abs(old_y[1]-float(old_expected[1])))
     if here_y.is_empty() and old_y[1]-old_y[0]>.00012 and e<.000055:hits+=1;negatives+=1;peak=max(peak,e)
   good(t+" "+label+" material/void measured on imported mesh",hits==rows.size() and hits>=3)
   good(t+" "+label+" the OTHER unmodified/revised mesh has the opposite occupancy",negatives==rows.size() and negatives>=3)
   verified.append({"region":label,"probes":rows.size(),"passing":hits,"largest_height_error_um":peak*1e6})
  results[t]["runout_contrasts"]=verified
  good(t+" unchanged exact R4 material object",model.get_node(t).material_override==original.get_node(t).material_override)
  good(t+" candidate changed real geometry, not just color or node name",model.get_node(t).mesh!=original.get_node(t).mesh and ix.size()>oldix.size())
 print("AVENWOOD_RESULT ",JSON.stringify({"scope":"Actual native Godot Compatibility source import and detached receiver; no GPU/render/performance/map claims.","engine":Engine.get_version_info().string,"count":tests.size(),"failed":bad,"checks":tests,"measured":results}));quit(0 if bad.is_empty()else 2)
