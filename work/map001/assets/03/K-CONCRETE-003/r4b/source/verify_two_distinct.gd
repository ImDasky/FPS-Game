extends SceneTree
const R={"A":"res://Map001/Materials/K-CONCRETE-003/","B":"res://Map001/Materials/K-CONCRETE-003-B/"}
func _initialize():call_deferred("go")
func edge(ins,ax,hi,off):
 var ar=ins.mesh.surface_get_arrays(0);var d=.768 if ax==0 else .512;var list=[]
 for p in ar[Mesh.ARRAY_VERTEX]:
  if absf((p.x if ax==0 else p.y)-(d if hi else 0.))<.000002:
   var w=ins.global_transform*p;list.append(Vector3((w.y if ax==0 else w.x)*1000.,w.z*1000.,((w.x if ax==0 else w.y)-off)*1000.))
 list.sort_custom(func(a,b):return a.x<b.x);return list
func lerp_edge(o:Array,t:float)->Vector2:
 var l=0;var h=o.size()-1
 while h-l>1:
  var i=int((l+h)/2);l=i if o[i].x<=t else l;h=i if o[i].x>t else h
 var a=o[l];var b=o[h];var s=clampf((t-a.x)/maxf(.000001,b.x-a.x),0.,1.);return Vector2(lerpf(a.y,b.y,s),lerpf(a.z,b.z,s))
func go():
 var packs={};var mats={};var body={};var other={};var rows=[];var errors=[];var used={}
 for v in R:
  packs[v]=load(R[v]+"PF_URB_Serrin_BoardCast_003.tscn");var instance=packs[v].instantiate();root.add_child(instance)
  mats[v]=instance.get_node("Near").get_active_material(0);var tc=mats[v].albedo_texture
  if not tc.resource_path.begins_with(R[v]) or used.has(ResourceLoader.get_resource_uid(tc.resource_path)):errors.append("cross-alias "+v)
  used[ResourceLoader.get_resource_uid(tc.resource_path)]=true
  var im=tc.get_image();im.clear_mipmaps();im.convert(Image.FORMAT_RGB8);body[v]=im.get_data();var g=instance.get_node("Near").mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX];other[v]=g.to_byte_array()
  instance.free()
 if body["A"]==body["B"] or other["A"]==other["B"]:errors.append("wrong duplicated pigment or unchanged geometry")
 for order in [["A","B"],["B","A"]]:
  for ax in [0,1]:
   for fa in ["Near","Far"]:
    for fb in ["Near","Far"]:
     var a=packs[order[0]].instantiate();var b=packs[order[1]].instantiate();root.add_child(a);root.add_child(b);var d=.768 if ax==0 else .512
     b.position=Vector3(d,0,0) if ax==0 else Vector3(0,d,0)
     var ea=edge(a.get_node(fa),ax,true,d);var eb=edge(b.get_node(fb),ax,false,d);b.position.z+=.001;var bad=edge(b.get_node(fb),ax,false,d);var hmax=0.;var pmax=0.;var wrong=0
     for i in 2049:
      var pos=(512. if ax==0 else 768.)*float(i)/2048.;var va=lerp_edge(ea,pos);var vb=lerp_edge(eb,pos);var vw=lerp_edge(bad,pos);hmax=maxf(hmax,absf(va.x-vb.x));pmax=maxf(pmax,absf(va.y-vb.y));wrong+=int(absf(vw.x-va.x)>.03)
     if hmax>.02 or pmax>.008 or wrong!=2049:errors.append(str([order,ax,fa,fb,hmax,pmax,wrong]))
     rows.append({"from":order[0]+"/"+fa,"to":order[1]+"/"+fb,"axis":"+X" if ax==0 else "+Y","stations":2049,"one_mm_shift_rejected_stations":wrong,"max_out_of_plane_gap_mm":hmax,"max_in_plane_error_mm":pmax});a.free();b.free()
 var diff=0
 for j in range(0,body["A"].size(),3):
  if body["A"][j]!=body["B"][j] or body["A"][j+1]!=body["B"][j+1] or body["A"][j+2]!=body["B"][j+2]:diff+=1
 var ans={"engine":Engine.get_version_info().string,"pairs":rows,"total_true_native_shared_edge_stations":rows.size()*2049,"changed_native_base_rgb_sites":diff,"native_base_sites":body["A"].size()/3,"independent_native_paths":used.size(),"distinct_native_near_position_buffers":other["A"]!=other["B"],"errors":errors,"scope":"Separate real native A/B prefabs and resources in the same detached project, both orders and all near/far pairs on both axes. No collision/map/GPU or uncapped repeat claim."}
 var f=FileAccess.open("res://two-distinct-native.json",FileAccess.WRITE);f.store_string(JSON.stringify(ans,"\t")+"\n");f.close();print("real paired contacts ",rows.size()*2049," failure ",errors);quit(0 if errors.is_empty() else 1)
