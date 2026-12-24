extends SceneTree
const P="res://Map001/Props/C-BOX_CONTAINER-001/C-BOX_CONTAINER-001.tscn"
var checks=0
var failures=[]
func ck(v:bool,s:String):
 checks+=1
 if not v:failures.append(s)
func geom(f:PackedVector3Array,shift:=Vector3.ZERO)->TriangleMesh:
 var v=f.duplicate()
 for i in range(v.size()):v[i]=v[i]*1000.+shift
 var t=TriangleMesh.new();ck(t.create_from_faces(v),"true millimetre-space triangle BVH from Godot decoded source");return t
func axis(t:TriangleMesh,a:Vector3,b:Vector3,k:int)->float:
 var h=t.intersect_segment(a,b);return -999. if h.is_empty() else float(h.position[k])
func vy(t:TriangleMesh,x:float,z:float,a:float,b:float)->float:return axis(t,Vector3(x,a,z),Vector3(x,b,z),1)
func vz(t:TriangleMesh,x:float,y:float,a:float,b:float)->float:return axis(t,Vector3(x,y,a),Vector3(x,y,b),2)
func vx(t:TriangleMesh,y:float,z:float,a:float,b:float)->float:return axis(t,Vector3(a,y,z),Vector3(b,y,z),0)
func almost(a:float,b:float,err:float)->bool:return abs(a-b)<err
func _initialize():call_deferred("run")
func run():
 var scene=load(P);ck(scene is PackedScene,"actual private prop scene loaded")
 var tray=scene.instantiate();root.add_child(tray);var receipt={};var maps={}
 ck(tray.get_child_count()==2 and tray.find_children("*","MeshInstance3D").size()==2 and tray.find_children("*","CollisionShape3D").is_empty() and tray.get_script()==null,"no collider, script, or gameplay/stack logic")
 var m=tray.get_node("Near").get_active_material(0)
 ck(m is StandardMaterial3D and m.metallic==1.0 and m.roughness==1.0 and m.normal_enabled and m.normal_scale==1 and m.metallic_texture_channel==0 and m.roughness_texture_channel==0,"separate original PBR channels and normal map")
 var channels={"base":m.albedo_texture,"normal":m.normal_texture,"rough":m.roughness_texture,"metal":m.metallic_texture}
 for role in channels:
  var tx=channels[role];var s=Image.new();var valid=s.load_png_from_buffer(FileAccess.get_file_as_bytes(tx.resource_path));var side=ConfigFile.new()
  ck(side.load(tx.resource_path+".import")==OK and side.get_value("params","mipmaps/generate",false),"pinned explicit mipped import "+role)
  var d=tx.get_image();var nm=d.get_mipmap_count();ck(valid==OK and nm==10 and d.get_width()==1024 and d.get_height()==1024,"decoded true mips and dimensions "+role)
  if d.is_compressed():d.decompress()
  if d.has_mipmaps():d.clear_mipmaps()
  d.convert(Image.FORMAT_RGB8);s.convert(Image.FORMAT_RGB8);var sb=s.get_data();var db=d.get_data()
  ck(sb.size()==3145728 and sb==db,"all 3145728 base bytes exact "+role)
  maps[role]={"base_rgb_bytes":db.size(),"actual_mips":nm,"source_equal":sb==db}
  if role=="metal":ck(d.get_pixel(700,65).r<.004 and d.get_pixel(785,65).r<.004 and d.get_pixel(845,65).r>.995 and d.get_pixel(970,65).r<.004,"enamel/rubber/paper nonmetal, bare cup metallic")
  if role=="rough":ck(d.get_pixel(785,65).r>d.get_pixel(845,65).r+.13 and d.get_pixel(970,65).r>d.get_pixel(700,65).r+.15,"printed stock and rubber actually rougher than enamel/metal")
 for tier in ["Near","Far"]:
  var node=tray.get_node(tier);var me=node.mesh;var a=me.surface_get_arrays(0);var side=ConfigFile.new();ck(side.load(me.resource_path+".import")==OK and side.get_value("params","generate_lods",true)==false,"only deliberately authored tiers "+tier)
  ck(me.get_surface_count()==1 and node.get_active_material(0)==m and node.transform==Transform3D.IDENTITY,"one true native surface and identical material "+tier)
  var v=a[Mesh.ARRAY_VERTEX];var n=a[Mesh.ARRAY_NORMAL];var uv=a[Mesh.ARRAY_TEX_UV];var tan=a[Mesh.ARRAY_TANGENT];var tri=a[Mesh.ARRAY_INDEX].size()/3
  ck(v.size()==n.size() and v.size()==uv.size() and tan.size()==v.size()*4 and tri==(13224 if tier=="Near" else 6414),"true inventory and native vertex streams "+tier)
  var finite=true;for i in range(v.size()):finite=finite and v[i].is_finite() and uv[i].is_finite() and n[i].length_squared()>.98 and uv[i].x>-.01 and uv[i].x<1.01 and uv[i].y>-.01 and uv[i].y<1.01
  ck(finite,"finite uncorrupted normals and only inside declared texture atlas "+tier)
  var b=me.get_aabb();ck(almost(b.size.x*1000,243.78,1.0) and almost(b.size.z*1000,328.88,1.0) and almost(b.size.y*1000,75.2,.1) and abs(b.position.y)<.00001,"realistic metric paper tray "+tier)
  var tr=geom(me.get_faces());var up=geom(me.get_faces(),Vector3(0,70.4,0));var hover=geom(me.get_faces(),Vector3(0,76.4,0));var fslot=BoxMesh.new();fslot.size=Vector3(.008,.0012,.136);var fc=geom(fslot.get_faces(),Vector3(85,11.6,0));var fswall=BoxMesh.new();fswall.size=Vector3(.002,.039,.210);var wall=geom(fswall.get_faces(),Vector3(117,49.,-43.))
  var slots=[];var adjacent=[]
  for x in [-85.,85.]:
   for z in [-65.,-44.,-15.,0.,24.,50.,65.]:slots.append(vy(tr,x,z,43.,-4.));adjacent.append(vy(tr,x+7.5,z,43.,-4.))
  ck(slots.all(func(x):return x==-999.) and adjacent.all(func(x):return abs(x-11.6)<.04),"14 true longitudinal perforation rays and corresponding solid neighbours "+tier)
  var beads=[];var flat=[]
  for x in [-55.5,55.5]:
   for z in [-65.,65.]:beads.append(vy(tr,x,z,41.,-3.));flat.append(vy(tr,x*.57,z,41.,-3.))
  ck(beads.all(func(h):return abs(h-12.58)<.035) and flat.all(func(h):return abs(h-11.6)<.035),"document rails in actual presswork sit 0.98mm proud "+tier)
  var front=vy(tr,0,161.5,90.,-2.);var back=vy(tr,0,-161.5,90.,-2.);var label=vz(tr,60.,30.,185.,145.);var open_side=vx(tr,52.,25.,139.,89.);var upr=vx(tr,52.,2.,139.,89.)
  ck(front>34 and front<37 and back>73 and back<75 and back-front>37,"lower real front access and tall rear retaining wire "+tier)
  ck(almost(label,164.33,.10) and open_side==-999 and upr>116.0 and upr<122.1,"actual nonopaque wire opening, neighbor metal, inset original job card "+tier)
  var blocked_slot=vy(fc,85,0,40.,-3.);var blocked_side=vx(wall,52,25,139.,89.);ck(blocked_slot>12.1 and blocked_slot<12.3 and blocked_side>117.7 and open_side==-999.,"wrongly plugged aperture and slab replacing wire both fail "+tier)
  var seats=[];var floor_gaps=[];var hover_gaps=[];var tip_px=[];var test_count=0
  for x in [-110,110]:
   for z in [-151,151]:
    var bore=vy(tr,x,z,90.,62.);var foot=vy(up,x,z,64.,78.);floor_gaps.append(foot-bore);tip_px.append([bore,foot]);var level=vy(tr,x,z,-4.,6.)
    ck(almost(bore,69.84,.055) and almost(level,0,.03) and almost(foot,70.4,.03),"four true bottom foot seats and hollow receiving cups "+str(Vector2(x,z))+tier)
    for q in range(12):
     var xx=x+7.12*cos(q*TAU/12.);var zz=z+7.12*sin(q*TAU/12.);var lower=vy(tr,xx,zz,88.,65.);var upper=vy(up,xx,zz,72.,80.);var bad_up=vy(hover,xx,zz,77.,86.);seats.append(upper-lower);hover_gaps.append(bad_up-lower);test_count+=1
  ck(test_count==48 and seats.all(func(h):return abs(h)<.055) and floor_gaps.all(func(h):return abs(h-.56)<.055),"48 actual opposed rim/shoulder seats +4 deliberate closed-bore bottom clearances "+tier)
  ck(hover_gaps.all(func(h):return abs(h-6)<.055),"wrong +6mm stack plane leaves 48 detected gaps "+tier)
  receipt[tier]={"real_triangles":tri,"bounds_m":[str(b.position),str(b.size)],"facing_wire_low_high_mm":[front,back],"open_then_solid_side_x_mm":[open_side,upr],"job_card_front_z_mm":label,"sheet_and_load_beads_y_mm":[flat,beads],"slot_and_adjacent_sheet_y_mm":[slots,adjacent],"wrong_filled_slot_and_wire_mm":[blocked_slot,blocked_side],"stack_seat_pair_count":test_count,"stack_min_and_max_gap_mm":[seats.min(),seats.max()],"floating_wrong_min_max_mm":[hover_gaps.min(),hover_gaps.max()],"lower_bore_and_upper_foot_y_mm":tip_px,"cup_foot_bore_clearances_mm":floor_gaps}
 ck(tray.get_node("Near").visibility_range_end==3.75 and tray.get_node("Far").visibility_range_begin==3.75 and tray.get_node("Far").visibility_range_end==19.,"deliberate native tier intervals; no GPU timing implied")
 print(JSON.stringify({"id":"C-BOX_CONTAINER-001","checks":checks,"pass":failures.is_empty(),"failures":failures,"decoded_texture_base_levels":maps,"tests":receipt,"scope":"Real Godot native headless offscreen data, not graphical pixels or map performance."}));tray.free();quit(0 if failures.is_empty() else 1)
