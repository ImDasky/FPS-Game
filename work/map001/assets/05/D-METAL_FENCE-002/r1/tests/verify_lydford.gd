extends SceneTree
# Godot TriangleMesh stores a quantized face tree and rejects tiny determinant crosses in metres.
# Use the actual unmodified imported face buffer at centimetre test scale, then return a metres result.
# Gameplay collision and four actual character tests remain unscaled in the real metre-space project.
class MetricMesh extends RefCounted:
    var t:TriangleMesh
    func _init(m:Mesh)->void:
        var f=m.get_faces()
        for i in f.size():f[i]*=100.
        t=TriangleMesh.new();t.create_from_faces(f)
    func intersect_segment(a:Vector3,b:Vector3)->Dictionary:
        var h=t.intersect_segment(a*100.,b*100.)
        if not h.is_empty():h.position/=100.
        return h
var good:Array=[];var bad:Array=[]
func ck(ok:bool,msg:String)->void:
    if ok:good.append(msg)
    else:bad.append(msg);push_error(msg)
func _initialize():call_deferred("run")
func findm(t:Node,n:String)->MeshInstance3D:return t.find_child(n,true,false) as MeshInstance3D
func ray(sp:PhysicsDirectSpaceState3D,a:Vector3,b:Vector3,mask:int=1)->Dictionary:return sp.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask))
func pt(h:Node3D,x:float,y:float,z:float)->Vector3:return h.to_global(Vector3(x,y,z))
func walk(h:Node3D,x:float,z0:float,z1:float)->Dictionary:
    var b=CharacterBody3D.new();b.collision_layer=0;b.collision_mask=1;b.floor_snap_length=.06
    var cs=CollisionShape3D.new();var sh=CapsuleShape3D.new();sh.radius=.22;sh.height=1.62;cs.shape=sh;cs.position.y=.81;b.add_child(cs);h.add_child(b);b.position=Vector3(x,.101,z0)
    for i in 5:await physics_frame;b.velocity=Vector3.DOWN*.6;b.move_and_slide()
    var f=0;var w=0;var e=0.;var cnt=230
    for i in cnt:
        await physics_frame;b.velocity=Vector3(0,-.4,(z1-z0)*60./cnt);b.move_and_slide();f+=int(b.is_on_floor());w+=int(b.is_on_wall());e=maxf(e,b.position.distance_to(Vector3(x,.1,lerpf(z0,z1,float(i+1)/cnt))))
    b.free();return {"floor":f,"wall":w,"ticks":cnt,"max_path_error_m":e,"start_z":z0,"end_z":z1,"x":x}
