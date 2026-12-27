"""R4.1 original source inspection. Run via Blender --python this_file -- R4_RENDER_PY R1 COMPOSITE_R41 DONOR1 DONOR2 A_WALL006_NATIVE OUTPUT_PNG.
DOVE_VIEW=eye|no-window|no-pads|grazing|clay use the exact geometry fixture. DOVE_W/DOVE_H/SAMPLES are explicit.
The two area softboxes provide diagnostic illumination, not visible disks representing missing fixtures. Their
glossy and transmission visibility is disabled equally in matched A/B; the actual built opposite A-WALL-006 remains visible.
No image-based stand-in, decal or synthesized reflection."""
import bpy,runpy,sys,json,hashlib
from bpy.app.handlers import persistent
from pathlib import Path
@persistent
def control_softboxes(scene,*_):
 for o in bpy.data.objects:
  if o.type=='LIGHT' and o.data.type=='AREA':
   o.visible_glossy=False;o.visible_transmission=False;o.data.specular_factor=0.0
bpy.app.handlers.render_pre.append(control_softboxes)
i=sys.argv.index('--')+1;render=Path(sys.argv.pop(i));out=Path(sys.argv[-1]);runpy.run_path(str(render.resolve()),run_name='__main__')
n=out.with_suffix('.json');data=json.loads(n.read_text());data.update(revision='R4.1 single shared optical film',lighting='Softboxes illuminate but are not fictitious visible light disks. Real reflected opposite geometry, no painted room.',source='Actual archived R1 + actual new R4 profile/sill + new joined-boundary R4.1 visual render mesh; opposing original A-WALL-006; exact CC0 donors; isolated, not a running Godot game image.');n.write_text(json.dumps(data,indent=2)+'\n')
