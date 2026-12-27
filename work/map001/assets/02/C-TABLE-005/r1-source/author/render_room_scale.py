"""Two broader proof cameras for the existing source rendering rig. Includes entire four-pad contact silhouette rather than clipping the leading foot like the first draft. This adds an observation, not a new asset."""
from pathlib import Path
import sys,runpy,bpy
from mathutils import Vector
p=sys.argv.index('--');root=Path(sys.argv[p+1]).resolve();pack=Path(sys.argv[p+2]).resolve();labels=sys.argv[p+3:]
sys.argv=sys.argv[:p+1]+[str(root),str(pack)];d=runpy.run_path(str(root/'author/render_actual.py'))
scene=d['s'];eye=d['eye'];cam=d['cam'];aim=d['aim']
views={'full-writing-desk':((-1.25,-1.68,1.19),(0,-.018,.363),40),'document-side':((.92,.98,.77),(.035,.06,.435),34)}
for lab in labels:
 loc,tar,lens=views[lab];eye.location=loc;aim(eye,tar);cam.lens=lens
 scene.render.resolution_x=895;scene.render.resolution_y=660;scene.cycles.samples=104;scene.cycles.adaptive_threshold=.015;scene.render.filepath=str(root/'previews'/(lab+'.png'));bpy.ops.render.render(write_still=True);print('TRUE_DESK_SUMMARY_CAMERA',lab,flush=True)
