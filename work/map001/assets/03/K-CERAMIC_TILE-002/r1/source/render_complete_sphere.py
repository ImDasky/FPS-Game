"""Full, uncropped supplier optical sphere. Preserve original close sphere crop as a separate shot. Same registered source and material, only camera distance changes."""
from pathlib import Path
import sys
r=Path(sys.argv[-1]).resolve();src=(r/'source/render_bramridge.py').read_text();head,body=src.split('rows=[]\n',1);exec(compile(head,str(r/'source/render_bramridge.py'),'exec'),globals())
s.render.threads=2;O=r/'previews/full-sphere';O.mkdir(exist_ok=True,parents=True);f=spec[6];old=Vector(f[1]);target_sphere=Vector(f[2]);new=target_sphere+(old-target_sphere).normalized()*1.32;spec=[('13-full-material-sphere',tuple(new),*f[2:])];body=body.replace('actual-registered-quarry-floor-render.json','actual-complete-source-sphere.json').replace('Four exact repeated 2.26m genuine source floor periods','One complete, uncropped registered matte floor-material sphere preview, not a shape or grout-depth test.');rows=[];exec(compile(body,str(r/'source/render_complete_sphere.py'),'exec'),globals())
