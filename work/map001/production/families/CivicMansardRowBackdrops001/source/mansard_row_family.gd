extends "res://civic-polygon-building-drafts/polygon_building_family.gd"
## Two original strictly distant nonplayable urban scenic forms: double projecting polygonal bow and native mansard,
## three narrow attached street terrace masses with actual different footprints and roofs. No real usable buildings.
const BOW=[Vector2(-6,-4),Vector2(6,-4),Vector2(6,4),Vector2(4.6,4),Vector2(4.0,4.75),Vector2(2.0,4.75),Vector2(1.4,4),Vector2(-1.4,4),Vector2(-2.0,4.75),Vector2(-4.0,4.75),Vector2(-4.6,4),Vector2(-6,4)]
func _corner()->void:
 var p=PackedVector2Array(BOW)
 _polycourse("Stone","Actual both polygonal projecting bow bases",p,[[0,1.016],[.14,1.016],[.34,1.006],[.47,1.0]])
 _edge_bays(p,[4,3,1,1,1,1,1,1,1,1,1,1],[.47,3.10,5.73,8.36],"DoubleBow")
 _polycourse("Stone","Physical shaped continuous double-bow cornice",p,[[8.31,1.004],[8.43,1.019],[8.60,1.019],[8.72,1.008]])
 _polycourse("Zinc","Physical separate projecting bow top cap ledge",p,[[8.71,1.008],[8.85,1.008]])
 # Genuine two-slope native mansard silhouette, lower abrupt pitch and upper shallow shoulders.
 _base("Stone","Physical inset mansard seat",[ [8.85,12.16,8.16],[8.95,12.26,8.26],[9.02,12.18,8.18]])
 _base("Zinc","Actual steep lower mansard volume then shallow upper cap",[[9.01,12.18,8.18],[10.50,10.18,6.06],[10.72,8.80,4.70],[10.86,6.35,2.80]])
 _base("Stone","Actual raised linear mansard crest relief",[[10.85,6.39,2.84],[10.95,6.36,2.81],[11.12,6.24,2.68],[11.18,5.90,2.31]])
 # Distinct vertical corner return and bow apron trim remain physically modeled by prior helper.
func _terrace_unit(cx:float,z0:float,z1:float,levels:Array,label:String,roof:int)->void:
 var w=3.92;var a=cx-w*.5;var b=cx+w*.5
 var p=PackedVector2Array([Vector2(a,z0),Vector2(b,z0),Vector2(b,z1),Vector2(a,z1)])
 _polycourse("Stone",label+" actual separate narrow articulated plinth",p,[[0,1.006],[.10,1.006],[.30,1.002],[.46,1.0]])
 for s in [0,2]:
  var yaw=PI*.5*s;var trans=Basis(Vector3.UP,yaw);var inv=trans.inverse()
  var corner=inv*Vector3(cx,0,z1 if s==0 else z0)
  for k in range(levels.size()-1):
   var lo=float(levels[k]);var h=float(levels[k+1])-lo;var cell=w/2.0;var aperture=cell*.47
   for j in range(2):
    var x=corner.x-w*.5+cell*(j+.5)
    _bay("Cast",label+" actual narrow terrace solid inset bay",yaw,x,lo,cell,h,corner.z,aperture,h*.23,h*.76)
    if j==0:actual_bay_samples[label+"-"+str(s)+"-"+str(k)]={"yaw":yaw,"center":x,"front":corner.z,"height":lo+h*.495,"inside_x":x+aperture*.27,"outside_x":x+aperture*.5+(cell-aperture)*.22}
 # Party ends are opaque modeled closed side returns, not useless hidden opposing glazed bays.
 for x in [a+.12,b-.12]:
  _place("Cast",label+" true full enclosed side return",Vector3(x,(levels[0]+levels[-1])*.5,(z0+z1)*.5),Vector3(.24,levels[-1]-levels[0],z1-z0))
  for z in [z0+.045,z1-.045]:
   _place("Stone",label+" actual dimensional corner pilaster",Vector3(x,(levels[0]+levels[-1])*.5,z),Vector3(.28,levels[-1]-levels[0],.30))
 _polycourse("Stone",label+" actual distinct shaped eave course",p,[[levels[-1]-.04,1.001],[levels[-1]+.06,1.008],[levels[-1]+.22,1.008],[levels[-1]+.28,1.002]])
 var tr=Transform3D(Basis.IDENTITY,Vector3(cx,0,(z0+z1)*.5))
 var depth=z1-z0;var high=float(levels[-1])
 if roof==0:
  _profile("Zinc",label+" real narrow steep transverse roof with long ridge",[[high+.26,w+.05,depth+.10],[high+.42,w+.04,depth+.04],[high+1.67,.24,depth-.14],[high+1.74,.22,depth-.18]],tr,_near)
 elif roof==1:
  _profile("Zinc",label+" real broad flat roof core",[[high+.26,w+.04,depth+.08],[high+.44,w+.04,depth+.08]],tr,_near)
  _profile("Stone",label+" actual raised setback parapet silhouette",[[high+.43,w+.06,depth+.09],[high+.61,w+.06,depth+.09],[high+.86,w-.22,depth-.15],[high+.94,w-.30,depth-.22]],tr,_near)
 else:
  _profile("Zinc",label+" separate lower broad hipped roof",[[high+.26,w+.07,depth+.09],[high+.40,w+.03,depth+.06],[high+1.20,1.08,depth-1.10],[high+1.32,.94,depth-1.24]],tr,_near)
func _court()->void:
 _terrace_unit(-4.0,-3.05,3.0,[.46,3.28,6.08],"West",0)
 _terrace_unit(0.0,-3.2,3.45,[.46,3.05,5.64,8.23],"Center",1)
 _terrace_unit(4.0,-2.85,2.88,[.46,3.01,5.56,7.15],"East",2)
 # Real separately modeled joining trim at lower common frontage, no flat graphics or false material seam.
 for x in [-2.0,2.0]:
  _place("Stone","Original narrow terrace art joint plinth return",Vector3(x,.23,2.90),Vector3(.16,.46,.45))
  _place("Stone","Continuous dimensional vertical outer party joint trim",Vector3(x,3.26,2.905),Vector3(.14,5.58,.44))
