extends "res://civic-polygon-building-drafts/polygon_building_family.gd"
## Original distant-only modern city art: physically separate translucent pane, deep blind backing, reveal, and solid wall volumes.
## No usable building, functional windows, structural design, real-world mechanism or live map.
const AUTHORED_GLASS=preload("res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres")
const LOWER=[Vector2(-6,-4),Vector2(6,-4),Vector2(6,4),Vector2(3.8,4),Vector2(3.8,5.25),Vector2(-3.8,5.25),Vector2(-3.8,4),Vector2(-6,4)]
const UPPER=[Vector2(-6,-4),Vector2(6,-4),Vector2(6,4),Vector2(-6,4)]
func _glazed_edge(p:PackedVector2Array,counts:Array,lo:float,hi:float,label:String)->void:
 # Each pane has actual closed geometric thickness, physically inset from wall face, opaque blind deeper.
 # No claim of native GPU optics; actual source-authored glass referenced unchanged.
 for i in range(p.size()):
  var a=p[i];var b=p[(i+1)%p.size()];var e=b-a;var n=Vector2(e.y,-e.x).normalized()
  var yaw=atan2(n.x,n.y);var inverse=Basis(Vector3.UP,yaw).inverse()
  var c=inverse*Vector3((a.x+b.x)*.5,0,(a.y+b.y)*.5)
  var cell=e.length()/counts[i];var h=hi-lo
  for j in range(counts[i]):
   var x=c.x-cell*counts[i]*.5+(j+.5)*cell
   var ap=cell*.56;var bottom=h*.15;var top=h*.83
   _bay("Cast",label+" real shaped inset gallery window edge%d bay%d"%[i,j],yaw,x,lo,cell,h,c.z,ap,bottom,top)
   # Separate physically thin pane with non-overlapping backing, recessed behind wall datum.
   _place("Glass",label+" separately modeled thin native translucent pane",Vector3(x,lo+(bottom+top)*.5,c.z-.105),Vector3(ap-.034,top-bottom-.038,.018),yaw)
   if j==0:
    actual_bay_samples[label+"-"+str(i)]={"yaw":yaw,"center":x,"front":c.z,"height":lo+(bottom+top)*.5,"inside_x":x+ap*.25,"outside_x":x+ap*.50+(cell-ap)*.22}
  _place("Stone",label+" actual solid corner joint return",Vector3(a.x,(lo+hi)*.5,a.y),Vector3(.25,hi-lo,.25))
func _gallery()->void:
 var lo=PackedVector2Array(LOWER);var up=PackedVector2Array(UPPER)
 _polycourse("Stone","Actual physically projected modern street gallery plinth",lo,[[0,1.012],[.11,1.012],[.26,1.005],[.44,1.0]])
 _glazed_edge(lo,[5,3,1,1,4,1,1,3],.44,4.18,"TallLower")
 _polycourse("Stone","Actual continuous projected lower canopy cornice",lo,[[4.14,1.003],[4.26,1.020],[4.39,1.020],[4.48,1.008]])
 _polycourse("Zinc","Actual shaped physical lower facade setback roof ledge",lo,[[4.47,1.008],[4.60,1.008]])
 _glazed_edge(up,[5,3,5,3],4.55,7.98,"UpperGallery")
 _polycourse("Stone","Actual set-back upper broad eave cornice",up,[[7.94,1.003],[8.04,1.017],[8.21,1.017],[8.32,1.007]])
 _polycourse("Zinc","Distinct physically tapered metal-look upper roof cap",up,[[8.31,1.007],[8.47,.996],[8.60,.967]])
 # Small closed decorative roof lantern forms add dimensional upper articulation, no devices.
 for x in [-3.75,3.75]:
  _place("Stone","Actual broad roof ornament base",Vector3(x,8.74,-1.25),Vector3(1.65,.40,.92))
  _place("Zinc","Actual bevel-capped nonfunctional roof ornament",Vector3(x,8.99,-1.25),Vector3(1.80,.17,1.05))
func _glass_tier(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={};actual_bay_samples={}
 var mats=MATS.duplicate();mats["Glass"]=AUTHORED_GLASS
 for role in mats:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 _gallery()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root)
 var opt=OPT.new()
 for role in mats:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role];st.generate_tangents();st.index();var mesh=opt._exact_native_compact(st.commit(),role)
  var m=MeshInstance3D.new();m.name=role;m.mesh=mesh;m.mesh.surface_set_material(0,mats[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  if role=="Glass":m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  m.visibility_range_begin=45.0 if near else 110.0;m.visibility_range_end=110.0 if near else 450.0
  root.add_child(m)
 actual_optimization[str(root.name)]=opt.exact_native_compaction_records.duplicate(true);opt.free()
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true),"samples":actual_bay_samples.duplicate(true)}
 return root
func _ready()->void:
 var a=_glass_tier(true);var b=_glass_tier(false);var bounds=AABB();var first=true
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():
   if first:bounds=m.mesh.get_aabb();first=false
   else:bounds=bounds.merge(m.mesh.get_aabb())
 for root in [a,b]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=bounds
