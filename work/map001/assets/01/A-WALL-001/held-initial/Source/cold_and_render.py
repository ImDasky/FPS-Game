"""Cold reopen master; verify packed maps, source pose and exact proof before rendering reviewed frames."""
import bpy,json,hashlib,importlib.util,sys
from pathlib import Path
P=Path(__file__).resolve().parent
q=importlib.util.spec_from_file_location("map001_reopened_verified_wall",P/"wall.py")
D=importlib.util.module_from_spec(q);q.loader.exec_module(D)
f=Path(bpy.data.filepath)
R=D.D.J(f.parent/"A-WALL-001-authored-close.json")
assert D.D.H(f)==R["authoring_sha256"]
G=bpy.context.scene
near=G.objects[D.ORIGIN]; far=G.objects["A_WALL_001_Far"]
N=[G.objects[x]for x in D.NAMES];F=[G.objects["LOD1 "+x]for x in D.NAMES]
assert len(G.objects)==8 and len(near.children)==len(far.children)==3 and G.camera is None
assert G.unit_settings.system=="METRIC" and G.unit_settings.scale_length==1.
assert not any(x.type!="MESH" or x.animation_data or not x.matrix_world.is_identity for x in N+F)
C={}
for k,p in R["original_PBR"]["all_materials"].items():
 D.T[k]=bpy.data.materials[p["stable_material_ID"]]
 for n in p["map_sources"].values():
  im=bpy.data.images[n["name"]]
  assert im.packed_file and im.filepath=="//Maps/"+im.name and im.packed_files[0].filepath==im.filepath
  assert list(im.size)==[2048,2048] and hashlib.sha256(bytes(im.packed_file.data)).hexdigest()==n["sha256"]
  C[im.name]=n["sha256"]
assert len(C)==9 and near.matrix_world.is_identity and far.matrix_world.is_identity
cx=bpy.data.collections.new("Excluded neutral and two-bay study");G.collection.children.link(cx)
flat=D.make_flat(cx,near);bpy.context.view_layer.update()
Q=D.measure(N,F,flat,R["physical_proof"]["canonical_end_20_split_courses_each"],
            R["physical_proof"]["native_far_20_split_courses_each"])
assert Q==R["physical_proof"],"geometry after cold reopen differs"
for x in F:x.hide_set(False)
result={"exact_editable_sha256":D.D.H(f),"actual_source_only_6_meshes_in_2_LOD_collections":True,
 "three_stable_authored_materials_nine_2k_maps":C,"replayed_same_cold_physical_proof":True,
 "metre_lower_left":[0.,0.,0.],"no_runtime_game_or_fixture_objects_saved":True}
print("A-WALL-001 COLD "+json.dumps(result,sort_keys=True),flush=True)
if "--" in sys.argv:
 a=sys.argv[sys.argv.index("--")+1:]
 if a:
  D.rig_render(G,N,F,flat,(near,far),cx,P/a[0],False,a[1:])
