"""Geometry-only replay of original Orchard/Wicklow wall-oblique PBR camera and lights. No asset edits.
Arguments: -- Orchard source root, exact registered Wicklow stock root, output .png.
The original assembly scorer hash-checks the source wall meshes/maps before setup."""
from pathlib import Path
from mathutils import Vector
import sys,runpy,bpy
args=sys.argv[sys.argv.index("--")+1:]; assert len(args)==3
R,H,D=map(lambda s:Path(s).resolve(),args)
sys.argv=sys.argv[:sys.argv.index("--")+1]+[str(R),str(H)]
q=runpy.run_path(str(R/"author/render_actual_wall.py"));s=q["s"];o=q["o"];cam=q["cam"]
p,t,l,w,h=q["poses"]["wall-oblique-seating"];o.location=p;q["aim"](o,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h
clay,b,n=q["mat"]("Textureless neutral grey, no normals",(.235,.235,.235),.76)
for ob in s.objects:
 if ob.type=="MESH":
  for i in range(len(ob.data.materials)): ob.data.materials[i]=clay
assert not any(n.type=="TEX_IMAGE"for n in clay.node_tree.nodes)
s.render.filepath=str(D);bpy.ops.render.render(write_still=True)
print("ORCHARD_MATCHED_CONTEXT_CLAY",w,h,l,tuple(o.location),tuple(o.rotation_euler),flush=True)
