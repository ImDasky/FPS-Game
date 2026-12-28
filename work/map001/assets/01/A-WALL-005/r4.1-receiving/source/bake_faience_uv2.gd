extends SceneTree
## Accurate lightmap transfer from immutable editable OBJ, two near ceramic roles only.
## Full native vertex data and all winding retained; only secondary chart coordinates and chart seams added.
const P="res://assets/map001/architecture/A-WALL-005/"
const S=3.84
const R=.16
const B=S+R*PI*.5
func _initialize():call_deferred("go")
func decode(p:Vector3)->Vector2:
 if p.x<=S:return Vector2(p.x,p.z-.25)
 if p.z<=.09:return Vector2(B+.09-p.z,p.x-4.)
 var xx=float(p.x)-S;var zz=float(p.z)-.09
 return Vector2(S+R*atan2(xx,zz),sqrt(xx*xx+zz*zz)-R)
func go():
 var plan=JSON.parse_string(FileAccess.get_file_as_string("res://manufacture-charts.json"));var work=OS.get_environment("SABLE_BAKE");var result={}
 for name in ["GlazedField","FormedListel"]:
  var h=plan[name];var units:Array=h.units;var stretch=float(h.density);var dims:Vector2i=Vector2i(int(h.hint[0]),int(h.hint[1]))
  var sm=load(P+"SM_URB_Sablewick"+name+"_005.obj") as Mesh;var a:Array=sm.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var tn:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  var u:PackedVector2Array=[];u.resize(v.size());for k in range(v.size()):u[k]=decode(v[k])
  var vv=PackedVector3Array();var nn=PackedVector3Array();var uu=PackedVector2Array();var u2=PackedVector2Array();var tt=PackedFloat32Array();var jj=PackedInt32Array()
  var direct_uv2:=PackedVector2Array();direct_uv2.resize(v.size());var keyed:Dictionary={};var counts={};var end_idx=0;var outside=0;var deg=0;var grouped:Dictionary={}
  for g in range(units.size()):
   var hh=units[g].bounds;var rowtag=roundi(float(hh[2])*1000000.)
   if not grouped.has(rowtag):grouped[rowtag]=[]
   grouped[rowtag].append(g)
  var rowids=grouped.keys();rowids.sort()
  for i in range(0,ix.size(),3):
   var a0=ix[i];var a1=ix[i+1];var a2=ix[i+2];var ss=(u[a0].x+u[a1].x+u[a2].x)/3.;var ym=(v[a0].y+v[a1].y+v[a2].y)/3.
   var yt=rowids[0]
   for rk in rowids:
    if ym+0.000001>=float(rk)*.000001:yt=rk
   var row:Array=grouped[yt];var slice=0
   for k in row:
    if ss>=float(units[k].bounds[0])-.000001:slice=k
   var ed=units[slice];var b=ed.bounds;var s0:float=b[0];var s1:float=b[1];var y0:float=b[2];var y1:float=b[3]
   var backs=int(absf(u[a0].y-.0035)<.000002)+int(absf(u[a1].y-.0035)<.000002)+int(absf(u[a2].y-.0035)<.000002);var chart=0
   if backs==3:chart=1
   elif backs>0:
    var ds=maxf(u[a0].x,maxf(u[a1].x,u[a2].x))-minf(u[a0].x,minf(u[a1].x,u[a2].x))
    var dy=maxf(v[a0].y,maxf(v[a1].y,v[a2].y))-minf(v[a0].y,minf(v[a1].y,v[a2].y))
    var cap=dy<.0000007 if name=="GlazedField" else ds>.000002
    if cap:chart=2 if ym<(y0+y1)*.5 else 3
    else:chart=4 if ss<(s0+s1)*.5 else 5
   var patch=ed.charts[chart];var nr=slice*6+chart;counts[nr]=counts.get(nr,0)+1
   for k in [a0,a1,a2]:
    var key=Vector2i(k,nr);var dest:int
    if keyed.has(key):dest=keyed[key]
    else:
     var p=v[k];var sq=u[k];var xy=Vector2(sq.x-s0,p.y-y0) if chart<2 else (Vector2(sq.x-s0,sq.y) if chart<4 else Vector2(sq.y,p.y-y0))
     var uvp=xy*stretch+Vector2(float(patch[0]),float(patch[1]))
     if uvp.x<float(patch[0])-.02 or uvp.y<float(patch[1])-.02 or uvp.x>float(patch[0])+float(patch[2])+.02 or uvp.y>float(patch[1])+float(patch[3])+.02:outside+=1
     dest=vv.size();keyed[key]=dest;vv.append(p);nn.append(n[k]);uu.append(uv[k]);u2.append(uvp/Vector2(dims));direct_uv2[k]=uvp/Vector2(dims);for j in range(4):tt.append(tn[k*4+j])
    jj.append(dest)
  for i in range(0,jj.size(),3):
   if abs((u2[jj[i+1]]-u2[jj[i]]).cross(u2[jj[i+2]]-u2[jj[i]]))<1.e-14:deg+=1
  var out:Array=[];out.resize(Mesh.ARRAY_MAX);out[Mesh.ARRAY_VERTEX]=vv;out[Mesh.ARRAY_NORMAL]=nn;out[Mesh.ARRAY_TEX_UV]=uu;out[Mesh.ARRAY_TEX_UV2]=u2;out[Mesh.ARRAY_TANGENT]=tt;out[Mesh.ARRAY_INDEX]=jj
  var m=ArrayMesh.new();m.resource_name="Sablewick R4.1 | "+name+" | registered manufacturing charts";m.lightmap_size_hint=dims;m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,out);m.surface_set_name(0,"Original fired assembly")
  # All source hard/UV seams in these genuine two OBJs already separate the six bearing surfaces.
  # Preserve ORIGINAL vertex sequence and Godot 4.8's attribute bytes: a second octahedral vector quantization
  # visibly contributes no new geometry but needlessly changes shading basis low bits.
  if vv.size()!=v.size():push_error("R4.1 exact primary transfer requires single chart per imported vertex");quit(5);return
  var ordered=original_with_uv2(a,direct_uv2)
  var packed=ArrayMesh.new();packed.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ordered)
  var layout=packed.get("_surfaces");var source=sm.get("_surfaces")
  if source.size()!=1 or layout.size()!=1 or (int(source[0].format)^int(layout[0].format))!=(1<<Mesh.ARRAY_TEX_UV2):push_error("Unexpected engine serialization layout; do not guess normal format");quit(6);return
  if layout[0].vertex_data.size()!=source[0].vertex_data.size() or layout[0].index_data!=source[0].index_data:push_error("Source vertex/index ordering changed");quit(7);return
  layout[0].vertex_data=source[0].vertex_data;layout[0].name="Original fired assembly | registered charts"
  var final=ArrayMesh.new();final.set("_surfaces",layout);final.resource_name=m.resource_name;final.lightmap_size_hint=dims
  if sm.shadow_mesh:
   var shadow=ArrayMesh.new();shadow.set("_surfaces",sm.shadow_mesh.get("_surfaces"));final.shadow_mesh=shadow
  var dest=work+"/SM_URB_Sablewick"+name+"Charted_005.res";var code=ResourceSaver.save(final,dest,ResourceSaver.FLAG_COMPRESS)
  result[name]={"expected_triangles":118944 if name=="GlazedField" else 36716,"physical_triangles":ix.size()/3,"output_triangles":jj.size()/3,"original_indexed_vertices":v.size(),"vertices_including_chart_splits":vv.size(),"used_charts":counts.size(),"specified_charts":h.island_count,"unresolved_uv2_triangles":deg,"vertices_outside_assigned_bounds":outside,"file_bytes":FileAccess.get_file_as_bytes(dest).size(),"error":code,"hint":h.hint}
  print(name," ",result[name])
 var r=FileAccess.open(OS.get_environment("SABLE_BAKE_RECEIPT"),FileAccess.WRITE);r.store_string(JSON.stringify(result,"  ")+"\n");r.close();quit()
func original_with_uv2(source:Array,secondary:PackedVector2Array)->Array:
 var x=source.duplicate();x[Mesh.ARRAY_TEX_UV2]=secondary;return x
