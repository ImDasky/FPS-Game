import bpy,sys,runpy
from pathlib import Path
P=Path(__file__).resolve().parent
runpy.run_path(str(P/'stages.py'),run_name='__main__')
bpy.ops.wm.open_mainfile(filepath=str(P/'Assembly-Studies.blend'),load_ui=False)
sys.argv[sys.argv.index('--')+1:]=['map','1120','16','03']
runpy.run_path(str(P/'shoot.py'),run_name='__main__')
