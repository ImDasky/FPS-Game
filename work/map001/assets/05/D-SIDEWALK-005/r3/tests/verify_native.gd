extends SceneTree
var checks:Array=[];var fails:Array=[]
func ck(b:bool,m:String)->void:
    if b:checks.append(m)
    else:push_error(m);fails.append(m)
func _initialize()->void:call_deferred("run")
func rows(m:Mesh)->Array:
    var out:=[]
    for j in m.get_surface_count():
        var ar:=m.surface_get_arrays(j);var p:=[];var n:=[];var uv:=[];var ixs:=[]
        for pp:Vector3 in ar[Mesh.ARRAY_VERTEX]:p.append([pp.x,pp.y,pp.z])
        for nn:Vector3 in ar[Mesh.ARRAY_NORMAL]:n.append([nn.x,nn.y,nn.z])
        for u:Vector2 in ar[Mesh.ARRAY_TEX_UV]:uv.append([u.x,u.y])
        for jx:int in ar[Mesh.ARRAY_INDEX]:ixs.append(jx)
        out.append({"p":p,"n":n,"uv":uv,"i":ixs,"material":m.surface_get_material(j).resource_path})
    return out
func save(p:String,v:Variant)->void:
    var f:=FileAccess.open(p,FileAccess.WRITE);f.store_string(JSON.stringify(v));f.close()
func ray(s:PhysicsDirectSpaceState3D,x:float,t:float,y0:float=.24,y1:float=-.13)->Dictionary:
    return s.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,y0,-t),Vector3(x,y1,-t),1))
func run()->void:
    var dest:=OS.get_cmdline_user_args()[0];var root3:=Node3D.new();root.add_child(root3)
    var src:=load("res://art/D-SIDEWALK-005.tscn") as PackedScene;ck(src!=null,"full native planting bay loads");if not src:quit(1);return
    var p=src.instantiate();root3.add_child(p);if not p.has_node("Near"):ck(false,"native production mesh exists");quit(1);return
    var m=src.instantiate();m.scan_relief=0.;m.owns_collision=false;root3.add_child(m)
    var repeat=src.instantiate();repeat.position.x=3.;root3.add_child(repeat)
    var lid:=StaticBody3D.new();lid.collision_layer=1;lid.collision_mask=0;root3.add_child(lid);var sh:=CollisionShape3D.new();var box:=BoxShape3D.new();box.size=Vector3(.575,.011,.977);sh.shape=box;sh.position=Vector3(3.71,.09,-1.);lid.add_child(sh)
    var sidewalk:=load("res://D-SIDEWALK-001.tscn") as PackedScene
    for off:float in [4.,-2.]:
        var q=sidewalk.instantiate();q.position.z=off;root3.add_child(q)
    ck(p.get_node("PlantingCentre") is Marker3D and not m.has_node("ActualGround"),"original planting socket and no extra control collision")
    var out:={};var tex_proof:={}
    for nm:String in ["soil_color","soil_normal_gl","soil_orm","soil_height8"]:
        var path:="res://art/maps/"+nm+".png";var tx:=load(path) as Texture2D;var im:=tx.get_image();var ref:=Image.load_from_file(ProjectSettings.globalize_path(path));ck(tx and im and ref,nm+" has real imported and source images")
        var dst:=im.duplicate() as Image;var org:=ref.duplicate() as Image;dst.convert(Image.FORMAT_RGB8);org.convert(Image.FORMAT_RGB8);var size:int=dst.get_width()*dst.get_height()*3
        var a:=HashingContext.new();var b:=HashingContext.new();a.start(HashingContext.HASH_SHA256);b.start(HashingContext.HASH_SHA256);a.update(dst.get_data().slice(0,size));b.update(org.get_data().slice(0,size));var ha:=a.finish().hex_encode();var hb:=b.finish().hex_encode()
        ck(ha==hb and tx.get_width()==898 and tx.get_height()==1528,nm+" matches every original crop base pixel")
        if nm!="soil_height8":ck(im.get_mipmap_count()>=9,nm+" physical actual mip chain")
        tex_proof[nm]={"bytes":size,"sha":ha,"mips":im.get_mipmap_count()}
    for tier:String in ["Near","Far"]:
        var a:Mesh=p.get_node(tier).mesh;var negative:Mesh=m.get_node(tier).mesh
        ck(a==repeat.get_node(tier).mesh,tier+" shared true native mesh");ck(a.get_surface_count()==4,tier+" four actual finish roles")
        var tris:=0
        for j in a.get_surface_count():
            var arr:=a.surface_get_arrays(j);var n:int=arr[Mesh.ARRAY_VERTEX].size();tris+=arr[Mesh.ARRAY_INDEX].size()/3
            ck(n>0 and arr[Mesh.ARRAY_NORMAL].size()==n and arr[Mesh.ARRAY_TEX_UV].size()==n and arr[Mesh.ARRAY_TANGENT].size()==4*n,tier+str(j)+" actual textured surfaces")
            var mat:=a.surface_get_material(j) as StandardMaterial3D;ck(mat and mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.ao_texture,tier+str(j)+" original PBR dependencies")
        out[tier]={"triangles":tris};save(dest+"/"+tier+"-native.json",rows(a));save(dest+"/"+tier+"-flat-soil-physical-control.json",rows(negative))
    ck(out.Far.triangles<out.Near.triangles*.35,"near/far real geometry reduction")
    for j in 4:await physics_frame
    var space:=root3.get_world_3d().direct_space_state;var positive:=0;var rejects:=0;var low:=1.;var high:=-1.;var hits:=[]
    for x in [.471,.562,.648,.737,.822,.912,.953]:
        for t in [.57,.71,.86,1.02,1.17,1.31,1.425]:
            var q:=ray(space,x,t,.115,.078);var b:=ray(space,3.+x,t,.115,.078)
            if q.is_empty():positive+=1
            if not b.is_empty():rejects+=1
            var land:=ray(space,x,t);if not land.is_empty():hits.append([x,t,land.position.y]);low=minf(low,land.position.y);high=maxf(high,land.position.y)
    ck(positive==49 and rejects==49,"49 short rays clear actual opening / 49 planted false-lid control hits")
    ck(hits.size()==49 and low>.044 and high<.078,"49 actual registered organic surfaces caught below frame")
    var port:=0;var err:=0.
    for x in [.243,.351,.47,.75,1.032,1.4,1.835,1.973]:
        for t in [-.003,.003,1.997,2.003]:
            var q:=ray(space,x,t);if not q.is_empty():port+=1;err=maxf(err,absf(q.position.y-.1))
    ck(port==32 and err<.00009,"32 original walkway entrance and exit mates retain grade")
    var grade_good:=0
    for t in [.62,.84,1.03,1.23,1.43]:
        var a:=ray(space,1.24,t);var b:=ray(space,1.09,t);var c:=ray(space,1.050,t);var d:=ray(space,.944,t)
        if a and b and c and d and a.position.y-b.position.y>.002 and b.position.y>=c.position.y-.001 and c.position.y-d.position.y>.012:grade_good+=1
    ck(grade_good==5,"five real gradual falls from broad safe land to coping and soil")
    out.textures=tex_proof;out.bed_samples=hits;out.open_hits=positive;out.filled_control_hits=rejects;out.mate_error_m=err;out.grade_runs=grade_good;out.checks=checks;out.fails=fails;out.scope="Native detached Godot 4.8 CPU project, not native GPU, map or real-world drainage performance."
    save(dest+"/native.json",out);print("PLANTING BAY ",checks.size()," ",fails," ",out.Near," ",out.Far," ",low," ",high);root3.free();quit(int(not fails.is_empty()))
