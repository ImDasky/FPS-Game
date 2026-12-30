extends SceneTree
var checks:Array=[]
var results:Array=[]
func verdict(name:String,ok:bool,observed:Variant)->void:
 checks.append({"name":name,"pass":ok,"observed":observed})
func hits(v:PackedVector3Array,ix:PackedInt32Array,x:float,y:float)->Array:
 var out:Array=[]
 for i in range(0,ix.size(),3):
  var a=v[ix[i]]
  var b=v[ix[i+1]]
  var c=v[ix[i+2]]
  var u=Vector2(b.x-a.x,b.y-a.y)
  var w=Vector2(c.x-a.x,c.y-a.y)
  var q=Vector2(x-a.x,y-a.y)
  var d=u.cross(w)
  if abs(d)<1e-12:continue
  var k=q.cross(w)/d
  var m=u.cross(q)/d
  if k>=-1e-6 and m>=-1e-6 and k+m<=1.000001:out.append(a.z+k*(b.z-a.z)+m*(c.z-a.z))
 out.sort()
 return out
func _initialize()->void:
 call_deferred("run")
func run()->void:
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json")).specs
 var liner=load("res://Map001/Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres")
 var wood=load("res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres")
 var fitting=load("res://Map001/Props/C-TABLE-003/MAT_SellaFittings.tres")
 var mats={"wood":wood,"linen":liner,"fitting":fitting}
 verdict("Actual relocated original linen role material",liner is StandardMaterial3D and liner.normal_enabled and liner.ao_enabled and abs(liner.metallic)<1e-6,liner.resource_path)
 var tpath:Array=[]
 for t in [liner.albedo_texture,liner.roughness_texture,liner.normal_texture,liner.ao_texture]:
  if t!=null:tpath.append([t.resource_path,t.get_width(),t.get_height()])
 verdict("All four actual existing original linen PBR resources, 2048x2052",tpath.size()==4 and tpath.all(func(x):return x[1]==2048 and x[2]==2052),tpath)
 verdict("Exact existing wood cut-end shader and fittings bound",wood is ShaderMaterial and fitting is StandardMaterial3D and wood.shader!=null,[wood.resource_path,fitting.resource_path])
 for id in cfg:
  var p:Dictionary=cfg[id]
  var pack=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" actual native scene load",pack is PackedScene,pack.resource_path)
  var root_node:Node3D=pack.instantiate()
  root.add_child(root_node)
  verdict(id+" intentionally passive native role assembly with no collider",root_node.get_child_count()==p.roles.size()*2 and root_node.find_children("*","CollisionObject3D",true,false).is_empty(),root_node.get_child_count())
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/"
   var vv=PackedVector3Array();var ii=PackedInt32Array()
   for r in p.mesh_results:
    if r.lod!=lod:continue
    var role:String=r.role
    var mi:MeshInstance3D=root_node.get_node(lod+"_"+role)
    var mesh=mi.mesh
    verdict(pref+role+" same exact material role, one native surface",mesh.get_surface_count()==1 and mi.material_override==mats[role],[mesh.get_surface_count(),mi.material_override.resource_path])
    var ar=mesh.surface_get_arrays(0)
    var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX]
    var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV]
    var nor:PackedVector3Array=ar[Mesh.ARRAY_NORMAL]
    var tang:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT]
    var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    if ix.is_empty():
     ix.resize(v.size())
     for i in range(v.size()):ix[i]=i
    var g=0;var u=0;var norm=0;var nf=0;var cut=0;var mixed=0
    for i in range(v.size()):
     if not v[i].is_finite() or not uv[i].is_finite():nf+=1
     if not nor[i].is_finite() or abs(nor[i].length()-1.)>.006:norm+=1
    for q in tang:
     if not is_finite(q):nf+=1
    for j in range(0,ix.size(),3):
     var a=ix[j];var b=ix[j+1];var c=ix[j+2]
     if (v[b]-v[a]).cross(v[c]-v[a]).length()<1e-12:g+=1
     if abs((uv[b]-uv[a]).cross(uv[c]-uv[a]))<1e-12:u+=1
     var marked=int(abs(uv[a].y)>90.)+int(abs(uv[b].y)>90.)+int(abs(uv[c].y)>90.)
     if marked==3:cut+=1
     elif marked>0:mixed+=1
    var expect=0
    for q in r.components:expect+=int(q.source_cut_end_triangles)
    verdict(pref+role+" exact original source triangles",ix.size()/3==r.triangles,ix.size()/3)
    verdict(pref+role+" actual native indexed triangle/UV nondegenerate",u==0 and g==0,{"uv_degenerate":u,"geometry_degenerate":g})
    verdict(pref+role+" native full finite normal/tangent/UV",nf==0 and norm==0 and uv.size()==v.size() and nor.size()==v.size() and tang.size()==v.size()*4,{"nonfinite":nf,"norm":norm,"verts":v.size()})
    verdict(pref+role+" source inherited wood cut marker faces retained",expect==cut and mixed==0,{"expected":expect,"actual":cut,"mixed":mixed})
    verdict(pref+role+" LOD native stated switch and cull",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-38.)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    var st=vv.size()
    vv.append_array(v)
    for q in ix:ii.append(q+st)
    results.append({"id":id,"lod":lod,"role":role,"actual_triangles":ix.size()/3,"native_vertices":v.size(),"actual_native_surface_count":mesh.get_surface_count(),"actual_cut_end_triangles":cut,"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)]})
   var bad=0;var float_bad=0;var wall:Array=[]
   for q in p.wall_seat:
    var y=hits(vv,ii,q[0],q[1])
    if y.is_empty():
     bad+=1;continue
    wall.append(y[0])
    if abs(y[0])>.00015:bad+=1
    if abs(y[0]+.005)<=.00015:float_bad+=1
   verdict(pref+" actual source flat wall contact surface Z0",bad==0 and wall.size()==p.wall_seat.size(),wall)
   verdict(pref+" deliberate 5mm lifted wall seat rejected",float_bad==0 and wall.size()==p.wall_seat.size(),float_bad)
   var clear_fail=0;var neg_fail=0;var clear_counts:Array=[]
   for q in p.open_rays:
    var h=hits(vv,ii,q[0],q[1])
    clear_counts.append(h.size())
    if not h.is_empty():clear_fail+=1
    # Deliberate solid face in the opening is a geometric wrong control, not asset.
    var tv=vv.duplicate();var ti=ii.duplicate();var k=tv.size()
    var x=float(q[0]);var y=float(q[1])
    tv.append(Vector3(x-.012,y-.012,.10));tv.append(Vector3(x+.030,y-.012,.10));tv.append(Vector3(x-.012,y+.030,.10))
    ti.append(k);ti.append(k+1);ti.append(k+2)
    var blocked=hits(tv,ti,x,y)
    if blocked.is_empty():neg_fail+=1
   verdict(pref+" actual source open aperture/independent slat gaps",clear_fail==0,clear_counts)
   verdict(pref+" deliberate solid surface open-gap control detected",neg_fail==0,neg_fail)
   var closed_fail=0;var thick:Array=[]
   for q in p.closed_rays:
    var h=hits(vv,ii,q[0],q[1])
    var d=h[-1]-h[0] if h.size()>=2 else 0.
    thick.append(d)
    if h.size()<2 or d<.0003:closed_fail+=1
   verdict(pref+" actual physically thick front/back linen or slat surfaces",closed_fail==0,thick)
  root_node.free()
 var fails=checks.filter(func(x):return not x.pass)
 var o={"engine":Engine.get_version_info().string,"scope":"Actual native source role meshes, original material links, physical wall contact, true openings, deliberate blockers and thick source surfaces. No rendered visual, actual receiving wall, GPU/performance or approval.","checks_total":checks.size(),"checks_failed":fails.size(),"checks":checks,"results":results}
 var f=FileAccess.open("res://native-receipt.json",FileAccess.WRITE)
 f.store_string(JSON.stringify(o,"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fails.size(),"failures":fails,"results":results}))
 quit(0 if fails.is_empty() else 1)
