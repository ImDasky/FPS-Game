"""New actual Near/Far geometry with exact original source materials/stock/camera from prior R1. Only two matched close views rendered for this bounded shoulder task."""
from pathlib import Path
import sys,hashlib,json
r,prior,s,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);f=prior/'tests/render_actual.py';b=f.read_text();expected=json.loads((r/'source/prior-pins.json').read_text())['prior_exact_renderer_sha256'];assert hashlib.sha256(f.read_bytes()).hexdigest()==expected
code=b.replace("for name in ['Near','Far','PhysicalReliefControl']:","for name in ['Near','Far']:").replace('for name,pos,targ,l,show,kind in views:',"for name,pos,targ,l,show,kind in views:\n if name[:2] not in ['01','02']:continue")
sys.argv=['blender','--',str(r),str(s),str(g)];exec(compile(code,str(f),'exec'))
