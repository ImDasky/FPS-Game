extends SceneTree
func _initialize()->void:call_deferred("run")
func run()->void:
    var a:=OS.get_cmdline_user_args()
    var q=JSON.parse_string(FileAccess.get_file_as_string(a[0]));if not q:quit(2);return
    var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
    for row:Array in q.v:
        st.set_normal(Vector3(row[3],row[4],row[5]).normalized());st.set_uv(Vector2(row[6],row[7]));st.set_uv2(Vector2(row[8],row[9]));st.add_vertex(Vector3(row[0],row[1],row[2]))
    for ix in q.i:st.add_index(int(ix))
    st.generate_tangents()
    var m:=st.commit();m.resource_name=a[1].get_file().get_basename();m.lightmap_size_hint=Vector2i(512,512)
    if m.get_faces().size()!=q.i.size() or m.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2].size()!=q.v.size():quit(3);return
    var err=ResourceSaver.save(m,a[1],ResourceSaver.FLAG_BUNDLE_RESOURCES|ResourceSaver.FLAG_OMIT_EDITOR_PROPERTIES)
    print("Native lid stored with ",q.i.size()/3," retained mesh triangles, ",q.v.size()," registered secondary UV vertices: ",err);quit(err)
