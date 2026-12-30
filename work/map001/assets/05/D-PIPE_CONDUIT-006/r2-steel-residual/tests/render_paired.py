"""Actual exact old submitted GLB and wall, same camera/light as actual final R1.1, only material changed. An older actual unmodified capture is the control."""
import sys,json,importlib.util
from pathlib import Path
r,o,h,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);code=(o/'tests/render_actual.py').read_text();code=code.replace("for o in sc.objects:o.hide_render=True",'''from pathlib import Path
import importlib.util
alt=Path(sys.argv[sys.argv.index('--')-1])
sp=importlib.util.spec_from_file_location('r2link',alt/'source/link_r2_materials.py');lib=importlib.util.module_from_spec(sp);sp.loader.exec_module(lib);new,result=lib.swap(alt,r,False);sc=bpy.context.scene
for o in sc.objects:o.hide_render=True''')
# Use the R1 exact geometry roles but R2 linked materials in reopened source. No mutation of the old file.
code=code.replace("bpy.data.materials[n.split('.')[0]]","new[n.split('.')[0]]").replace("for n,pos,targ,l,mode in views:","for n,pos,targ,l,mode in views:\n if n[:2] not in ['01']:continue").replace("r/'previews'/","alt/'previews'/").replace("r/'previews/camera-register.json'","alt/'previews/camera-register.json'")
sys.argv=['blender',str(r),'--',str(o),str(h),str(g)];exec(compile(code,'Hawthornfold matched exact material-only renderer','exec'))
