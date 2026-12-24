extends SceneTree
func _initialize()->void:call_deferred('run')
func run()->void:
 var scene=load('res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn');var w=scene.instantiate();root.add_child(w);await process_frame
 var result={};var fail=false
 for label in ['Near/FrontBoard', 'Near/RearBoard', 'Near/NicheLiner', 'Near/ClosedBack', 'Near/CastSill', 'Near/EndChannels', 'Far/FrontBoard', 'Far/RearBoard', 'Far/NicheLiner', 'Far/ClosedBack', 'Far/CastSill', 'Far/EndChannels']:
  var node:MeshInstance3D=w.get_node(label);var m=node.mesh;var ar=m.surface_get_arrays(0);var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var nr:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var ids:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var ta=ar[Mesh.ARRAY_TANGENT];var count=0 if ta==null else ta.size()/4
  if ids.is_empty():
   for i in v.size():ids.append(i)
  var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
  for i in ids:st.set_normal(nr[i]);st.set_uv(uv[i]);st.add_vertex(v[i])
  st.generate_tangents();var mik=st.commit_to_arrays();var mt:PackedFloat32Array=mik[Mesh.ARRAY_TANGENT];var wrong_direction=0;var wrong_w=0;var low=1.
  if count==v.size():
   for i in ids.size():
    var idx=ids[i];var aa=Vector3(ta[4*idx],ta[4*idx+1],ta[4*idx+2]);var bb=Vector3(mt[4*i],mt[4*i+1],mt[4*i+2]);var dp=aa.dot(bb)
    low=minf(low,dp)
    if dp<.965:wrong_direction+=1
    if signf(mt[4*i+3])!=signf(ta[4*idx+3]):wrong_w+=1
  var record={'label':label,'vertices':v.size(),'native_tangents':count,'corner_indices':ids.size(),'reconstructed_mikk_corners':mt.size()/4,'direction_less_than_0.965':wrong_direction,'wrong_sign':wrong_w,'minimum_dot':low,'meaning':'native engine Mikk vs completely reconstructed corner frame'};result[label]=record
  if count!=v.size() or wrong_direction>0 or wrong_w>0:fail=true
 var f=FileAccess.open(OS.get_environment('WALL_OUT')+'/native-tangents.json',FileAccess.WRITE);f.store_string(JSON.stringify(result,'  ')+'\n');print(JSON.stringify(result));w.free();quit(5 if fail else 0)
