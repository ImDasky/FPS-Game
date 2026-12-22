import runpy,sys
from pathlib import Path
P=Path(__file__).resolve().parent
runpy.run_path(str(P/'test_scene.py'),run_name='__main__')
sys.argv[sys.argv.index('--')+1:]=['mill','1056','12']
runpy.run_path(str(P/'views.py'),run_name='__main__')
