"""Prepare exact locally authored Tressa source bindings for the multi-asset Blender photograph; temporary project material pack is never a new delivered asset."""
import sys,runpy,bpy
from pathlib import Path
p=sys.argv.index('--');table=Path(sys.argv[p+1]);dest=Path(sys.argv[p+2]).resolve();sys.argv=sys.argv[:p+2]
s=runpy.run_path(str(table/'author/render_actual.py'));bpy.ops.file.pack_all();bpy.data.libraries.write(str(dest),set(s['slots'].values()),path_remap='NONE',fake_user=True,compress=True);print('ACTUAL_TRESSA_MATERIALS',list(s['slots']))
