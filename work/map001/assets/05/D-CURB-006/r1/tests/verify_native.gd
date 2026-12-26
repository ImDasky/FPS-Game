extends SceneTree
var ok:Array=[];var fails:Array=[]
func ck(b:bool,s:String)->void:
    if b:ok.append(s)
    else:fails.append(s);push_error(s)
func _initialize()->void:call_deferred("go")
func db(path:String):return JSON.parse_string(FileAccess.get_file_as_string(path))
func hx(b:PackedByteArray)->String:
    var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func cast(m:MeshInstance3D,tree:TriangleMesh,p:Vector3,q:Vector3)->Dictionary:
    var hit:=tree.intersect_segment(m.to_local(p),m.to_local(q))
    if hit.size()>0:hit.position=m.to_global(hit.position)
    return hit
func vertical(m:MeshInstance3D,d:TriangleMesh,x:float,t:float,offset:float=0.,below:bool=false)->Dictionary:
    var high:=Vector3(x+offset,.249,-t);var low:=Vector3(x+offset,-.152,-t);return cast(m,d,low,high)if below else cast(m,d,high,low)
func endset(mesh:Mesh,s:int,z:float)->Array:
    var ar=mesh.surface_get_arrays(s);var a=ar[Mesh.ARRAY_VERTEX];var q:=[]
    for p:Vector3 in a:
        if absf(p.z-z)>.000025:continue
        var xy:=Vector2(p.x,p.y);var unique:=true
        for u:Vector2 in q:
            if xy.distance_to(u)<.000019:unique=false;break
        if unique:q.append(xy)
    return q
func distance2(a:Array,b:Array)->float:
    var best:=0.;for p:Vector2 in a:
        var sep:=9.
        for q:Vector2 in b:sep=minf(sep,q.distance_to(p))
        best=maxf(best,sep)
    return best
