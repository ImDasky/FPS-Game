"""Verify exact packed held model, produce real same-settings proof pairs."""
import argparse,hashlib,importlib.util,sys
from pathlib import Path
import bpy
H=Path(__file__).resolve().parent
L=importlib.util.spec_from_file_location("service_cold",H/"concrete_bay_final_view.py")
D=importlib.util.module_from_spec(L);L.loader.exec_module(D)
a=argparse.ArgumentParser();a.add_argument("--out",required=True);a.add_argument("--select",nargs="*")
z=a.parse_args(sys.argv[sys.argv.index("--")+1:]);F=Path(bpy.data.filepath)
J=D.D.J(F.parent/"A-WALL-002-Physical-Source.json")
assert hashlib.sha256(F.read_bytes()).hexdigest()==J["exact_editable_sha256"]
s=bpy.context.scene;assert len(s.objects)==4 and s.camera is None and s.unit_settings.scale_length==1.
assert s.unit_settings.system=="METRIC"
r=[s.objects[k]for k in D.ROOTS]
A,B=[s.objects[k]for k in D.PARTS]
assert all(o.matrix_world.is_identity and not o.animation_data for o in (*r,A,B))
for k,name in J["materials"].items():D.MAT[k]=bpy.data.materials[name]
I={v["file"]:v["sha256"]for k,v in J["dependency_pins"]["material_dependencies"].items()if k not in ("HeightSource16","LowFrequencyPhysicalOnly")}
for n,p in I.items():
 q=bpy.data.images[n]
 assert q.packed_file and list(q.size)==[2048,2048] and q.filepath=="//Maps/"+n
 assert hashlib.sha256(bytes(q.packed_file.data)).hexdigest()==p
c=bpy.data.collections.new("Excluded art-witness controls");s.collection.children.link(c)
F,_=D.section(True,c,r[0],True)
proof=D.prove(A,B,F)
assert proof==J["actual_physical_proof"],"cold reopened exact geometry proof differs"
print("A-WALL-002 COLD REOPEN PACKED PBR + all exact physical tests passed",len(I),flush=True)
D.D.S(H/z.out,{
  "cold_saved_A-WALL-002_exact_sha256":J["exact_editable_sha256"],
  "all_physical_seat_recess_lod_and_caps_reproduced":True,
  "actual_cold_packed_source_maps":I,
  "metres":J["world_m_nominal_w_h_d"],
  "exact_cold_shapes":J["triangles"],"runtime_gpu_or_art_approval":False})
