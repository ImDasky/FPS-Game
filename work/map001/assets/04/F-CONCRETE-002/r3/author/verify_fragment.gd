extends SceneTree
var rows:Array=[]
var errors:int=0
func check(k:String,v:bool,value=null):
 rows.append({"check":k,"pass":v,"value":value})
 if not v:errors+=1
func _initialize():call_deferred("run")
func key(u:Vector2)->String:return "%d,%d"%[roundi(u.x*100000.),roundi(u.y*100000.)]
func probe(verts,xx,zz)->float:
 var top=-1.0
 for i in range(0,verts.size(),3):
  var p=verts[i];var a=verts[i+1]-p;var b=verts[i+2]-p;var d=a.x*b.z-a.z*b.x
  if absf(d)<1e-13:continue
  var u=((xx-p.x)*b.z-(zz-p.z)*b.x)/d;var v=(a.x*(zz-p.z)-a.z*(xx-p.x))/d
  if minf(u,v)>-.00001 and u+v<1.00001:top=maxf(top,p.y+a.y*u+b.y*v)
 return top
func run():
 var args=OS.get_cmdline_user_args();var root_path=args[0];var scene=load(root_path+"/F-CONCRETE-002.tscn").instantiate();get_root().add_child(scene);var near=scene.get_node("Near");var far=scene.get_node("Far");var m=near.material_override
 check("Portable full scene at actual relocated receiving path",scene is Node3D and near is MeshInstance3D and far is MeshInstance3D,root_path)
 check("No physics in inert default scene",scene.find_children("*","CollisionObject3D",true,false).is_empty() and scene.find_children("*","CollisionShape3D",true,false).is_empty())
 var proxy=load(root_path+"/collision/COL_URB_CivicPrecastNosing_002.tres")
 check("Optional separate closed convex support loads without modifying layers",proxy is ConvexPolygonShape3D and proxy.points.size()==14,proxy.points.size())
 check("No synthetic metallic or transparency; four native channels",m==far.material_override and m is StandardMaterial3D and m.metallic==0.0 and m.ao_enabled and m.normal_enabled and m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
 check("Manual nonoverlapping LOD switch and cull",near.visibility_range_end==2.5 and far.visibility_range_begin==2.5 and far.visibility_range_end==25)
 var mem=0
 for p in [[m.albedo_texture,"BaseColor"],[m.roughness_texture,"Roughness"],[m.normal_texture,"NormalGL"],[m.ao_texture,"AO"]]:
  var tex=p[0];var im=tex.get_image()
  check("Relocated texture reference: "+p[1],tex.resource_path.ends_with(p[1]+".png") and tex.resource_path.begins_with(root_path))
  check("512 mipmapped native readback: "+p[1],im.get_width()==512 and im.get_height()==512 and im.has_mipmaps(),[im.get_data_size(),im.get_format(),im.get_mipmap_count()]);mem+=im.get_data_size()
 for t in [[near,10008,"Near"],[far,1750,"Far"]]:
  var mesh=t[0].mesh;var label=t[2];check(label+" one native surface",mesh is ArrayMesh and mesh.get_surface_count()==1)
  var a=mesh.surface_get_arrays(0);var pts:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  var bad=0;var bad_uv=0;var bad_norm=0;var low=0;var floatlow=0
  for i in pts.size():
   if not pts[i].is_finite() or not uv[i].is_finite() or not n[i].is_finite() or absf(n[i].length()-1.0)>.002:bad+=1
   if pts[i].y<.0006:low+=1
   if pts[i].y+.004<.0006:floatlow+=1
   if tan.size()==pts.size()*4 and (not is_finite(tan[i*4]) or absf(absf(tan[i*4+3])-1)>.003):bad+=1
  for i in range(0,ix.size(),3):
   var i0=ix[i];var i1=ix[i+1];var i2=ix[i+2];var c=(pts[i1]-pts[i0]).cross(pts[i2]-pts[i0]);var nface=(n[i0]+n[i1]+n[i2]).normalized()
   if c.length()<1e-13 or c.normalized().dot(nface)>-.249:bad_norm+=1
   if absf((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]))<1e-9:bad_uv+=1
  var bb=mesh.get_aabb();check(label+" actual dispatched triangle/UV/normals/tangents/surface count",ix.size()/3==t[1] and uv.size()==pts.size() and n.size()==pts.size() and tan.size()==pts.size()*4 and bad==0,[ix.size()/3,pts.size(),bad])
  check(label+" real scale and grounded on actual vertices",bb.size.x>.152 and bb.size.x<.162 and bb.size.y>.042 and bb.size.y<.048 and bb.size.z>.080 and bb.size.z<.091 and absf(bb.position.y)<.00001 and low>=3,[bb.size.x,bb.size.y,bb.size.z,low])
  check(label+" no bad winding/UV fold",bad_norm+bad_uv==0,[bad_norm,bad_uv]);check(label+" 4mm floating intentionally rejected",floatlow==0)
 var af=near.mesh.surface_get_arrays(0);var az=load("res://qa/NoCoarseRelief.obj").surface_get_arrays(0);var av=af[Mesh.ARRAY_VERTEX];var uv=af[Mesh.ARRAY_TEX_UV];var zv=az[Mesh.ARRAY_VERTEX];var zu=az[Mesh.ARRAY_TEX_UV];var ztbl={}
 for i in zv.size():ztbl[key(zu[i])]=zv[i]
 var unmatched=0;var ky=0.;var minmax={"back":[0.,0.,0,0],"left":[0.,0.,0,0],"right":[0.,0.,0,0]};var top_max_y=0.
 for i in av.size():
  var kv=key(uv[i])
  if not ztbl.has(kv):unmatched+=1;continue
  var d=(av[i]-ztbl[kv])*1000.;ky=maxf(ky,absf(d.y));var x=uv[i].x;var y=1-uv[i].y;var g="";var dd=0.
  if y>=.381 and y<=.614:g="back";dd=d.z
  elif y>=.116 and y<=.351 and x>=.567 and x<=.771:g="left";dd=-d.x
  elif y>=.116 and y<=.351 and x>=.786 and x<=.987:g="right";dd=d.x
  elif y>=.631:top_max_y=maxf(top_max_y,absf(d.y))
  if g!="":
   var o=minmax[g];o[0]=minf(o[0],dd);o[1]=maxf(o[1],dd)
   if dd>.55:o[2]+=1
   if dd<-.55:o[3]+=1
 check("Actual native registered coarse/no-coarse control all position/UV receiver matches",unmatched==0 and ky<.02,[unmatched,ky])
 for g in minmax:
  var o=minmax[g];check(g+" native fracture both protrudes and recesses vs identical no-mineral control",o[0]<-.9 and o[1]>1.0 and o[2]>=3 and o[3]>=2,o)
 check("Formed tread is not raised/lowered by fracture-material chart",top_max_y<.02,top_max_y)
 var faces=near.mesh.get_faces()
 for q in [[-.029,-.0317,-.027],[-.023,-.0248,-.020]]:
  var low=probe(faces,0,q[0]);var a0=probe(faces,0,q[1]);var b0=probe(faces,0,q[2]);var mm=1000*(minf(a0,b0)-low);check("Physical tread groove below two actual raised shoulders at "+str(q[0]),mm>.50,mm)
 check("Far cost reduced >=75% by actual triangles",float(far.mesh.get_faces().size())<float(faces.size())*.25)
 var r={"asset":"F-CONCRETE-002","engine":Engine.get_version_info().get("string"),"method":"Godot headless real clean import and native geometry, not rendered pixels/target performance","host_mount":root_path,"passed":rows.size()-errors,"total":rows.size(),"errors":errors,"decoded_atlas_mip_bytes":mem,"checks":rows}
 var f=FileAccess.open(args[1],FileAccess.WRITE);f.store_string(JSON.stringify(r,"\t")+"\n");f.close();print(rows.size()-errors,"/",rows.size()," native fragment checks");scene.queue_free();quit(1 if errors else 0)
