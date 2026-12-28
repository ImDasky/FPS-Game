extends SceneTree
var good:Array=[];var bad:Array=[]
func ck(x:bool,s:String)->void:
    if x:good.append(s)
    else:bad.append(s);push_error(s)
func _initialize()->void:call_deferred("run")
func cast(f:PackedVector3Array,h:float,t:float,front:bool)->float:
    var out=10. if front else -10.
    for i in range(0,f.size(),3):
        var a=f[i];var b=f[i+1];var c=f[i+2];var ax=a.y if front else a.x;var bx=b.y if front else b.x;var cx=c.y if front else c.x;var ay=-a.z;var by=-b.z;var cy=-c.z
        if h<minf(ax,minf(bx,cx))-.0000002 or h>maxf(ax,maxf(bx,cx))+.0000002 or t<minf(ay,minf(by,cy))-.0000002 or t>maxf(ay,maxf(by,cy))+.0000002:continue
        var den=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if absf(den)<1e-13:continue
        var u=((h-ax)*(cy-ay)-(t-ay)*(cx-ax))/den;var v=((bx-ax)*(t-ay)-(by-ay)*(h-ax))/den
        if u<-.000025 or v<-.000025 or u+v>1.000025:continue
        var hit=(a.x+u*(b.x-a.x)+v*(c.x-a.x))if front else(a.y+u*(b.y-a.y)+v*(c.y-a.y));out=minf(out,hit)if front else maxf(out,hit)
    return out
func run()->void:
    var host:=Node3D.new();root.add_child(host);var p=load("res://kit/r3/production/PF_URB_BurnetGraniteRepair_MetricFront_4m.tscn");var q=load("res://kit/r4/production/PF_URB_BurnetGraniteRepair_Bedded_4m.tscn");ck(p is PackedScene and q is PackedScene,"actual R3 and R4 prefabs load")
    if not p or not q:quit(1);return
    var r=p.instantiate();var n=q.instantiate();var off=q.instantiate();off.include_recessed_returns=false;host.add_child(r);host.add_child(n);host.add_child(off);n.position.x=1.;off.position.x=3.;var tiers={}
    for tier in ["Near","Far"]:
        var joint=n.get_node(tier+"/RecessedMortarReturns");var j:PackedVector3Array=joint.mesh.get_faces();var base=PackedVector3Array()
        ck(j.size()==(1380 if tier=="Near"else 396)*3,tier+" three complete new positive-volume return meshes retain all triangles");ck(not off.has_node(tier+"/RecessedMortarReturns"),tier+" negative control actually removes pointing only")
        for name in ["OriginalGranite","IndividuallyCroppedInsert","SeamsAndActualMortarSeat"]:
            var a=r.get_node(tier+"/"+name);var b=n.get_node(tier+"/"+name);ck(a.mesh==b.mesh and a.material_override==b.material_override and a.transform==b.transform,tier+" shared original "+name);base.append_array(a.mesh.get_faces())
        ck(joint.material_override==r.get_node(tier+"/SeamsAndActualMortarSeat").material_override,tier+" exact authentic original mortar reused")
        var roc:PackedVector3Array=r.get_node(tier+"/OriginalGranite").mesh.get_faces();var stone:PackedVector3Array=r.get_node(tier+"/IndividuallyCroppedInsert").mesh.get_faces()
        var oldx=[];var newx=[];var oldy=[];var newy=[];var sets=[];var xs=0;var ys=0;var backs=0;var inside=0
        for side in [[1.759,1.],[1.909,-1.]]:
            var ct=float(side[0]);var sg=float(side[1]);var tt=ct+sg*.00093
            for h in [.066,.0673,.0686,.0699,.0712,.0725]:
                var u=cast(base,h,tt,true);var v=cast(j,h,tt,true);oldx.append(u);newx.append(v);if u>=.09 and v>.0007 and v<.0025:xs+=1
            for x in [.0083,.0147,.0201,.0317,.045,.071,.087]:
                var u=cast(base,x,tt,false);var v=cast(j,x,tt,false);var s=minf(cast(roc,x,ct-.00012*sg,false),cast(stone,x,ct+.00195*sg,false))-v;oldy.append(u);newy.append(v);sets.append(s);if u<=.065 and s>.00055 and s<.004 and v>.084:ys+=1
        for k in 9:
            var tt=1.771+k*.0155;var a=cast(base,.0933,tt,false);var b=cast(j,.0933,tt,false);if a<.067 and b>.095 and b<.0994:backs+=1
            if cast(j,.048,tt,false)<0.:inside+=1
        ck(xs==12,tier+" 12 deep old voids now have real recessed front faces")
        ck(ys==14,tier+" 14 top joints filled below both real adjacent rocks, above original deep bed")
        ck(backs==9 and inside==9,tier+" genuinely fitted rear bed and untouched insert interior")
        tiers[tier]={"before_front_x_m":oldx,"after_front_x_m":newx,"before_top_m":oldy,"after_top_m":newy,"source_to_bed_setback_m":sets,"verified_front":xs,"verified_top":ys,"back":backs,"protected_interior":inside}
    var col="OriginalCurbWalkGrade/CurbBoundsNotMicroFracture";ck(r.get_node(col).shape==n.get_node(col).shape and r.get_node(col).transform==n.get_node(col).transform,"exact R3 collision stays unchanged")
    var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"D-CURB-006 R4 inspection","scope":"Native geometry in detached real receiver; not GPU, structural certification or final art.","engine":Engine.get_version_info().string,"checks":good,"fails":bad,"tiers":tiers}));f.close();print("MORTAR RETURN ",good.size()," failures ",bad);host.free();quit(int(not bad.is_empty()))
