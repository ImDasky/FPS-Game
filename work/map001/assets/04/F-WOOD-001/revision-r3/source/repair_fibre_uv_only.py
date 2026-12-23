"""Repair only the collapsed cap-fiber UV chart; export actual native tangents."""
import hashlib,json,struct,sys
from pathlib import Path
import bpy

S=Path(__file__).resolve().parent
ROOT=S.parent;before=ROOT.parent/"F-WOOD-001-R2"
inp=before/"source/F-WOOD-001.blend";out=S/"F-WOOD-001.blend"
p=ROOT/"proof"
reopen="--reopen-proof" in sys.argv
assert Path(bpy.data.filepath).resolve()==(out if reopen else inp).resolve()
metric=json.loads((before/"proof/source_metrics.json").read_text())

def positions_fingerprints():
  result={}
  for o in bpy.context.scene.objects:
    if o.type not in ("MESH","EMPTY","CAMERA","LIGHT"):continue
    h=hashlib.sha256()
    def put(values):
      v=list(values);h.update(struct.pack("<"+"d"*len(v),*v))
    put(q for row in o.matrix_world for q in row)
    if o.parent:h.update(o.parent.name.encode())
    if o.type=="MESH":
      for v in o.data.vertices:put(v.co)
      for p in o.data.polygons:put((len(p.vertices),*p.vertices,*p.normal,p.material_index,p.use_smooth))
      for e in o.data.edges:put((*e.vertices,e.use_edge_sharp))
      for mat in o.data.materials:h.update(mat.name.encode())
    elif o.type=="LIGHT":
      ll=o.data;put((ll.energy,*ll.color,getattr(ll,"size",0.),getattr(ll,"angle",0.)))
    elif o.type=="CAMERA":
      c=o.data;put((c.lens,c.clip_start,c.clip_end,c.sensor_width,c.sensor_height,c.shift_x,c.shift_y))
    result[o.name]=h.hexdigest()
  return result
def uv_hashes():
    result={}
    for n in ("PlankGrain_LOD0","PlankGrain_LOD1","Wrong_Smoothed_Art_Groove"):
        data=bpy.data.objects[n].data
        uv=data.uv_layers["WoodMetricUV"].data
        result[n]=hashlib.sha256(b"".join(struct.pack("<2f",*q.uv) for q in uv)).hexdigest()
    return result
if reopen:
    z=json.loads((p/"uv_relink_source_receipt.json").read_text())
    assert positions_fingerprints()==z["geometry_camera_light_and_binding"]
    assert uv_hashes()==z["new_uv_layer_hashes"]
    z["old_new_physical_mesh_texture_roles_and_stage_equal_on_reopen"]=True
    z["reopened_source_sha256"]=hashlib.sha256(out.read_bytes()).hexdigest()
    (p/"uv_relink_source_receipt.json").write_text(json.dumps(z,indent=2)+"\n")
    print("R3 reopen: only the authored end-fibre UV coordinates change")
    raise SystemExit(0)
physical=positions_fingerprints()
old_uv=uv_hashes()
result={}
texture_bytes={}
for i in bpy.data.images:
    if i.packed_file:
        texture_bytes[i.name]=hashlib.sha256(bytes(i.packed_file.data)).hexdigest()
for name,k in (("PlankGrain_LOD0","detail"),("PlankGrain_LOD1","reduced"),
               ("Wrong_Smoothed_Art_Groove","smooth_wrong")):
    d=bpy.data.objects[name].data; uv=d.uv_layers["WoodMetricUV"].data
    ranges=metric[k]["source_face_counts"]
    changes=set()
    for p0 in d.polygons[ranges["0/0"]:ranges["0/0"]+ranges["0/1"]]:
        if d.materials[p0.material_index].name!="Original_Exposed_Fibre":continue
        for vi,li in zip(p0.vertices,p0.loop_indices):
            c=d.vertices[vi].co
            # Broken axial cap uses its two independent transverse coordinates.
            # Do not modify longitudinal trough UVs or any other material.
            # Native Z is Blender -Y. Keep chart orientation consistent with the intact cap.
            uu=.13+.72*(c.y+.052)/.104
            vv=.14+.70*c.z/.035
            assert 0<uu<1 and 0<vv<1
            uv[li].uv=(uu,vv)
            changes.add(li)
    assert changes and len(changes)%3==0
    result[name]={"cap_exposed_fibre_triangle_count":len(changes)//3,"rewritten_UV_loops":len(changes),
                  "method":"separate Y and Z cap coordinates; no x=1 constant V, all other charts unchanged"}
assert positions_fingerprints()==physical
assert texture_bytes=={i.name:hashlib.sha256(bytes(i.packed_file.data)).hexdigest() for i in bpy.data.images if i.packed_file}
art=bpy.data.collections["F-WOOD-001_Art"]
bpy.ops.object.select_all(action="DESELECT")
hide={}
for ob in art.objects:
    hide[ob.name]=ob.hide_get()
    ob.hide_set(False);ob.select_set(True)
bpy.context.view_layer.objects.active=art.objects["F-WOOD-001_Visual_Pivot"]
operator=bpy.ops.export_scene.gltf
assert "export_tangents" in operator.get_rna_type().properties
operator(filepath=str(ROOT/"prefab/art/f_wood_001.glb"),export_format="GLB",use_selection=True,export_yup=True,
         export_animations=False,export_extras=True,export_normals=True,export_tangents=True,export_texcoords=True)
for ob in art.objects:
    ob.select_set(False);ob.hide_set(hide[ob.name])
assert positions_fingerprints()==physical
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
receipt={"pass":True,"old_source_sha256":hashlib.sha256(inp.read_bytes()).hexdigest(),
         "new_source_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),
         "geometry_camera_light_and_binding":physical,"all_packed_texture_hashes_unchanged":texture_bytes,
         "old_uv_layer_hashes":old_uv,"new_uv_layer_hashes":uv_hashes(),"bounded_regions":result,
         "stock_export_flags":{"normals":True,"tangents":True,"texcoords":True,"y_up":True},
         "scope":"private artwork native export correctness, not real destruction, performance or game placement"}
(p/"uv_relink_source_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
print("F-WOOD R3 cap fibre UV only; explicit native tangent export",result)
