extends SceneTree
const COVE=preload("res://map001/architecture/A-ARCHITECTURAL_TRIM-002/PF_URB_Ceiling_Cove_2m_002.tscn")
var err:=PackedStringArray();var records={}
func ck(b:bool,n:String)->void:
	if not b:err.append(n)
func _initialize()->void:call_deferred("run")
func casts(m:Mesh,pt:Vector2)->float:
	var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX];var best:=-1.
	for i in range(0,idx.size(),3):
		var p0:=v[idx[i]];var p1:=v[idx[i+1]];var p2:=v[idx[i+2]]
		var base:=Vector2(p0.x,p0.y);var b:=Vector2(p1.x,p1.y)-base;var c:=Vector2(p2.x,p2.y)-base;var ray:=pt-base;var den:=b.cross(c)
		if absf(den)<.000000001:continue
		var w1:=ray.cross(c)/den;var w2:=b.cross(ray)/den
		if w1>=-.000001 and w2>=-.000001 and w1+w2<=1.000001:best=maxf(best,p0.z+w1*(p1.z-p0.z)+w2*(p2.z-p0.z))
	return best
func signature(node:MeshInstance3D,left:bool,miter:bool)->Dictionary:
	var a=node.mesh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var d={}
	for i in range(v.size()):
		var lx:=v[i].z if left and miter else (2.-v[i].z if (not left and miter) else (0. if left else 2.))
		if absf(v[i].x-lx)>.00001:continue
		var w:=node.to_global(v[i]);var key:=str(Vector3i((w*100000.).round()))
		if not d.has(key):d[key]=[]
		d[key].append(uv[i])
	return d
func compare(a:Dictionary,b:Dictionary)->Dictionary:
	var missing:=0;var wrong_uv:=0
	for k in a:
		if not b.has(k):missing+=1;continue
		for u1 in a[k]:
			var found:=false
			for u2 in b[k]:
				var delta:Vector2=u1-u2;delta-=Vector2(roundf(delta.x),roundf(delta.y))
				if delta.length()<.00001:found=true
			if not found:wrong_uv+=1
	return {'unique_A':a.size(),'unique_B':b.size(),'mismatched_geometry':missing,'mismatched_uv':wrong_uv}
func variant(baked:Mesh,l:bool,r:bool,flip:bool,cl:bool,cr:bool)->Mesh:
	var m=baked.duplicate();m.inside_left=l;m.inside_right=r;m.mirror_run_uv=flip;m.cap_left=cl;m.cap_right=cr;return m
func node_for(m:Mesh,loc:Vector3,turn:bool)->MeshInstance3D:
	var n:=MeshInstance3D.new();n.mesh=m;n.position=loc
	if turn:n.rotation.y=-.5*PI
	root.add_child(n);return n
func export_node(n:MeshInstance3D, name:String)->void:
	var a=n.mesh.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var nr:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ind:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var vs:=[];var ns:=[];var us:=[]
	for i in range(v.size()):
		var p=n.to_global(v[i]);var d:Vector3=n.global_transform.basis*nr[i]
		vs.append([p.x,p.y,p.z]);ns.append([d.x,d.y,d.z]);us.append([uv[i].x,uv[i].y])
	var f=FileAccess.open(OS.get_environment('COVE_OUT')+'/'+name+'.readback.json',FileAccess.WRITE)
	f.store_string(JSON.stringify({'p':vs,'n':ns,'uv':us,'idx':Array(ind)}))
