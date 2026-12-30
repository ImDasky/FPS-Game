extends "res://civic-polygon-building-drafts/polygon_building_family.gd"
## Two new distant-only city art silhouettes on the existing editable polygon/LOD/verified encoded-compaction recipe.
## No usable building, real structural design or functional civil equipment.
func _merge_samples(label:String,prior:Dictionary)->void:
 var new_records=actual_bay_samples.duplicate(true)
 actual_bay_samples=prior.duplicate(true)
 for k in new_records:actual_bay_samples[label+"-"+k]=new_records[k]
func _wing(a:float,b:float,tag:String)->void:
 var p=PackedVector2Array([Vector2(a,-3.0),Vector2(b,-3.0),Vector2(b,3.0),Vector2(a,3.0)])
 var prev=actual_bay_samples.duplicate(true);actual_bay_samples={}
 _polycourse("Stone",tag+" separate molded true physical plinth",p,[[0,1.014],[.16,1.014],[.34,1.007],[.48,1.0]])
 _edge_bays(p,[2,3,2,3],[.48,3.28,6.08,9.02],tag)
 _merge_samples(tag,prev)
 # Near chamfered adjacent bay returns leave a measured center-butt void. Real overlapping
 # solid narrow articulated dividing pilaster closes it in both tiers; no altered ray or threshold.
 for z in [-3.0,3.0]:
  _place("Stone",tag+" physical center bay butt-joint pilaster",Vector3((a+b)*.5,(.48+9.02)*.5,z),Vector3(.20,9.02-.48,.23))
 _polycourse("Stone",tag+" actual projecting dimensional top course",p,[[8.98,1.002],[9.08,1.018],[9.24,1.018],[9.37,1.006]])
 _polycourse("Zinc",tag+" separately shaped physical roof volume",p,[[9.36,1.006],[9.53,1.006],[9.75,.986]])
func _corner()->void:
 # Twin distinctly detached plinths, connected only by high blind picturesque gallery.
 _wing(-7.0,-2.30,"Left wing")
 _wing(2.30,7.0,"Right wing")
 var bridge=PackedVector2Array([Vector2(-2.57,-1.16),Vector2(2.57,-1.16),Vector2(2.57,1.16),Vector2(-2.57,1.16)])
 _polycourse("Stone","Actual vertically separated scenic overhead gallery underside",bridge,[[4.62,1.0],[4.74,1.026],[4.90,1.026],[5.02,1.0]])
 # Only exposed long gallery fronts receive blind recesses, because end faces visually continue into wings.
 for side in [0,2]:
  var yaw=PI*.5*side
  for j in range(3):
   var c=-5.14*.5+(j+.5)*5.14/3.0
   var cell=5.14/3.0;var ap=cell*.48
   _bay("Cast","Actual raised gallery face physical blind bay",yaw,c,5.02,cell,1.90,1.16,ap,.37,1.48)
   if j==0:
    actual_bay_samples["Gallery-"+str(side)]={"yaw":yaw,"center":c,"front":1.16,"height":5.02+(.37+1.48)*.5,"inside_x":c+ap*.30,"outside_x":c+ap*.5+(cell-ap)*.20}
 _polycourse("Stone","Actual connected gallery articulated top course",bridge,[[6.92,1.001],[7.04,1.036],[7.18,1.036],[7.25,1.0]])
 _polycourse("Zinc","Distinct physically raised closed gallery top",bridge,[[7.25,1.0],[7.43,1.0],[7.58,.965]])
 # Fictional civic roof-top forms on each separate wing, no mechanical system.
 for x in [-4.70,4.70]:
  _place("Stone","Small layered ornamental roof lantern",Vector3(x,9.88,-.62),Vector3(1.58,.55,1.45))
  _place("Zinc","Projecting lantern cap relief",Vector3(x,10.18,-.62),Vector3(1.76,.13,1.64))
func _crescent_poly()->PackedVector2Array:
 var p=PackedVector2Array();var n=8
 for i in range(n+1):
  var a=lerpf(-deg_to_rad(56.0),deg_to_rad(56.0),float(i)/n)
  p.append(Vector2(5.2*sin(a),5.2*cos(a)))
 for i in range(n,-1,-1):
  var a=lerpf(-deg_to_rad(56.0),deg_to_rad(56.0),float(i)/n)
  p.append(Vector2(9.2*sin(a),9.2*cos(a)))
 return p
func _court()->void:
 # Genuine 8-facet swept annular street elevation and shaped, open central negative space.
 # Physical segmented windows face outward/inward, usable only as distant facade art.
 var p=_crescent_poly()
 _polycourse("Stone","Swept annular-sector physically molded street plinth",p,[[0,1.012],[.13,1.012],[.32,1.004],[.48,1.0]])
 var cnt=[];for i in range(p.size()):cnt.append(2 if i==8 or i==17 else 1)
 _edge_bays(p,cnt,[.48,3.15,5.82,8.49],"Crescent")
 _polycourse("Stone","Actual arcuate layered facade cornice following native footprint",p,[[8.45,1.003],[8.55,1.018],[8.73,1.018],[8.84,1.006]])
 _polycourse("Zinc","Actual curved annular roof cap, no filled central disk",p,[[8.84,1.006],[9.02,1.006],[9.20,.992]])
 # Distinct repeated but locally formed radial roof brow over three real outer bays.
 for i in [2,4,6]:
  var a=lerpf(-deg_to_rad(56.0),deg_to_rad(56.0),float(i)/8.0)
  _place("Stone","Actual attached slender radial upper pilaster",Vector3(0,6.40,9.12),Vector3(.14,3.78,.33),a)
  _place("Stone","Physical small radial sculpted termination cap",Vector3(0,8.45,9.10),Vector3(.27,.17,.42),a)
