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
func run():
 var root3d=Node3D.new();root.add_child(root3d)
 var pref=load("res://work/map001/assets/04/F-WOOD-003/r4/production/F-WOOD-003.tscn")
 good("original Godot prefab",pref is PackedScene)
 var model=pref.instantiate();root3d.add_child(model);good("exact asset ID + two tiers",model.get_meta("asset_id")=="F-WOOD-003" and model.get_child_count()==2);good("static inert decoration not gameplay obstacle",model.find_children("*","CollisionObject3D").is_empty())
 var host=load("res://host/D-SIDEWALK-003.tscn").instantiate();root3d.add_child(host);await physics_frame;await physics_frame
 var pos=Vector3(.70,.100,-1.40);model.position=pos
 var source=JSON.parse_string(FileAccess.get_file_as_string("res://form-metrics.json"))
 var sec=JSON.parse_string(FileAccess.get_file_as_string("res://sections.json"))
 var ds=root3d.get_world_3d().direct_space_state
 var floor=host.get_node("Near").mesh.surface_get_arrays(0)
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
   var hit=section(v,ix,float(row.xz[0]),float(row.xz[1]));if hit.size()!=2:ok=false;continue
   var err=max(abs(hit[0]-float(row.y[0])),abs(hit[1]-float(row.y[1])));ok=ok and err<.000024 and hit[1]-hit[0]>.0015;wrong=wrong and (hit[1]-hit[0])*.03<.001
   checks.append({"lower_mm":hit[0]*1000.,"upper_mm":hit[1]*1000.,"error_um":err*1e6})
  good(t+" physically separate lower/upper source surfaces at stations",ok and checks.size()==sec[t].size())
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
 var original=load("res://work/map001/assets/04/F-WOOD-003/r3/production/F-WOOD-003.tscn").instantiate();root3d.add_child(original)
 var om=original.get_node("Near").material_override
 var nm=model.get_node("Near").material_override
 good("same exact R3 Near and Far mesh objects; no substitute",model.get_node("Near").mesh==original.get_node("Near").mesh and model.get_node("Far").mesh==original.get_node("Far").mesh)
 good("new material affects both R4 tiers; original untouched",nm!=om and nm==model.get_node("Far").material_override and om==original.get_node("Far").material_override)
 for n1 in ["Color","Roughness","NormalGL"]:
  var path="res://work/map001/assets/04/F-WOOD-003/r4/production/maps/Avenwood_"+n1+".png";var tex=load(path)as Texture2D
  var image=tex.get_image();var count=image.get_mipmap_count();image.clear_mipmaps();image.convert(Image.FORMAT_RGBA8)
  var src=Image.new();var rc=src.load_png_from_buffer(FileAccess.get_file_as_bytes(path));src.convert(Image.FORMAT_RGBA8)
  good(n1+" exact level-zero samples / 9 mip levels",rc==OK and count==9 and image.get_data()==src.get_data())
  var old_path=path.replace("/r4/","/r1/");var old=load(old_path).get_image();old.clear_mipmaps();old.convert(Image.FORMAT_RGBA8)
  var same=0;var miss=0;var wrong=0;var hits=0
  for y in range(512):
   for x in range(512):
    var end_zone=y>=399 and y<434 and ((12<=x and x<152) or (164<=x and x<304))
    var diff=image.get_pixel(x,y)!=old.get_pixel(x,y)
    if end_zone: hits+=int(diff);wrong+=int(not diff)
    else:
     same+=int(not diff);miss+=int(diff)
  good(n1+" every protected texel in broad face, reverse, long sides and remaining atlas unchanged",same==252344 and miss==0)
  good(n1+" actual registered end fields differ; unmodified-R3 negative fails",hits>=9400 and 0!=hits)
  results[n1]={"identical_outside_uv_end_padding":same,"changed_within_9800":hits,"old_equals_new_inside":wrong}
 print("AVENWOOD_RESULT ",JSON.stringify({"scope":"Actual native Godot Compatibility source import and detached receiver; no GPU/render/performance/map claims.","engine":Engine.get_version_info().string,"count":tests.size(),"failed":bad,"checks":tests,"measured":results}));quit(0 if bad.is_empty()else 2)
