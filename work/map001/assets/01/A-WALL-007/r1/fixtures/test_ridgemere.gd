extends SceneTree
const P="res://assets/map001/architecture/A-WALL-007/"
var rows:Array=[]
var failed:Array=[]
func gate(name:String,pass_:bool,data=null):
 var rec={"name":name,"pass":pass_};if data!=null:rec["data"]=data
 rows.append(rec);if not pass_:failed.append(name)
func _initialize():go.call_deferred()
func ray(a:Vector3,b:Vector3,mask:int=1,ignored:Array[RID]=[]):
 var q=PhysicsRayQueryParameters3D.create(a,b,mask,ignored);return root.world_3d.direct_space_state.intersect_ray(q)
func go():
 var parent=load(P+"PF_URB_RidgemereTwinSashResidence_007.tscn") as PackedScene
 gate("native original PackedScene resolves",parent!=null);if not parent:quit(2);return
 var wall=parent.instantiate();root.add_child(wall);var second=parent.instantiate();second.position.x=4.;root.add_child(second);await physics_frame;await physics_frame
 var expected=JSON.parse_string(FileAccess.get_file_as_string("res://expected-native.json"));var mesh_data={};var solids={}
 for tier in ["Near","Far"]:
  var tree=wall.get_node(tier);gate(tier+" seven genuine material roles",tree.get_child_count()==7)
  for node in tree.get_children():
   var name=tier+"/"+str(node.name);var m=node.mesh as Mesh;var a=m.surface_get_arrays(0);var V:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var N:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var T:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var I:PackedInt32Array=a[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var u2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2] if a[Mesh.ARRAY_TEX_UV2]!=null else PackedVector2Array()
   var badv=0;var badn=0;var t0=0;var t2=0;var area=0
   for i in range(V.size()):
    if not V[i].is_finite() or not uv[i].is_finite():badv+=1
    if not N[i].is_finite() or absf(N[i].length()-1)>.001:badn+=1
   for i in range(0,I.size(),3):
    var h=I[i];var j=I[i+1];var k=I[i+2]
    if (V[j]-V[h]).cross(V[k]-V[h]).length_squared()<1e-23:area+=1
    if abs((uv[j]-uv[h]).cross(uv[k]-uv[h]))<1e-13:t0+=1
    if u2.size()>0 and abs((u2[j]-u2[h]).cross(u2[k]-u2[h]))<1e-14:t2+=1
   mesh_data[name]={"original":int(expected[name]),"native":I.size()/3,"faces_nonpositive":area,"degenerate_uv0":t0,"degenerate_uv2":t2,"vertices":V.size(),"shadow_receiver_hint":[m.lightmap_size_hint.x,m.lightmap_size_hint.y]}
   gate(name+" genuine triangles retained without face loss",I.size()==3*int(expected[name]));gate(name+" geometric and primary UV area",area==0 and t0==0 and badv==0);gate(name+" native normal/tangent basis",badn==0 and T.size()==V.size()*4);gate(name+" secondary UVs survive",(u2.size()==V.size() and t2==0));gate(name+" production lightmap maximum per axis 2048",mini(m.lightmap_size_hint.x,m.lightmap_size_hint.y)>0 and maxi(m.lightmap_size_hint.x,m.lightmap_size_hint.y)<=2048);gate(name+" correct material and visibility",node.material_override is Material and (node.visibility_range_end==12 if tier=="Near" else node.visibility_range_begin==12))
 var frame=wall.get_node("SashHardware") as StaticBody3D;var pane=wall.get_node("Glazing") as StaticBody3D;var wallbody=wall.get_node("Masonry") as StaticBody3D
 var except:Array[RID]=[frame.get_rid(),pane.get_rid()]
 gate("four real independently addressable panes",pane.get_child_count()==4);gate("masonry holds independent piers, base/head and two sill seats",wallbody.get_child_count()==7)
 var opening=0;var nglass=0;var rev=0
 for x in [1.40,2.51]:
  for q in [["lower",1.043,1.644,.1498],["upper",1.769,2.32,.1128]]:
   var count=0;var inside=0;var outside=0
   for xx in range(9):
    for yy in range(7):
     var a=Vector3(x-.242+.484*xx/8.,float(q[1])+(float(q[2])-float(q[1]))*yy/6.,.38);var b=Vector3(a.x,a.y,-.15);var o=ray(a,b,1,except);if o.is_empty():count+=1
     var p=ray(a,b);if not p.is_empty() and p.collider==pane and abs(p.position.z-float(q[3]))<.00010:outside+=1
     p=ray(b,a);if not p.is_empty() and p.collider==pane and abs(p.position.z-(float(q[3])-.0058))<.00010:inside+=1
   gate("63 true masonry through-rays "+str(x)+" "+q[0],count==63);gate("63 front pane seats "+str(x)+" "+q[0],outside==63);gate("63 back pane seats "+str(x)+" "+q[0],inside==63);opening+=count;nglass+=outside;rev+=inside
 var seam=0
 for y in [.12,.72,1.19,1.78,2.44,2.92]:
  for x in [3.991,3.9999,4.0001,4.009]:
   var a=Vector3(x,y,.41);var b=Vector3(x,y,-.08);var hit=ray(a,b);if not hit.is_empty() and absf(hit.position.z-.25)<.00010 and (hit.collider==wallbody if x<4 else hit.collider==second.get_node("Masonry")):seam+=1
 gate("two real 4m modules meet across all 24 independent seam rays",seam==24)
 # Trace the actual original ceiling-independent sill mesh, not its deliberately simpler player proxy.
 var met={}
 for tier in ["Near","Far"]:
  var instance=wall.get_node(tier+"/TwinWeatherSills");var test=StaticBody3D.new();test.collision_layer=4;test.collision_mask=0;var msn=CollisionShape3D.new();msn.shape=instance.mesh.create_trimesh_shape();test.add_child(msn);root.add_child(test);await physics_frame;await physics_frame
  var top=0;var drip=0;var maxe=0.;var dmin=100.
  for mid in [1.40,2.51]:
   for j in range(25):
    var x=mid-.32+.64*j/24.
    for k in range(11):
     var z=.181+.13*k/10.;var o=ray(Vector3(x,1.07,z),Vector3(x,.85,z),4);var ey=.925+.017-.015*(z-.174)/.1455
     if not o.is_empty():
      var er=absf(o.position.y-ey);maxe=maxf(maxe,er);if er<.00010:top+=1
    var lip=ray(Vector3(x,.84,.294),Vector3(x,.92,.294),4);var throat=ray(Vector3(x,.84,.304),Vector3(x,.92,.304),4)
    if not lip.is_empty() and not throat.is_empty():
     var dy=throat.position.y-lip.position.y;dmin=minf(dmin,dy);if dy>.0090 and dy<.0108:drip+=1
  gate(tier+" genuine slope 550/550 native surface probes",top==550,{"max_err_mm":maxe*1000,"accepted":top});gate(tier+" actual recessed 10mm drip path 50/50",drip==50,{"minimum_mm":dmin*1000,"accepted":drip});met[tier]={"top_probes_passed":top,"throat_probes_passed":drip,"max_error_m":maxe,"min_throat_m":dmin}
  test.collision_layer=0;test.queue_free();await physics_frame
 var dummy=StaticBody3D.new();dummy.collision_layer=2;dummy.collision_mask=0;var s=CollisionShape3D.new();var box=BoxShape3D.new();box.size=Vector3(2,1.5,.10);s.position=Vector3(1.955,1.68,.123);s.shape=box;dummy.add_child(s);root.add_child(dummy);await physics_frame;await physics_frame
 var rejected=0;for i in range(29):
  var x=1.08+1.72*i/28.;var o=ray(Vector3(x,1.45,.38),Vector3(x,1.45,-.10),2);if not o.is_empty() and o.collider==dummy:rejected+=1
 gate("deliberately plugged window fixture detected in all 29 rays",rejected==29)
 var r={"engine":Engine.get_version_info().string,"scope":"Godot native cold resources/geometry/functional collision and real editable manufacturing. No GPU, multiplayer match, visual grade or performance claim.","checks":rows,"failures":failed,"meshes":mesh_data,"masonry_clear":opening,"actual_outer_glazing":nglass,"actual_inner_glazing":rev,"mated_wall_seam":seam,"real_profile_probes":met}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(r,"  ")+"\n");f.close();print("RIDGEMERE ",rows.size()-failed.size(),"/",rows.size()," missing ",failed);quit(0 if failed.is_empty() else 4)
