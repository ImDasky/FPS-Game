extends SceneTree
func _initialize():call_deferred("go")
func project(north:bool,t:float,u:float,h:float)->Vector3:
 var a=t*PI/8.;var r=2.5-u
 return Vector3(10.5-r*sin(a),h,-14.5+r*cos(a))if north else Vector3(10.5-r*cos(a),h,-1.5-r*sin(a))
func faces_near(role:MeshInstance3D,ref:Vector3,kind:String)->Array:
 var ar=role.mesh.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var out=[]
 for j in range(0,ix.size(),3):
  var a=v[ix[j]];var b=v[ix[j+1]];var c=v[ix[j+2]]
  if ref.x<minf(a.x,minf(b.x,c.x))-.19 or ref.x>maxf(a.x,maxf(b.x,c.x))+.19 or ref.z<minf(a.z,minf(b.z,c.z))-.19 or ref.z>maxf(a.z,maxf(b.z,c.z))+.19:continue
  out.append([a,b,c,kind])
 return out
func nearest(start:Vector3,d:Vector3,faces:Array)->Array:
 var best=.40;var kind="none"
 var finish=start+d*.40
 for tri in faces:
  var q=Geometry3D.segment_intersects_triangle(start,finish,tri[0],tri[1],tri[2])
  if q!=null:
   var dotd=(q-start).dot(d)
   if dotd<best:best=dotd;kind=tri[3]
 return [best,kind]
func go():
 var scene=load("res://calver/PF_URB_Calver_Yard_T_Junction.tscn")
 if not scene:quit(2);return
 var asset=scene.instantiate();root.add_child(asset);await process_frame;var flags=[];var result={};var tag="R2" if "R2" in OS.get_cmdline_user_args()else "R1"
 for tier in ["Near","Far"]:
  var rows=[]
  for side in ["South","North"]:
   var body=asset.get_node("Core/"+tier).find_child(side+"CurbBody",true,false) as MeshInstance3D;var joint=asset.get_node("Core/"+tier).find_child(side+"CurbJoint",true,false) as MeshInstance3D
   if not body or not joint:quit(3);return
   for j in [1.,2.,3.]:
    var north=side=="North";var center=project(north,j,0.,.06);var faces=faces_near(body,center,"stone")+faces_near(joint,center,"mortar");var visible_count=0;var miss=0;var center_extent=0.;var hcenter=0.;var hitrow=[]
    for k in range(-35,36):
     var t=j+k*.0005/(2.5*PI/8.);var p=project(north,t,-.04,.06);var d=(project(north,t,.01,.06)-p).normalized();var q=nearest(p,d,faces);var radial=(q[0]-.04)*1000.
     if q[1]=="none":miss+=1
     if q[1]=="mortar":visible_count+=1
     if k==0:center_extent=radial
     if k%10==0:hitrow.append([k*.5,q[1],radial])
    var top=nearest(project(north,j,.04,.22),Vector3.DOWN,faces);hcenter=(.22-top[0])*1000.
    var changed=(tag=="R2"and not north and j!=2.);var width=visible_count*.5
    if miss or top[1]!="mortar" or (changed and (width<13. or center_extent<12. or hcenter>92.)) or (not changed and (width>7. or center_extent>8. or hcenter<92.5)):flags.append([tag,tier,side,j,width,center_extent,hcenter,miss,top[1]])
    rows.append({"return":side,"registered_joint":j,"visible_bedding_width_mm":width,"center_front_setback_mm":center_extent,"actual_bed_top_y_mm":hcenter,"no_hit":miss,"sample_front_materials":[hitrow]})
  result[tier]=rows
 print(JSON.stringify({"revision":tag,"failures":flags,"native_summaries":result,"actual_cross_section_rays":864,"note":"852 true horizontally ray-intersected native render-mesh samples and 12 vertical ones at existing joint axes, over both LODs. Three south and three north locations; 4 kept as original controls. This tests radial material exposure, not shader color."}));quit(0 if flags.is_empty()else 1)
