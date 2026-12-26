extends SceneTree
var bad:Array[String]=[]
var checks:=0
func ck(ok:bool,l:String)->void:
 checks+=1
 if not ok:bad.append(l);printerr("FAILED: "+l)
func v3(a:Vector3)->Array:return [a.x,a.y,a.z]
func pack(v:PackedVector3Array)->Array:
 var out:Array=[]
 for p in v:out.append(v3(p))
 return out
func save(p:String,data:Variant)->void:
 var f:=FileAccess.open(p,FileAccess.WRITE);f.store_string(JSON.stringify(data,"",false,true));f.close()
func tri_area_dir(p:PackedVector3Array,ix:PackedInt32Array,i:int)->Vector3:return (p[ix[i+1]]-p[ix[i]]).cross(p[ix[i+2]]-p[ix[i]])
func _initialize()->void:call_deferred("go")
func go()->void:
 var base:=OS.get_environment("FELL_HOME")+"/VFX"
 var Old:PackedScene=load(base+"/production/PF_URB_Fell_FrostAir_002.tscn")
 var New:PackedScene=load(base+"/r2/production/PF_URB_Fell_FrostAir_002_R2.tscn")
 var Upper:GDScript=load(base+"/r2/production/FellUpperFold.gd")
 var old=Old.instantiate();var new_fx=New.instantiate()
 for p in [old,new_fx]:p.follow_viewport_camera=false;root.add_child(p);p.set_process(false)
 var kinds=[0,1,2,0,1];var mesh_shapes:Array=[];var decoded_global_normals:Array=[];var control_sizes=[];var default_max:=0.;var lower_normal_max:=0.;var shape_peaks:Array=[];var min_normal_dots=[];var deformed_bounds:Array=[];var field_changes:=0;var raw_readback=[];var base_same:=true;var checks_count:=0;var native_base_dist:=0.;var native_base_n:=0.;var native_base_uv:=0.;var native_index_diff:=0
 for k in 3:
  var o:ArrayMesh=old._parts[k].mesh;var m:ArrayMesh=new_fx._parts[k].mesh
  var oa:=o.surface_get_arrays(0);var ma:=m.surface_get_arrays(0)
  # Godot may re-encode imported unit normals (octahedral packing). Preserve
  # and measure the actual decoded differences instead of requiring identical
  # bit patterns in an extra Normal encode/decode pass.
  for j in oa[Mesh.ARRAY_VERTEX].size():
   native_base_dist=maxf(native_base_dist,oa[Mesh.ARRAY_VERTEX][j].distance_to(ma[Mesh.ARRAY_VERTEX][j]))
   native_base_n=maxf(native_base_n,oa[Mesh.ARRAY_NORMAL][j].distance_to(ma[Mesh.ARRAY_NORMAL][j]))
   native_base_uv=maxf(native_base_uv,oa[Mesh.ARRAY_TEX_UV][j].distance_to(ma[Mesh.ARRAY_TEX_UV][j]))
  for j in oa[Mesh.ARRAY_INDEX].size():native_index_diff+=int(oa[Mesh.ARRAY_INDEX][j]!=ma[Mesh.ARRAY_INDEX][j])
  base_same=base_same and oa[Mesh.ARRAY_VERTEX]==ma[Mesh.ARRAY_VERTEX] and oa[Mesh.ARRAY_TEX_UV]==ma[Mesh.ARRAY_TEX_UV] and oa[Mesh.ARRAY_INDEX]==ma[Mesh.ARRAY_INDEX]
  ck(m.get_blend_shape_count()==2 and m.blend_shape_mode==Mesh.BLEND_SHAPE_MODE_NORMALIZED and m.get_blend_shape_name(0)=="UnfurlOuterLayer" and m.get_blend_shape_name(1)=="LoseUpperThread","two named native blend targets "+str(k))
  var orig:PackedVector3Array=ma[Mesh.ARRAY_VERTEX];var ori_n:PackedVector3Array=ma[Mesh.ARRAY_NORMAL];var ix:PackedInt32Array=ma[Mesh.ARRAY_INDEX];var uv:PackedVector2Array=ma[Mesh.ARRAY_TEX_UV]
  var actual:Array=m.surface_get_blend_shape_arrays(0);var authored:Array=Upper.authored_targets[k];var rr=actual.size()==2 and actual[0][Mesh.ARRAY_VERTEX]!=null and actual[0][Mesh.ARRAY_VERTEX].size()==orig.size()
  raw_readback.append(rr);var exported:Array=[];var rmax:=0.;var nmax:=0.;var peak:=0.;var mindot:=1.;var smallest:=INF;var minlen:=10.;var rows:=0;var hull_miss:=0
  decoded_global_normals.append(pack(ori_n))
  for j in 2:
   # GL Compatibility headless may not re-expose blender deltas. Original
   # native author arrays were captured *before* add_surface_from_arrays.
   # Distinguish these two sources explicitly, including compression error.
   var p:PackedVector3Array=authored[j][Mesh.ARRAY_VERTEX];var n:PackedVector3Array=authored[j][Mesh.ARRAY_NORMAL]
   if rr:
    var rp:PackedVector3Array=actual[j][Mesh.ARRAY_VERTEX];var rn:PackedVector3Array=actual[j][Mesh.ARRAY_NORMAL]
    var ds:=0.;var dn:=0.
    for i in rp.size():ds=maxf(ds,rp[i].distance_to(p[i]));dn=maxf(dn,rn[i].distance_to(n[i]))
    ck(ds<.00005 and dn<.002,"decoded native morph compared to source, max metres and normal "+str([k,j,ds,dn]))
    p=rp;n=rn
   exported.append({"p":pack(p),"n":pack(n)})
   var h:AABB=new_fx._parts[k].custom_aabb
   for i in orig.size():
    var dist:=p[i].distance_to(orig[i]);peak=maxf(peak,dist);minlen=minf(minlen,n[i].length())
    if 1.-uv[i].y<=.28:rmax=maxf(rmax,dist);nmax=maxf(nmax,n[i].distance_to(ori_n[i]));rows+=1
    if dist>.001:field_changes+=1
    if not h.grow(.00001).has_point(p[i]):hull_miss+=1
   for i in range(0,ix.size(),3):
    var a:=tri_area_dir(orig,ix,i);var b:=tri_area_dir(p,ix,i);mindot=minf(mindot,a.normalized().dot(b.normalized()));smallest=minf(smallest,b.length()/a.length());checks_count+=1
  default_max=maxf(rmax,default_max);lower_normal_max=maxf(lower_normal_max,nmax)
  ck(rmax<.000005 and nmax<.002 and rows>=60,"lower anchoring and shading "+str(k)+"/"+str([rmax,nmax,rows]))
  ck(peak>.010 and peak<.07 and mindot>.48 and smallest>.35 and minlen>.992 and hull_miss==0,"noncollapsed, genuinely reformed upper geometry, positive orientation, tracked hull "+str(k)+"/"+str([peak,mindot,smallest,minlen,hull_miss]))
  shape_peaks.append(peak);min_normal_dots.append(mindot);mesh_shapes.append(exported)
  deformed_bounds.append([v3(new_fx._parts[k].custom_aabb.position),v3(new_fx._parts[k].custom_aabb.end)])
 ck(base_same and native_base_n<.0003,"identical R1/R2 base vertices, UV and topology; bounded unit-normal roundtrip "+str([native_base_dist,native_base_n,native_base_uv,native_index_diff]))
 ck(field_changes>380,"not a cosmetic token blend")
 var t0:Image=old._mats[0].albedo_texture.get_image();var t1:Image=new_fx._mats[0].albedo_texture.get_image()
 ck(t0.get_mipmap_count()==t1.get_mipmap_count() and t1.get_mipmap_count()==8,"eight mip levels both")
 t0.clear_mipmaps();t1.clear_mipmaps();t0.convert(Image.FORMAT_RGBA8);t1.convert(Image.FORMAT_RGBA8)
 var pre:=t0.get_data();var post:=t1.get_data();var bottom_changes:=0;var guards:=0;var top_changes:=0;var colors:=0;var mass0:=0;var mass1:=0
 for y in 192:
  for x in 384:
   var idx=(y*384+x)*4
   colors+=int(pre[idx]!=post[idx] or pre[idx+1]!=post[idx+1] or pre[idx+2]!=post[idx+2])
   if 1.-(float(y)+.5)/192.<=.29:bottom_changes+=int(pre[idx+3]!=post[idx+3])
   else:top_changes+=int(pre[idx+3]!=post[idx+3]);mass0+=pre[idx+3];mass1+=post[idx+3]
   if (x%128)<16 or (x%128)>=112:guards+=int(post[idx+3]!=0)
 ck(colors==0 and bottom_changes==0 and guards==0 and top_changes>5000 and absf(float(mass1)/mass0-1.)<.002,"unchanged RGBA root and clear guards, redistributed upper alpha mass")
 for f in [old,new_fx]:f.update_observer(Vector3(2,0,0))
 var samples:Array=[];var on_steps:=0;var wmin:=1.;var wmax:=0.;var dmax:=0.;var dsums:=0.;var amax:=0.;var maxwstep:=0.;var last:Array=[];var stable:=true
 for i in 5:last.append(null)
 for j in range(605):
  old.advance(1./60);new_fx.advance(1./60);var ws:Array=[]
  for i in 5:
   var x:MeshInstance3D=new_fx._parts[i];var y:MeshInstance3D=old._parts[i]
   if x.visible!=y.visible or x.transform!=y.transform:stable=false
   var a:=x.get_blend_shape_value(0);var b:=x.get_blend_shape_value(1);var now:=Vector2(a,b)
   amax=maxf(amax,absf(old._mats[i].albedo_color.a-new_fx._mats[i].albedo_color.a))
   if x.visible:
    on_steps+=1;wmin=minf(wmin,minf(a,b));wmax=maxf(wmax,maxf(a,b));dsums=maxf(dsums,a+b)
    if last[i]!=null:maxwstep=maxf(maxwstep,now.distance_to(last[i]))
    last[i]=now
   else:last[i]=null
   ws.append([a,b])
  if j%6==0:samples.append({"at_s":old._clock,"weights":ws})
 ck(stable and amax==0.,"605 steps same transform, visibility, and alpha on all five")
 ck(on_steps>1900 and wmax>.70 and wmin>=-.00001 and dsums<=1.00001 and maxwstep<.09,"actual native blend weights flow, positive convex bounds")
 new_fx.set_reduced(true);var before:Array=[];var after:Array=[]
 for j in 2:before.append([new_fx._parts[j].get_blend_shape_value(0),new_fx._parts[j].get_blend_shape_value(1)])
 new_fx.advance(7.)
 for j in 2:after.append([new_fx._parts[j].get_blend_shape_value(0),new_fx._parts[j].get_blend_shape_value(1)])
 ck(before==after and before[0]!=[0.,0.] and before[0]!=before[1],"reduced two nonidentical stationary actual upper morphs")
 var out={"asset":"M-STEAM-002 R2","checks":checks,"failures":bad,"native_geometry_shape_arrays_exposed":raw_readback,"native_shape_count":2,"original_position_uv_indices_identical":base_same,"base_n_error_after_native_reencode":native_base_n,"base_pos_error_m":native_base_dist,"base_uv_error":native_base_uv,"base_index_mismatch_count":native_index_diff,"positive_upper_vertices_changed":field_changes,"maximum_anchor_m":default_max,"maximum_anchor_normal_delta":lower_normal_max,"peak_upper_displacements_m":shape_peaks,"minimum_source_to_target_face_orientation_cosine":min_normal_dots,"triangle_pairs_checked":checks_count,"native_hulls":deformed_bounds,"raw_imported_atlas_RGBA_root_changes":bottom_changes,"guard_nonzero":guards,"upper_changed_pixels":top_changes,"upper_alpha_mass_R1_R2":[mass0,mass1],"RGB_changes":colors,"paired_steps":605,"observed_weighted_visible_samples":on_steps,"strongest_actual_weight":wmax,"max_weight_sum":dsums,"max_between_visible_frames_weight_step":maxwstep,"max_native_opacity_difference":amax,"scope":"Native Godot headless data and node behavior; no native optical frame or allocated GPU time."}
 save(OS.get_environment("FELL_RECEIPTS")+"/morph.json",out)
 var dest:=OS.get_environment("FELL_MORPH_EXPORT")
 if dest!="":save(dest+"/native-morphs.json",{"readback":raw_readback,"native_R2_base_normals":decoded_global_normals,"targets":mesh_shapes,"frames":samples,"still":before})
 quit(0 if bad.is_empty() else 1)
