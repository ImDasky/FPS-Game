"""Matched correction on the exact same GLBs + camera and light as R1. Only the three authored material roles change. Preserves all original images."""
from pathlib import Path
import sys
r=Path(sys.argv[sys.argv.index('--')+1]).resolve()
code=(r/'tests/render_source.py').read_text().replace('for o in list(sc.objects):o.hide_render=True',"""import importlib.util
sp=importlib.util.spec_from_file_location('lindenfold_r11',r/'source/apply_cast_finish.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);m.adopt(r)
for o in list(sc.objects):o.hide_render=True""").replace("for name,pos,aim,lens,mode in views:","for name,pos,aim,lens,mode in views:\n if name[:2] not in ['01','04']:continue").replace("r/'previews'/","r/'previews/r11'/").replace("r/'previews/actual-camera-register.json'","r/'previews/r11/actual-camera-register.json'");(r/'previews/r11').mkdir(parents=True,exist_ok=True);exec(compile(code,'Lindenfold R11 exact native renderer','exec'))
