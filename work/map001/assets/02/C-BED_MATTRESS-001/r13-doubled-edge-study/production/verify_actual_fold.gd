extends SceneTree
const P="res://Map001/Props/C-BED_MATTRESS-001/PF_MereResidentialSingle.tscn"
func heights(tris:PackedVector3Array,x:float,z:float)->Array[float]:
 var ans:Array[float]=[]
 for i in range(0,tris.size(),3):
  var a=tris[i]*1000.;var b=tris[i+1]*1000.;var c=tris[i+2]*1000.
  if x<minf(a.x,minf(b.x,c.x)) or x>maxf(a.x,maxf(b.x,c.x)) or z<minf(a.z,minf(b.z,c.z)) or z>maxf(a.z,maxf(b.z,c.z)):continue
  var u=b-a;var v=c-a;var det=u.x*v.z-u.z*v.x
  if absf(det)<.00001:continue
  var p=x-a.x;var q=z-a.z;var s=(p*v.z-q*v.x)/det;var t=(u.x*q-u.z*p)/det
  if s>=-.00001 and t>=-.00001 and s+t<=1.00001:ans.append(a.y+s*u.y+t*v.y)
 ans.sort();var raw:Array[float]=[]
 for h in ans:
  if raw.is_empty() or h-raw[-1]>.03:raw.append(h)
 return raw
func _initialize():call_deferred("run")
func run():
 var args=OS.get_cmdline_user_args();var control=args.size()>1 and args[1]=="control"
 var bed=load(P).instantiate();get_root().add_child(bed);var fail=[];var rows={}
 for lv in ["Near","Far"]:
  var faces=bed.get_node(lv+"_blanket").mesh.get_faces();var four=0;var probes=0;var flat=0;var max_air=0.;var min_t=999.;var max_t=0.;var body_only=0
  for x in [-327.41,-263.12,-199.73,-125.33,-41.11,51.43,137.17,211.79,307.59]:
   for i in range(29):
    var h=heights(faces,x,155.29+i*4.7);probes+=1
    if h.size()==4:
     four+=1;var t=h[3]-h[2];min_t=minf(min_t,t);max_t=maxf(max_t,t);max_air=maxf(max_air,h[2]-h[1])
    elif h.size()==2:body_only+=1
   for z in [313.21,373.47,433.79,500.19]:
    if heights(faces,x,z).size()==2:flat+=1
  rows[lv]={"meridian_probes":probes,"real_four_cross_sections":four,"single_sheet_sections":body_only,"flatter_control_sections":flat,"largest_open_under_hem_mm":max_air,"outer_layer_thickness_mm":[min_t,max_t] if four else []}
  if control:
   if four!=0 or flat!=36:fail.append(lv+" negative control unexpectedly carries doubled geometry")
  else:
   if four<50 or max_air<1.2 or min_t<.65 or max_t>2.5 or flat!=36:fail.append(lv+" missing/underseated actual rolled edge")
 var j={"scope":"Direct actual imported Godot vertices in millimetres, not renderer pixels. Control is the same correctly wrapped tablecloth/mattress without the later doubled band. Static asset only.","expected_known_control":control,"passed":fail.is_empty(),"failures":fail,"engine":Engine.get_version_info().string,"native_sections":rows}
 if args.size()>0:
  var f=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(j,"  ")+"\n");f.close()
 print("NATIVE_FABRIC_FOLD ",JSON.stringify(j));bed.free();quit(0 if fail.is_empty() else 3)
