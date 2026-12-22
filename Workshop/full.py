from pathlib import Path
import sys,runpy
P=Path(__file__).resolve().parent
runpy.run_path(str(P/'test_scene.py'),run_name='__main__')
sys.argv[sys.argv.index('--')+1:]=['forge','1056','12']+'fan throat east oblique ribbon office lateral aisle in04 interior street reverse roof plant yard fan-clay'.split()
runpy.run_path(str(P/'views.py'),run_name='__main__')