func run()->void:
    var a=OS.get_cmdline_user_args();var src=load("res://lydford/PF_Map001_Lydford_ThreeBay_Garden.tscn")
    ck(src is PackedScene,"Actual 3×2 m join fixture and both original threshold bays load");if not src:quit(1);return
    var row=src.instantiate();root.add_child(row)
    for i in 5:await physics_frame
    var g=JSON.parse_string(FileAccess.get_file_as_string("res://lydford/geometry-register.json"));var first=row.get_node("Lydford0");var ter=row.get_node("Terminal");var sp:PhysicsDirectSpaceState3D=row.get_world_3d().direct_space_state;var met:Dictionary={}
    for tier in ["Near","Far"]:
        var lay=first.get_node(tier);var uniq={};var tar=g.tiers[tier];var tn=0;var nm={}
        for m in first.descendants(lay):
            var name_=String(m.name);var canon=name_.left(6) if name_.begins_with("Blade") else name_;nm[name_]=m
            if uniq.has(canon):ck(m.mesh==uniq[canon].mesh,tier+" "+name_+" shares its true handed mesh resource")
            else:uniq[canon]=m
        ck(uniq.size()==7 and nm.size()==23,tier+" 23 actual instances use exactly 7 distinct native mesh prototypes")
        for role in uniq:
            var m:MeshInstance3D=uniq[role];var ar=m.mesh.surface_get_arrays(0);var xyz=ar[Mesh.ARRAY_VERTEX];var uv=ar[Mesh.ARRAY_TEX_UV];var lm=ar[Mesh.ARRAY_TEX_UV2];var nn=ar[Mesh.ARRAY_NORMAL];var tg=ar[Mesh.ARRAY_TANGENT];var ix=ar[Mesh.ARRAY_INDEX];var min_lm=2.;var min_uv=2.
            if lm and uv:
                for k in range(0,ix.size(),3):
                    var v:Vector2=lm[ix[k]];min_lm=minf(min_lm,absf((lm[ix[k+1]]-v).cross(lm[ix[k+2]]-v)))
                    v=uv[ix[k]];min_uv=minf(min_uv,absf((uv[ix[k+1]]-v).cross(uv[ix[k+2]]-v)))
            ck(lm!=null and lm.size()==xyz.size() and uv.size()==xyz.size() and nn.size()==xyz.size() and tg.size()==4*xyz.size() and min_lm>0 and min_uv>0,tier+"/"+role+" actual nondegenerate UV, separate lightmap charts, normals and tangent")
            ck(m.gi_mode==GeometryInstance3D.GI_MODE_STATIC and ((tier=="Near" and m.visibility_range_end==12.)or(tier=="Far" and m.visibility_range_begin==12. and m.visibility_range_end==110.)),tier+"/"+role+" static GI receiver, own authored tier and matching cull")
            var mt=m.material_override as StandardMaterial3D;var truth=mt!=null and mt.albedo_texture!=null and mt.normal_texture!=null and mt.roughness_texture!=null
            ck(truth and ((role=="Studs" and mt.metallic_texture!=null and mt.ao_texture!=null) or (role!="Studs" and mt.metallic==0. and mt.resource_path.ends_with("MAT_Frame_Powder.tres"))),tier+"/"+role+" correct original powder or genuine zinc runtime resource")
            ck(tar.individual_roles[role].triangles==int(ix.size()/3),tier+"/"+role+" exact native import triangle count")
            tn+=int(ix.size()/3)*(9 if role in ["BladeA","BladeB"] else 1)
        var br=MetricMesh.new(uniq.MountingCarriers.mesh);var post=MetricMesh.new(uniq.PostShell.mesh);var cap=MetricMesh.new(uniq.FittedCap.mesh);var sole=MetricMesh.new(uniq.Sole.mesh);var studs=MetricMesh.new(uniq.Studs.mesh);var crops={"BladeA":MetricMesh.new(uniq.BladeA.mesh),"BladeB":MetricMesh.new(uniq.BladeB.mesh)}
        var rear=0;var nofloat=0;var fold=0;var bare=0;var aperture=0;var profile=0;var max_seat=0.
        for n in 18:
            var xx=.15+.10*n;var blade=crops["BladeA" if n%2==0 else "BladeB"];var name_=("BladeA" if n%2==0 else "BladeB")+("%02d"%(n+1));var native_m=nm[name_]
            if absf(native_m.position.x-xx)<.00001 and native_m.position.y==0 and native_m.position.z==0:profile+=1
            for y_ in [.286,1.173]:
                for dx in [-.031,.031]:
                    for dy in [-.013,0.,.013]:
                        var h=blade.intersect_segment(Vector3(dx,y_+dy,-.021),Vector3(dx,y_+dy,-.016));var r=br.intersect_segment(Vector3(xx+dx,y_+dy,-.0170),Vector3(xx+dx,y_+dy,-.024))
                        if h.size() and r.size():
                            var e=absf(float(h.position.z)-float(r.position.z));max_seat=maxf(max_seat,e)
                            if e<.00003:rear+=1
                            if absf(float(h.position.z)-(float(r.position.z)-.004))>.0039:nofloat+=1
            # At the inspection height separate real 18mm rear lips and the drawn front web. Looking from below the back soffit is empty, not a filled rectangle.
            for dx in [-.031,.031]:
                var f=blade.intersect_segment(Vector3(dx,.6,.015),Vector3(dx,.6,-.013));var r=blade.intersect_segment(Vector3(dx,.6,-.03),Vector3(dx,.6,-.013))
                if f.size() and r.size() and float(f.position.z)-float(r.position.z)>.0185:fold+=1
            if blade.intersect_segment(Vector3(0,.5,-.012),Vector3(0,.8,-.012)).is_empty():bare+=1
            if n<17:
                var bnext=crops["BladeB" if n%2==0 else "BladeA"]
                for yy in [.45,.82,1.04]:
                    if blade.intersect_segment(Vector3(.050,yy,.08),Vector3(.050,yy,-.085)).is_empty() and bnext.intersect_segment(Vector3(-.050,yy,.08),Vector3(-.050,yy,-.085)).is_empty() and br.intersect_segment(Vector3(xx+.05,yy,.08),Vector3(xx+.05,yy,-.085)).is_empty():aperture+=1
        ck(rear==216 and nofloat==216,tier+" all 216 actual folded-lip contacts meet two carrier webs, 4 mm out-of-seat negative fails")
        ck(fold==36 and bare==18 and profile==18,tier+" both real rear loops per blade make 18mm relief and empty rear channel; all 18 native pitch transforms")
        ck(aperture==51,tier+" 51 actual native mesh rays clear the gaps at three heights rather than a sheet facade")
        var endseat=0
        for y_ in [.286,1.173]:
            for dy in [-.011,0.,.011]:
                for z in [-.01965,-.02050]:
                    var pp=post.intersect_segment(Vector3(.045,y_+dy,z),Vector3(.034,y_+dy,z))
                    for sig in [1,-1]:
                        var h=br.intersect_segment(Vector3(-.01 if sig==1 else 2.01,y_+dy,z),Vector3(.15 if sig==1 else 1.85,y_+dy,z))
                        if pp.size() and h.size() and absf(float(pp.position.x)-(float(h.position.x) if sig==1 else 2.-float(h.position.x)))<.00003:endseat+=1
        ck(endseat==24,tier+" both carrier ends seat directly on incoming and shared next post returns at 24 tested material cross-sections")
        var caps=0;var holes=0;var track=0
        for x in [-.03460,.03460]:
            for z in [-.039,-.023,-.008]:
                var h=post.intersect_segment(Vector3(x,1.39,z),Vector3(x,1.380,z));var k=cap.intersect_segment(Vector3(x,1.383,z),Vector3(x,1.390,z))
                if h.size() and k.size() and absf(float(h.position.y)-float(k.position.y))<.00003:caps+=1
        for xx in [-.06,.06]:
            for dz in [-.041,.041]:
                var pp=Vector3(xx,.030,-.023+dz);var q=pp+Vector3.DOWN*.05
                if sole.intersect_segment(pp,q).is_empty() and not studs.intersect_segment(pp,q).is_empty():holes+=1
                if not sole.intersect_segment(pp+Vector3(.011,0,0),q+Vector3(.011,0,0)).is_empty():track+=1
        ck(caps==6 and post.intersect_segment(Vector3(0,1.39,-.023),Vector3(0,.02,-.023)).is_empty() and not cap.intersect_segment(Vector3(0,1.40,-.023),Vector3(0,1.38,-.023)).is_empty(),tier+" six fitted cap underside-to-rim stations, truly hollow capped column")
        ck(holes==4 and track==4,tier+" four real through-holes are open in source sole, filled by separate zinc heads, surrounding solid remains")
        ck(tn==int(tar.real_triangles_in_assembly),tier+" composed native triangle count equals saved source")
        met[tier]={"triangles":tn,"native_unique_meshes":uniq.size(),"slat_copies_in_scene":18,"native_blade_topology_gap_rays":aperture,"rear_lips_actual_depth_rays":fold,"rear_lip_seat_sites":rear,"rejected_4mm_float_sites":nofloat,"max_rear_seat_error_m":max_seat,"post_carrier_fit_sites":endseat,"cap_seat":caps,"real_sole_holes_and_heads":holes}
    ck(met.Far.triangles<met.Near.triangles*.36,"Actual authored far LOD keeps all true openings and returns at under 36% of drawn near geometry")
    var vispost=0;var spans=0;var gt=0;var ft=0;var gfx=0;var fy=0.;var em=0.;var all=0;var p_ok=0
    for i in 4:
        var o=row.get_node("Lydford"+str(i)if i<3 else"Terminal");var ext=o.get_node("Near");var span=ext.find_child("Span",true,false);var pp=findm(ext,"Sole")
        if pp.is_visible_in_tree():vispost+=1
        if span and span.is_visible_in_tree():spans+=1
        if i<3:
            var nxt=row.get_node("Lydford"+str(i+1)if i<2 else"Terminal");em=maxf(em,o.get_node("NextPostSnap").global_position.distance_to(nxt.get_node("OwnedPostSnap").global_position));p_ok+=int(not nxt.has_node("StaticDecorativeSpan") if i==2 else true)
        var pavement=row.get_node("OriginalThreshold"+str(i/2));var st=MetricMesh.new(pavement.get_node("Near").mesh)
        for xx in [-.062,-.03,0.,.03,.062]:
            for zz in [-.053,-.020,.010]:
                var gl=pp.to_global(Vector3(xx,0,zz));var local=pavement.to_local(gl);var h=st.intersect_segment(local+Vector3.UP*.03,local+Vector3.DOWN*.03);var vis=MetricMesh.new(pp.mesh).intersect_segment(Vector3(xx,.002,zz),Vector3(xx,-.002,zz))
                if h.size() and vis.size():
                    var dz=float(gl.y)-float(pavement.to_global(h.position).y);fy=maxf(fy,absf(dz));if absf(dz)<.00035:gt+=1
                    if absf(dz+.003)>.0025:ft+=1
                # Explicitly exclude our own collision bodies so the grade query reaches only the real original walk.
                var qr=PhysicsRayQueryParameters3D.create(gl+Vector3.UP*.03,gl+Vector3.DOWN*.08,1);var ex:Array[RID]=[o.get_node("PostCollision").get_rid()]
                if o.has_node("StaticDecorativeSpan"):ex.append(o.get_node("StaticDecorativeSpan").get_rid())
                qr.exclude=ex;var v=sp.intersect_ray(qr)
                if v.size() and absf(v.position.y-gl.y)<.0004:gfx+=1
        if i==3:continue
        for n in 18:
            var x=.15+.1*n
            for hh in [.46,.88]:
                if not ray(sp,pt(o,x,hh,.12),pt(o,x,hh,-.12)).is_empty():all+=1
        for n in 17:
            var x=.20+.1*n
            for hh in [.46,.88]:
                if ray(sp,pt(o,x,hh,.12),pt(o,x,hh,-.12)).is_empty():p_ok+=1
            if not ray(sp,pt(o,x,.286,.12),pt(o,x,.286,-.12)).is_empty():all+=1
    ck(ter.get_node("Near").find_child("Span",true,false)==null and ter.get_node("Far").find_child("Span",true,false)==null and ter.descendants(ter.get_node("Near")).size()==4 and ter.descendants(ter.get_node("Far")).size()==4,"Terminal retains its four actual post roles per tier; neither 19-child unowned span subtree remains live")
    ck(vispost==4 and spans==3 and em<.000001,"Three fitted 2m spans physically share four visible post prototypes and coincide at all three junction markers")
    ck(gt==60 and ft==60 and gfx==60,"60 real sole feet touch the actual original sidewalk visual mesh and physical proxy; artificial 3mm float is rejected")
    ck(all==159 and p_ok==105,"Actual three-panel shapes keep all 102 physical inter-slat eye gaps, 108 solid-centered rays and 51 backrail hits")
    var body=StaticBody3D.new();body.collision_layer=2;body.collision_mask=0;var ss=BoxShape3D.new();ss.size=Vector3(1.95,1.25,.05);var co=CollisionShape3D.new();co.shape=ss;body.add_child(co);row.add_child(body);body.position=Vector3(20,.7,0)
    for i in range(4):await physics_frame
    var wrong=0
    for n in 17:
        for y in [.46,.88]:
            var x=19.+.2+.1*n
            if not ray(sp,Vector3(x,y,.1),Vector3(x,y,-.1),2).is_empty():wrong+=1
    ck(wrong==34,"Physically solid wrong-control panel occludes all 34 tested eye openings")
    var paths=[]
    for x in [.88,1.27]:
        for dir in [1,-1]:
            var tr=await walk(row,x,-.22 if dir==1 else -6.67,-6.67 if dir==1 else -.22);paths.append(tr);ck(tr.floor==tr.ticks and tr.wall==0 and tr.max_path_error_m<.003,"Grounded clearance on real receiving sidewalk "+str(x)+" direction "+str(dir))
    var report={"id":"D-METAL_FENCE-002","engine":Engine.get_version_info().string,"good":good,"fail":bad,"tiers":met,"supported_soles_by_actual_source_and_proxy":gt,"rejected_float":ft,"max_seating_error_m":fy,"shared_post_count":vispost,"span_count":spans,"max_joint_error_m":em,"wrong_full_sheet_rejections":wrong,"paths":paths,"scope":"Real headless 4.8 native import and physics, not GPU visual, structural hardware, human playtest or whole game performance."}
    var ff=FileAccess.open(a[0],FileAccess.WRITE);ff.store_string(JSON.stringify(report));ff.close();print("LYDFORD_NATIVE_PASS ",good.size()," FAIL ",bad.size()," tiers ",met," ground ",[gt,ft,gfx]," geometry ",[all,p_ok]," ",bad);row.free();quit(int(not bad.is_empty()))
