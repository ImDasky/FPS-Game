extends SceneTree
# Native checks against the actual installed R1 and R3 game assets; no loader mocks.
var ok:Array=[]; var bad:Array=[]
func ck(v:bool,msg:String)->void:
    if v:ok.append(msg)
    else:bad.append(msg);push_error(msg)
func _initialize()->void:call_deferred("run")
func digest_faces(mesh:Mesh)->Dictionary:
    var total:=0;var lo:=100000.;var hi:=0.;var stats:=[]
    for sid in mesh.get_surface_count():
        var a:=mesh.surface_get_arrays(sid);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
        for j in range(0,ix.size(),3):
            var v0:Vector3=v[ix[j]];var v1:Vector3=v[ix[j+1]];var v2:Vector3=v[ix[j+2]]
            if maxf(absf(v0.x),maxf(absf(v1.x),absf(v2.x)))>.00004:continue
            for pair:Array in [[0,1],[1,2],[2,0]]:
                var i:int=ix[j+pair[0]];var k:int=ix[j+pair[1]]
                if absf(v[i].z-v[k].z)>.00003 or absf(v[i].y-v[k].y)<.17:continue
                var rate:=absf(uv[i].y-uv[k].y)*1750./absf(v[i].y-v[k].y)
                lo=minf(lo,rate);hi=maxf(hi,rate);total+=1;stats.append(rate);break
    stats.sort()
    return {"native_lower_triangles":total,"min_px_per_m":lo,"max_px_per_m":hi,"median_px_per_m":stats[int(stats.size()/2)] if stats else -1.}
func run()->void:
    var host:=Node3D.new();root.add_child(host)
    var pr=load("res://kit/r1/production/PF_URB_BurnetGraniteRepair_4m.tscn")
    var pc=load("res://kit/r3/production/PF_URB_BurnetGraniteRepair_MetricFront_4m.tscn")
    ck(pr is PackedScene and pc is PackedScene,"both actual playable-size source prefabs load")
    if not pc or not pr:quit(1);return
    var r=pr.instantiate();var c=pc.instantiate();c.position.x=2.;host.add_child(r);host.add_child(c);var tiers={}
    for tier in ["Near","Far"]:
        var n=r.get_node(tier+"/OriginalGranite");var q=c.get_node(tier+"/OriginalGranite")
        var r1:=digest_faces(n.mesh);var r3:=digest_faces(q.mesh);tiers[tier]={"old_negative_control":r1,"candidate":r3}
        var ct=878 if tier=="Near" else 354
        ck(r1.native_lower_triangles==ct and r3.native_lower_triangles==ct,tier+" both actual import face sets cover all "+str(ct)+" extended side triangles")
        ck(r1.min_px_per_m>353. and r1.max_px_per_m<372.,tier+" original actual stretch fails 1024 target")
        ck(r3.min_px_per_m>1012. and r3.max_px_per_m<1036.,tier+" actual native corrected vertical metric source density")
        ck(n.material_override==q.material_override and n.mesh!=q.mesh,tier+" original real granite material shared; genuinely changed mesh loaded")
        ck(n.visibility_range_begin==q.visibility_range_begin and n.visibility_range_end==q.visibility_range_end,tier+" original distance range intact")
        for part in ["SeamsAndActualMortarSeat","IndividuallyCroppedInsert"]:
            var aa=r.get_node(tier+"/"+part);var bb=c.get_node(tier+"/"+part)
            ck(aa.mesh==bb.mesh and aa.material_override==bb.material_override and aa.position==bb.position,tier+" shared original "+part+" no duplicate or displacement")
    var rel="OriginalCurbWalkGrade/CurbBoundsNotMicroFracture";ck(r.get_node(rel).shape==c.get_node(rel).shape,"same original convex grade, no new collision")
    var f:=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"godot":Engine.get_version_info().string,"checks":ok,"fails":bad,"tier":tiers,"scope":"Actual native Godot import and receiver inheritance, not GPU rendering, game integration, or aesthetic approval."}));f.close();print("NATIVE FRONT METRIC ",ok.size()," ",bad," ",tiers);host.free();quit(int(not bad.is_empty()))
