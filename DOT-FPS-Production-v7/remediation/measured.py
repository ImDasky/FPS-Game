"""Read one scene into an isolated directory, or refresh working records."""
from pathlib import Path
import runpy, sys
P=Path(__file__).resolve().parent
dest=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else P/'records'
dest.mkdir(exist_ok=True, parents=True)
for src,name in [('inventory.py','candidate'),('kit/lab/reopen.py','reopen'),('probe.py','windows'),('scan_paths.py','candidate-paths')]:
    sys.argv.append(str(dest/(name+'.json')))
    runpy.run_path(str(P/src),run_name='__main__')
    sys.argv.pop()
