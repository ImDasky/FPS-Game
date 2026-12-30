"""Render the final exact registered receiver plane without replacing the earlier rejected source images. Geometry/materials/camera unchanged."""
from pathlib import Path
import sys
r=Path(sys.argv[sys.argv.index('--')+1]).resolve();out=r/'previews/final-fit';out.mkdir(exist_ok=True)
code=(r/'tests/render_actual.py').read_text().replace('for n,pos,targ,l,mode in views:','for n,pos,targ,l,mode in views:\n if n[:2] not in ["01","04"]:continue').replace("r/'previews'/","r/'previews/final-fit'/").replace("r/'previews/camera-register.json'","r/'previews/final-fit/camera-register.json'")
exec(compile(code,'Hawthornfold actual final corrected seating renderer','exec'))
