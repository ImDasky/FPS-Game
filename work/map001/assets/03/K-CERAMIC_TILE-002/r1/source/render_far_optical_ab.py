"""One independent, matched optical experiment, retaining R1 unchanged. Import the exact R1 native-source OBJ setup; render Far with the stock original registered normal instead of the full near-frequency residual. Same locked campaign scene and camera as 08; add two matched low-eye close-inspection views where only the normal-map binding is switched. Diagnostic close forces Far and is not an LOD runtime view."""
from pathlib import Path
import sys
r=Path(sys.argv[-1]).resolve(); original=(r/'source/render_bramridge.py').read_text(); prior,tail=original.split('rows=[]\n',1)
exec(compile(prior,str(r/'source/render_bramridge.py'),'exec'),globals())
s.render.threads=2;O=r/'previews/tier-normal-ab';O.mkdir(exist_ok=True,parents=True)
matched=spec[-1]; v=(close[0]-.26,close[1]+.16,close[2]+.18)
spec=[('09-far-original-player-matched',*matched[1:]),('10-far-residual-inspection',v,target,53,(600,422),'pbr','rake','Far'),('11-far-original-inspection',v,target,53,(600,422),'pbr','rake','Far')]
tail=tail.replace("o.data.materials[0]=clay if style=='gray'else m","o.data.materials[0]=fallback if name in ['09-far-original-player-matched','11-far-original-inspection'] else m")
tail=tail.replace("actual-registered-quarry-floor-render.json","actual-optical-far-pair-render.json")
tail=tail.replace("Four exact repeated 2.26m genuine source floor periods", "One-variable matched Far normal selection. View 09 equals base view 08 except original source normal; views 10/11 same deliberately forced Far inspection location, geometry, color, roughness, camera and light, only registered normal treatment differs. Four exact repeated 2.26m genuine source floor periods")
rows=[];exec(compile(tail,str(r/'source/render_far_optical_ab.py'),'exec'),globals())
