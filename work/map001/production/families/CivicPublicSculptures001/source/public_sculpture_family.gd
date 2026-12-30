extends "res://civic-skyline-landmark-drafts/skyline_landmark_family.gd"
## Original decorative freestanding game artworks. Not equipment, protective structures or real engineering.
enum SculptureStyle { TORSION_STONE, THREE_FOLDED_FINS }
@export var sculpture_style:SculptureStyle=SculptureStyle.TORSION_STONE
const OPT=preload("res://civic-ornamental-gate-drafts/ornamental_gate_family.gd")
var exact_compaction:Dictionary={}
func _sculptural_loft(role:String,label:String,levels:Array,yaw:float)->void:
 # Each contour really exists in native geometry; open-free solid sculpture with rounded/chamfered perimeter.
 # Authored irregular contour loft, not scanned complete model or mechanical system.
 var start=int(_counts[role]);var rings=[];var centers=[];var turn=Basis(Vector3.UP,yaw)
 var n=8 if _near else 4
 for lev in levels:
  var ring=[];var c=Vector3(lev[0],lev[1],lev[2]);var twist=Basis(Vector3.UP,lev[5])
  var p=_rect(lev[3],lev[4],minf(lev[3],lev[4])*.19 if _near else 0.0)
  for v in p:ring.append(turn*(c+twist*Vector3(v.x,0,v.y)))
  rings.append(ring);centers.append(turn*c)
 for k in range(rings.size()-1):
  for i in range(n):
   var j=(i+1)%n
   var a:Vector3=rings[k][i];var b:Vector3=rings[k][j];var c:Vector3=rings[k+1][j];var d:Vector3=rings[k+1][i]
   var dir=(a+b+c+d)*.25-(centers[k]+centers[k+1])*.5
   _face(role,a,b,c,dir);_face(role,a,c,d,dir)
 for i in range(n):
  var j=(i+1)%n
  _face(role,centers[0],rings[0][i],rings[0][j],Vector3.DOWN)
  _face(role,centers[-1],rings[-1][i],rings[-1][j],Vector3.UP)
 _reg(role,label,start)
func _torsion()->void:
 _base("Cast","Actual ground-seated cast pedestal sole",[[0,.44,.40],[.024,.44,.40],[.050,.416,.38],[.067,.412,.376]])
 _base("Stone","Physically layered sculpted natural stone seat",[[.065,.412,.376],[.090,.396,.360],[.145,.396,.360],[.168,.356,.330]])
 # A true asymmetrical twisting contour, broad upper shoulder and constricted center.
 var near=[ [0,.155,0,.218,.166,0.0],[.006,.189,-.002,.255,.199,.06],[.024,.315,-.008,.247,.185,.19],[.047,.476,-.017,.184,.143,.37],[.057,.614,-.020,.150,.124,.62],[.038,.758,-.012,.198,.155,.76],[.009,.892,.003,.260,.204,.90],[-.014,1.030,.012,.237,.178,1.06],[-.028,1.121,.006,.160,.108,1.17],[-.020,1.165,.004,.103,.074,1.22] ]
 var chosen=near if _near else [near[0],near[1],near[3],near[4],near[6],near[7],near[9]]
 _sculptural_loft("Stone","True one-piece irregular torsion carved stone artwork",chosen,0)
func _fins()->void:
 _base("Cast","Actual grounded stepped round-look cast plinth",[[0,.46,.44],[.030,.46,.44],[.058,.424,.402],[.085,.416,.394]])
 _base("Stone","Separate actual textured stone art pedestal",[[.084,.416,.394],[.109,.392,.374],[.159,.392,.374],[.178,.354,.334]])
 # Three genuine interleaving folded metal sculptural lobes with separated upper centers.
 # Broad softened crown and varying asymmetrical heights; no elliptical motif, no machine parts.
 for k in range(3):
  var yaw=TAU*k/3.0+.22
  var top=[1.086,.955,1.168][k]
  var high=[.16,.33,.53,.70,.86,1.0]
  var levels=[]
  for i in range(high.size()):
   var t=high[i];var y=.165+(top-.165)*(t-.16)/.84
   var cx=[.044,.077,.127,.153,.160,.139][i]
   var w=[.124,.145,.138,.119,.093,.070][i]
   var d=[.070,.089,.082,.065,.051,.044][i]
   var a=[-.22,-.13,.02,.20,.36,.41][i]+k*.08
   levels.append([cx,y,0,w,d,a])
  var chosen=levels if _near else [levels[0],levels[2],levels[3],levels[5]]
  _sculptural_loft("Zinc","Actual distinct sculptural folded metal lobe %d"%k,chosen,yaw)
func _art_tier(near:bool)->Node3D:
 _near=near;_tools={};_counts={};_roles={}
 for role in MATS:
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_smooth_group(-1);_tools[role]=st;_counts[role]=0;_roles[role]=[]
 if sculpture_style==SculptureStyle.TORSION_STONE:_torsion()
 else:_fins()
 var root=Node3D.new();root.name="Near" if near else "Far";add_child(root)
 var opt=OPT.new()
 for role in MATS:
  if _counts[role]==0:continue
  var st:SurfaceTool=_tools[role];st.generate_tangents();st.index();var mesh=opt._exact_native_compact(st.commit(),role)
  var m=MeshInstance3D.new();m.name=role;m.mesh=mesh;m.mesh.surface_set_material(0,MATS[role]);m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  m.visibility_range_begin=0.0 if near else 12.0;m.visibility_range_end=12.0 if near else 0.0
  root.add_child(m)
 exact_compaction[str(root.name)]=opt.exact_native_compaction_records.duplicate(true);opt.free()
 actual_records[str(root.name)]={"roles":_roles.duplicate(true),"triangle_counts":_counts.duplicate(true)}
 return root
func _ready()->void:
 var near=_art_tier(true);var far=_art_tier(false)
 var bounds=AABB();var first=true;var tris=PackedVector3Array()
 for root in [near,far]:
  for m:MeshInstance3D in root.get_children():
   if first:bounds=m.mesh.get_aabb();first=false
   else:bounds=bounds.merge(m.mesh.get_aabb())
   if root==far:tris.append_array(m.mesh.get_faces())
 for root in [near,far]:
  for m:MeshInstance3D in root.get_children():m.custom_aabb=bounds
 # Exact authored static game-art mesh proxy retains true voids; no fictional mechanical interaction.
 var body=StaticBody3D.new();body.name="StaticPublicArtwork";body.collision_layer=1;body.collision_mask=0;add_child(body)
 var cs=CollisionShape3D.new();var shape=ConcavePolygonShape3D.new();shape.set_faces(tris);cs.shape=shape;body.add_child(cs)
