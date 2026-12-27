"""Two actual 2m Alderwick modules at a butt joint on the shared grid. Remove the unverified background return
from the optional legacy camera test; this proof applies to the 4m straight wall, not an untested corner."""
from pathlib import Path
import hashlib,sys,os
d=Path(sys.argv[sys.argv.index('--')+1]);p=d/'source/render_alderwick.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='5360eb05cb6b6b59caa439c8fbed8889a33887d131c0e4755c4ab3951ec193b3'
os.environ['ALDER_VIEW']='assembled'
S=p.read_text().replace('[(2,0,0),(4,-.134,math.pi/2)]','[(2,0,0)]').replace("'moving_nodes':moving","'exact_module_origins_m':[[0,0,0],[2,0,0]],'scope_of_joint':'straight 4m wall, not a corner','moving_nodes':moving")
exec(compile(S,str(p),'exec'))
