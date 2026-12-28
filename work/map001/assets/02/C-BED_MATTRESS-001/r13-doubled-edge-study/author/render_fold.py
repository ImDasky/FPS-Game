"""Identical oblique source camera for the previous single edge and the new physical turn. Real original near geometry/materials; dose not measure native hardware response."""
import runpy,sys
from pathlib import Path
arg=sys.argv.index('--');r=Path(sys.argv[arg+1]);sys.argv=sys.argv[:arg+2];d=runpy.run_path(str(r/'author/render_actual.py'))
s,cam,camob,aim=(d[k]for k in ['s','cam','camera','aim']);camob.location=(-.60,.085,.68);aim(camob,(-.177,-.204,.451));cam.lens=58
s.render.resolution_x=850;s.render.resolution_y=565;s.cycles.samples=100;s.cycles.adaptive_threshold=.014;s.render.filepath=str((r/'previews/actual-leading-edge.png').resolve());d['bpy'].ops.render.render(write_still=True)