func go()->void:
    var dest=OS.get_cmdline_user_args()[0];var geom=db("res://actual-parametric-geometry.json");var d=geom.dimensions;var atlas=db("res://registered-original-granite-atlas.json");var tol:=.00010
    var L:float=d.old_front_pocket_t_m[0];var R:float=d.old_front_pocket_t_m[1];var host:=Node3D.new();root.add_child(host)
    var a:=load("res://art/PF_URB_BurnetGraniteRepair_4m.tscn") as PackedScene;var fixtures=load("res://PF_Map001_GraniteRepair_OldEnds.tscn");ck(a!=null and fixtures!=null,"original production native resource and joined test scene load")
    if not a:quit(1);return
    var room=fixtures.instantiate();host.add_child(room);var p=room.get_node("CentralGraniteRepair");var raised=a.instantiate();raised.owns_collision=false;raised.insert_lift_m=.008;raised.position.x=3.;host.add_child(raised)
    var removed=a.instantiate();removed.include_insert=false;removed.owns_collision=false;removed.position.x=6.;host.add_child(removed);ck(not removed.has_node("Near/IndividuallyCroppedInsert"),"negative removal is a real production prefab configuration")
    var bad=load("res://D-CURB-001.tscn").instantiate();bad.position=Vector3(10.,0.,4.);host.add_child(bad);var offset=a.instantiate();offset.position=Vector3(10.,0.,-.020);host.add_child(offset)
    var defs={};var tm={}
    for tier:String in ["Near","Far"]:
        var old=p.get_node(tier+"/OriginalGranite") as MeshInstance3D;var bed=p.get_node(tier+"/SeamsAndActualMortarSeat") as MeshInstance3D;var ins=p.get_node(tier+"/IndividuallyCroppedInsert") as MeshInstance3D
        var removed_old=removed.get_node(tier+"/OriginalGranite") as MeshInstance3D;var ri=raised.get_node(tier+"/IndividuallyCroppedInsert") as MeshInstance3D
        var go_=old.mesh.generate_triangle_mesh();var gb=bed.mesh.generate_triangle_mesh();var gi=ins.mesh.generate_triangle_mesh();var samples:=0;var err:=0.;var gap_er:=0.;var ylow:=8.;var yhi:=-8.
        for k in 15:
            var t:float=lerpf(L+.007,R-.007,float(k)/14.)
            for x:float in [.017,.029,.043,.058,.073,.086]:
                var s=vertical(old,go_,x,t);var b=vertical(bed,gb,x,t);var bottom=vertical(ins,gi,x,t,0.,true);var top=vertical(ins,gi,x,t);var a0=vertical(removed_old,go_,x,t,6.);var wrong=vertical(ri,gi,x,t,3.,true)
                if s.size()and b.size()and bottom.size()and top.size()and a0.size()and wrong.size():
                    var sy:float=s.position.y;var by:float=b.position.y;var iy:float=bottom.position.y;var ty:float=top.position.y
                    if absf(sy-.0635)<tol and absf(a0.position.y-sy)<tol and absf(by-.0642)<tol and ty>sy+.030:samples+=1
                    err=maxf(err,absf(by-iy));gap_er=maxf(gap_er,absf((wrong.position.y-by)-.008));ylow=minf(ylow,ty);yhi=maxf(yhi,ty)
        ck(samples==90 and err<tol and gap_er<tol,tier+" 90 true exposed-old-shelf, solid bedding contact and planted +8mm lifted contact rejects")
        var back:=0
        for k in 12:
            var t=lerpf(L+.010,R-.010,k/11.);var so=cast(old,go_,Vector3(.043,.080,-t),Vector3(.156,.080,-t));var si=cast(ins,gi,Vector3(.16,.080,-t),Vector3(.03,.080,-t))
            if so.size()and si.size()and absf(so.position.x-.094)<tol and absf(si.position.x-(.094-.00135))<tol:back+=1
        ck(back==12,tier+" true 1.35mm rear reveal between existing and independently removable stone")
        var emax:=0.;var count:=0;var oldway=room.get_node("OriginalA");var donor=oldway.meshes(oldway.get_node(tier))[0] as MeshInstance3D
        for zz in [0.,-4.]:
            var pool=endset(bed.mesh,0,zz);var original=endset(donor.mesh,1,zz)
            # Native triangulated convex-cap fans carry extra interior vertices on new closed cap, which don't alter its outer envelope.
            var targets:Array=geom.dimensions.original_snap_points_per_terminal;for pair in targets:
                var v0:=Vector2(pair[0],pair[1]);var nerr=distance2([v0],pool);var oerr=distance2([v0],original);emax=maxf(emax,maxf(nerr,oerr))
                if maxf(nerr,oerr)<tol:count+=1
        ck(count==14 and emax<tol,tier+" both original 7-point canonical half-joint silhouettes retained against actual old native curb")
        var totals:=0;var UVcnt:=0;var UVmax:=0.;var tmps={}
        for pair in [[old,"OldWorkedGranite"],[ins,"CroppedDutchman"],[bed,"SeatedJoints"]]:
            var mi:MeshInstance3D=pair[0];var key=pair[1]+"-"+tier;var arr=mi.mesh.surface_get_arrays(0);var poss:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV];var idx=arr[Mesh.ARRAY_INDEX];var tan=arr[Mesh.ARRAY_TANGENT];tmps[pair[1]]=idx.size()/3;totals+=idx.size()/3;ck(mi.mesh.get_surface_count()==1 and idx.size()/3==geom[key].triangles and tan.size()==poss.size()*4 and uv.size()==poss.size(),key+" native exact source triangles, tangent, position, UV")
            if pair[0]==bed:continue
            for l in poss.size():
                var v:=poss[l];var n:Vector3=arr[Mesh.ARRAY_NORMAL][l];if n.y<.98 or v.y<.095:continue
                if mi==old and (v.x<.12 or v.x>.18):continue
                if mi==ins and (v.x<.034 or v.x>.087):continue
                var t:float=-v.z;var slot:=12;var ctr:float=(L+R)/2
                if mi==old:
                    var tt:Array=d.existing_sett_boundaries_m;slot=0;while slot<11 and t>float(tt[slot+1]):slot+=1
                    ctr=(float(tt[slot])+float(tt[slot+1]))*.5
                var origin:Array=atlas.selected[slot].atlas_origin_px;var pix:=Vector2(origin[0]+192.+(t-ctr)*1024.,origin[1]+175.+(.089+v.x-.145)*1024.);var seen:=uv[l]*Vector2(1152.,1750.)
                UVmax=maxf(UVmax,pix.distance_to(seen));UVcnt+=1
        ck(UVcnt>100 and UVmax<.88,tier+" actual native UVs address assigned 13 genuine stone cells at original 1024px/m")
        ck(old.material_override==ins.material_override and old.material_override!=bed.material_override,tier+" two roles share single original registered granite atlas; separate working joint material")
        defs[tier]={"support_stations":samples,"max_error_bed_m":err,"wrong8mm_max_error_m":gap_er,"actual_top_range_m":[ylow,yhi],"rear_real_reveals":back,"original_end_tests":count,"worst_snap_distance_m":emax,"triangles":totals,"parts":tmps,"actual_uv_samples":UVcnt,"max_registered_texel_error_px":UVmax}
    for fn:String in ["Color","NormalGL","ORM"]:
        var tx=load("res://art/maps/"+fn+".png") as Texture2D;var im=tx.get_image();if im.is_compressed():im.decompress()
        var nf:=im.get_mipmap_count();im.clear_mipmaps();im.convert(Image.FORMAT_RGB8);var org=Image.load_from_file("res://art/maps/"+fn+".png");org.convert(Image.FORMAT_RGB8);var aaa=im.get_data();ck(aaa==org.get_data()and im.get_size()==Vector2i(1152,1750),fn+" full native decoded target image equals every registered input texel");ck(nf>=10,fn+" actual filtered distance mip chain");tm[fn]={"bytes":aaa.size(),"sha256_rgb":hx(aaa),"native_mips":nf}
    for u in 4:await physics_frame
    var sp=host.get_world_3d().direct_space_state;var joins=0;var gaps=0
    for k in 16:
        var x=lerpf(.012,.189,k/15.);var ref=sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.29,.90),Vector3(x,-.20,.90),1));for zz in [.002,-.002,-3.998,-4.002]:
            var ray=sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.29,zz),Vector3(x,-.20,zz),1));if ray.size()and ref.size()and ref.position.y>.085 and ref.position.y<.1001 and absf(ray.position.y-ref.position.y)<.00008:joins+=1
        if sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x+10.,.29,-.010),Vector3(x+10.,-.20,-.010),1)).is_empty():gaps+=1
    var shp=room.get_node("OriginalA/CurbBody/GradeProfile").shape;ck(p.get_node("OriginalCurbWalkGrade/CurbBoundsNotMicroFracture").shape==shp,"new curb uses identical recovered shared convex native toe profile, not rectangular grade")
    ck(joins==64 and gaps==16,"actual original curb ends + new modular proxy layer 1 contact and true 20mm gap misses")
    var f=FileAccess.open(dest+"/native-granite.json",FileAccess.WRITE);f.store_string(JSON.stringify({"godot":Engine.get_version_info().string,"checks":ok,"fails":fails,"tier":defs,"maps":tm,"seam_grade":joins,"wrong20mm":gaps,"scope":"Detached actual native texture/geometry/placed controls, old original curb end and floor grade. No graphical Godot, target GPU/actual game or civil repair claims."}));f.close();print("GRANITE NATIVE ",ok.size()," ",fails," ",defs," ",tm);host.free();quit(int(not fails.is_empty()))
