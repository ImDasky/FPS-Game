 # Original comparison is not put in the physics world; no duplicate receiver. Its actual role resources and native collider objects can be compared while all gameplay probes below hit only the new live map.
 var original:Node3D=load("res://darrow/PF_URB_Darrow_Crescent.tscn").instantiate()
 var same=0;var different=0;var true_granite=0;var exact_matrices=0
 for tier in ["Near","Far"]:
  for i in range(5):
   var bm=original.get_node("Bay"+str(i));var cm=a.get_node("Bay"+str(i))
   if bm.transform.is_equal_approx(cm.transform):exact_matrices+=1
   var chars=bm.get_node(tier).find_children("*","MeshInstance3D",true,false)
   for o in chars:
    var peers=cm.get_node(tier).find_children(o.name,"MeshInstance3D",true,false)
    if peers.size()!=1:continue
    var cc:MeshInstance3D=peers[0]
    if o.mesh==cc.mesh:same+=1
    elif i==2 and o.name=="OuterCurb":
     different+=1
     for s in range(cc.mesh.get_surface_count()):
      var nat=cc.get_active_material(s)
      if nat.resource_path=="res://burnet-stock/MAT_URB_BurnetGraniteFinite.tres":
       if not nat.uv1_world_triplanar and not nat.texture_repeat and nat.normal_enabled and abs(nat.normal_scale-.66)<.001 and nat.roughness_texture==nat.ao_texture and nat.roughness_texture_channel==1 and nat.ao_texture_channel==0 and nat.albedo_texture.get_size()==Vector2(1152,1750):true_granite+=1
 require_ok(same==48 and different==2 and true_granite==2 and exact_matrices==10,"Actual original packed mesh resource identities of *all* 48 untouched roles; only two central outside LODs have tested genuine finite Burnet stock")
 var same_collision=0
 for col in original.get_node("ContinuousStreetBody").get_children():
  var other=a.get_node("ContinuousStreetBody").get_node(NodePath(String(col.name)))
  if other.shape==col.shape and other.transform.is_equal_approx(col.transform):same_collision+=1
 require_ok(same_collision==5,"All five collision resources and placements exactly share their original untouched game identities")
 original.free()
