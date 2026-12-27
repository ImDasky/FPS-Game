extends SceneTree
const D="res://assets/map001/architecture/A-INT-006/"
var errs:Array=[];var rows:Array=[];var detail:Dictionary={}
func ch(n:String,p:bool,v:Variant=null):
 rows.append({"name":n,"pass":p,"v":v})
 if not p:errs.append(n)
func rings(m:Mesh)->Array:
 var f:PackedVector3Array=m.get_faces();var out:Array=[]
 for i in range(0,f.size(),3):
  if maxf(maxf(absf(f[i].z-.1112),absf(f[i+1].z-.1112)),absf(f[i+2].z-.1112))<.000001:
   out.append(PackedVector2Array([Vector2(f[i].x,f[i].y),Vector2(f[i+1].x,f[i+1].y),Vector2(f[i+2].x,f[i+2].y)]))
 return out
func area(aa:Array)->float:
 var f:=0.
 for t in aa:f+=abs((t[1]-t[0]).cross(t[2]-t[0]))*.5
 return f
func hit(aa:Array,p:Vector2)->bool:
 for t in aa:
  if Geometry2D.is_point_in_polygon(p,t):return true
 return false
func _initialize():go.call_deferred()
func go():
 for variant in ["","_LOD1"]:
  var id="Near" if variant=="" else "Far"
  var g=load(D+"SM_URB_PolishedMirrorFrontSheet"+variant+"_006.obj") as Mesh
  var s=load(D+"SM_URB_SealedBackSilver"+variant+"_006.obj") as Mesh
  var w=load("res://controls/SM_URB_PolishedMirrorFrontSheet"+variant+"_006.obj") as Mesh
  if not(g and w and s):ch(id+" all sources load",false);continue
  var gr=rings(g);var sr=rings(s);var wrong=rings(w)
  var ag=area(gr);var al=area(sr);var aw=area(wrong)
  ch(id+" real native exposed glass band, not full false optical surface",ag>.00080 and ag<.00095,ag)
  ch(id+" real opaque silver film covers entire centre",al>1.048 and al<1.049,al)
  ch(id+" old double cap negative is truly wrong geometrically",aw>1.049 and aw<1.050,aw)
  ch(id+" area stencil, independent native triangles close all of original glass rear",abs(aw-al-ag)<.0000025,aw-al-ag)
  ch(id+" glass thickness unchanged",abs(g.get_aabb().size.z-.0061)<.000005,g.get_aabb().size.z)
  var singles:=0;var doubles:=0;var n_pad:=0;var er=0
  for i in range(41):
   for j in range(27):
    var p=Vector2(1.34+1.32*i/40.,1.032+.734*j/26.)
    var silver=hit(sr,p)
    if silver and not hit(gr,p):singles+=1
    if silver and hit(wrong,p):doubles+=1
  for tri in gr:
   var point:Vector2=(tri[0]+tri[1]+tri[2])/3.
   if hit(gr,point) and not hit(sr,point):er+=1
  ch(id+" 1107 real native centre positions = one interface",singles==1107,singles)
  ch(id+" historical extra glass cap doubles all 1107",doubles==1107,doubles)
  ch(id+" exposed return triangle centroids are not overcoated",er==gr.size(),[er,gr.size()])
  detail[id]={"covered_m2":al,"edge_m2":ag,"original_m2":aw,"silver_face_count":sr.size(),"annulus_face_count":gr.size()}
 var f=FileAccess.open(OS.get_environment("DOVEBANK_OPTICS_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-INT-006 R4.1 single actual native interface","engine":Engine.get_version_info().string,"scope":"Godot 4.8 CPU arrays from actual engine imports; not Godot graphical output","results":rows,"failed":errs,"native_surface":detail},"  ")+"\n");f.close()
 print("DOVEBANK_NATIVE_FILM ",rows.size()," FAILED ",errs);quit(0 if errs.is_empty() else 4)
