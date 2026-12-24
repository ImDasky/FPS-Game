"""Small matched uncensored camera area in exact R1 and R2 production geometry."""
from pathlib import Path
import sys,bpy,os
p=Path(__file__).resolve().parents[1];mode=sys.argv[-1];assert mode in ['r1','r2']
saved=os.environ.get('FEN_R1_ASSET_SOURCE');older=Path(saved) if saved else (p.parent/'r1-native' if (p.parent/'r1-native').is_dir() else p.parent/'mailbox');src=p if mode=='r2' else older;script=src/'author/render.py';sys.argv=[str(script),'beauty'];g={'__file__':str(script),'__name__':'__main__'};exec(compile(script.read_text().split('s.render.filepath=str(ev/')[0],str(script),'exec'),g)
s=g['s'];r=s.render;r.use_border=True;r.use_crop_to_border=True
r.border_min_x=150/768;r.border_max_x=260/768;r.border_min_y=1-250/768;r.border_max_y=1-177/768
v=p/'proof/camera-comparison';v.mkdir(exist_ok=True);r.filepath=str(v/(mode+'-mouth.png'));bpy.ops.render.render(write_still=True)