func run()->void:
	var base:Node3D=COVE.instantiate();root.add_child(base);await process_frame
	ck(base.find_children("*","CollisionObject3D",true,false).is_empty(),"overhead-only/no blocker")
	for lod in ['Near','Far']:
		var n:MeshInstance3D=base.get_node(lod);var m=n.mesh;ck(m.get_surface_count()==1,"shared one-surface mesh "+lod)
		var mat:StandardMaterial3D=n.material_override
		ck(mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.ao_texture,lod+" exact material maps loaded")
		var a=m.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var nr:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		var deg:=0;var flipped:=0;var uvbad:=0;var weld={};var notclosed:=0
		for i in range(0,idx.size(),3):
			var i0:=idx[i];var i1:=idx[i+1];var i2:=idx[i+2];var cr:Vector3=(v[i2]-v[i0]).cross(v[i1]-v[i0])
			if cr.length()<.000000001:deg+=1
			if cr.normalized().dot((nr[i0]+nr[i1]+nr[i2]).normalized())<.65:flipped+=1
			if absf((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]))<.0000000001:uvbad+=1
			for e in [[i0,i1],[i1,i2],[i2,i0]]:
				var u=Vector3i((v[e[0]]*100000.).round());var z=Vector3i((v[e[1]]*100000.).round())
				var k=str(u)+'|'+str(z) if u<z else str(z)+'|'+str(u);weld[k]=weld.get(k,0)+1
		for e in weld:
			if weld[e]!=2:notclosed+=1
		ck(deg+flipped+uvbad+notclosed==0,lod+" topology,true normals,UV,closed standalone")
		var bounds=m.get_aabb();ck(bounds.position.length()<.00001 and (bounds.size-Vector3(2,.184,.152)).length()<.00001,lod+" calibrated bounds")
		var toe:=casts(m,Vector2(.713,.006));var lower:=casts(m,Vector2(.713,.017));var shelf:=casts(m,Vector2(.713,.141));var rebate:=casts(m,Vector2(.713,.152));var sweep:=casts(m,Vector2(.713,.085))
		ck(toe-lower>.005 and shelf-rebate>.009 and .075-sweep>.034,lod+" real two rebates and concavity")
		records[lod]={'tris':idx.size()/3,'verts':v.size(),'closed_nonpaired_edges':notclosed,'inverted':flipped,'degenerate':deg,'uv_collapsed':uvbad,'tangent_values':tang.size(),'lower_setback_mm':1000*(toe-lower),'upper_setback_mm':1000*(shelf-rebate),'sweep_below_flat_chamfer_mm':1000*(.075-sweep),'size_m':[bounds.size.x,bounds.size.y,bounds.size.z],'loaded_material':mat.resource_path}
		export_node(n,lod)
		var y:=2.816;var anchor:=Vector3(0,y,0);var bpos:=Vector3(2,y,0)
		var a0:=node_for(variant(m,false,false,false,true,false),anchor,false);var b0:=node_for(variant(m,false,false,false,false,true),bpos,false)
		var straight:=compare(signature(a0,false,false),signature(b0,true,false));ck(straight.mismatched_geometry==0 and straight.mismatched_uv==0 and straight.unique_A>20,lod+' straight join')
		var a1:=node_for(variant(m,false,true,false,true,false),anchor,false);var b1:=node_for(variant(m,true,false,true,false,true),bpos,true)
		var sa:=signature(a1,false,true);var sb:=signature(b1,true,true);var fit:=compare(sa,sb)
		ck(fit.mismatched_geometry==0 and fit.mismatched_uv==0 and fit.unique_A>20,lod+' inside miter and physical UV')
		if lod=='Near':export_node(a1,'ReceiveX');export_node(b1,'ReturnZ')
		b1.position.x+=.012;var reject:=compare(sa,signature(b1,true,true))
		ck(reject.mismatched_geometry==fit.unique_A,lod+' planted 12mm geometry error')
		b1.position.x-=.012;b1.mesh=variant(m,true,false,false,false,true)
		var baduv:=compare(sa,signature(b1,true,true));ck(baduv.mismatched_uv>8 and baduv.mismatched_geometry==0,lod+' planted wrong mirror/UV')
		records[lod].joins={'straight':straight,'inside90':fit,'false_12mm_geometry':reject,'false_wrong_uv':baduv}
		for obj in [a0,b0,a1,b1]: obj.free()
	ck(records.Far.tris<records.Near.tris*.83,'LOD cost reduction');ck(base.get_node('Near').visibility_range_end==base.get_node('Far').visibility_range_begin,'LOD transfer')
	var paired:PackedScene=load("res://map001/architecture/A-ARCHITECTURAL_TRIM-002/PF_URB_Cove_InsideCorner_Test_002.tscn")
	var installed:Node3D=paired.instantiate();root.add_child(installed)
	for l in ['Near','Far']:
		var rx:MeshInstance3D=installed.get_node('Incoming/'+l);var rz:MeshInstance3D=installed.get_node('Return/'+l)
		var shipped:=compare(signature(rx,false,true),signature(rz,true,true))
		ck(shipped.mismatched_geometry==0 and shipped.mismatched_uv==0,'shipped assembly exact seam '+l)
		records[l].shipped_native_corner=shipped
		if l=='Near':export_node(rx,'ReceiveX');export_node(rz,'ReturnZ')
	installed.free()
	var stop_scene:PackedScene=load("res://map001/architecture/A-ARCHITECTURAL_TRIM-002/PF_URB_Cove_Finished_Stop_002.tscn");var st:Node3D=stop_scene.instantiate();root.add_child(st)
	for l in ['Near','Far']:
		var ob:MeshInstance3D=st.get_node(l);var mm:Mesh=ob.mesh;var a=mm.surface_get_arrays(0);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX];var nr:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var bad=0;var degen=0;var edges={};var wrong=0;var baduv=0
		for i in range(0,ii.size(),3):
			var i0:=ii[i];var i1:=ii[i+1];var i2:=ii[i+2]
			var cr:Vector3=(v[i2]-v[i0]).cross(v[i1]-v[i0])
			if cr.length()<1.e-9:degen+=1
			if cr.normalized().dot((nr[i0]+nr[i1]+nr[i2]).normalized())<.65:wrong+=1
			if absf((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]))<1.e-10:baduv+=1
			for e in [[i0,i1],[i1,i2],[i2,i0]]:
				var q=Vector3i((v[e[0]]*100000.).round());var z=Vector3i((v[e[1]]*100000.).round());var k=str(q)+'|'+str(z) if q<z else str(z)+'|'+str(q);edges[k]=edges.get(k,0)+1
		for k in edges:
			if edges[k]!=2:bad+=1
		var rear0:=casts(mm,Vector2(1.85,.172));var rear1:=casts(mm,Vector2(1.94,.172));var rear2:=casts(mm,Vector2(1.992,.172))
		ck(rear0>.148 and rear1<rear0-.020 and rear2<rear1-.05 and rear2>.015,l+' physical round return')
		ck(degen+bad+wrong+baduv==0,l+' closed finite termination')
		ck((mm.get_aabb().size-Vector3(2.,.184,.152)).length()<.00001,l+' term same 2m envelope')
		records[l].formed_terminal={'tris':ii.size()/3,'bad_edges':bad,'degenerate':degen,'wrong_winding':wrong,'uv_bad':baduv,'street_projection_mm_at_x1850_1940_1992':[1000*rear0,1000*rear1,1000*rear2]}
		export_node(ob,'FinishedStop'+l)
	st.free()
	records['minimum_clearance_over_nominal_1p70m_body_m']=2.816-1.7;records['ceiling_plane_y_m']=2.816+.184
	records['engine']=Engine.get_version_info().string;records['errors']=Array(err);records['pass']=err.is_empty()
	var out=FileAccess.open(OS.get_environment('COVE_OUT')+'/native-geometry-fit.json',FileAccess.WRITE);out.store_string(JSON.stringify(records,'  ')+'\n');print(JSON.stringify(records))
	base.free();quit(0 if err.is_empty() else 1)
