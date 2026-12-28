"""Inside Blender, reopen saved .blend with no donor files needed for materials."""
import bpy,sys,json,hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];R=Path(args[0]).resolve()
t={}
for im in bpy.data.images:
 if im.source=='FILE':
  if not im.packed_file:raise ValueError('Unpacked image '+im.name)
  im.pixels[0] # force decode
  t[im.name]={'bytes':im.packed_file.size,'size':list(im.size),'sha256':hashlib.sha256(bytes(im.packed_file.data)).hexdigest()}
d={}
for o in bpy.data.objects:
 if o.type!='MESH' or not o.name.startswith('SM_Fenwick_'):continue
 d[o.name]={'triangles':len(o.data.polygons),'uv_sets':len(o.data.uv_layers),'bound_finish':[i.name for i in o.data.materials]}
expected=json.loads((R/'proof/geometry.json').read_text())['Near']['triangles'];assert sum(v['triangles']for v in d.values())==expected,(expected,d.keys())
r={'engine':'Blender '+bpy.app.version_string,'scope':'Reopened original editable .blend, forced decoding of all packed texture PNGs; the fully parametric source recipe, native OBJ equivalents for all tiers, and physics prefab are separate. No Git LFS transfer implied.','mesh_objects':d,'packed_images':t,'triangles':expected}
(R/'proof/blender-reopen.json').write_text(json.dumps(r,indent=2)+'\n');print('FENWICK_REOPEN',len(d),expected,len(t))
