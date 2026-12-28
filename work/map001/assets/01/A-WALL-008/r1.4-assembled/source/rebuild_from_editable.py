"""Rebuild ALL 20 new Wicklow native geometry files and two game prefabs from original editable source.
Usage: python rebuild_from_editable.py RESTORED-CANONICAL-TREE EXTRACTED-GODOT-PROJECT NEW-EMPTY-WORKDIR
Requires normal Python, NumPy and Pillow. No git, Internet, credentials, GPU or cache required."""
from pathlib import Path
import sys,subprocess,json,hashlib,os
c,h,out=map(lambda p:Path(p).resolve(),sys.argv[1:]);assert not out.exists()
arch=c/'work/map001/assets/01';root=arch/'A-WALL-008';src=lambda rev:root/rev/'source';r1=src('r1-wicklow');r11=src('r1.1-station-repair');r12=src('r1.2-closed-foot');r13=src('r1.3-optimized-precursor');r13a=src('r1.3a-corrected-world-stone');r14=src('r1.4-assembled')
run=lambda p,*args:subprocess.run([sys.executable,str(p),*(str(a) for a in args)],check=True)
part=arch/'A-INT-006/r1/source';weather=arch/'A-WALL-007/r1/source/form_weathering.py';sash=arch/'A-WALL-007/r1/source/form_sashes.py';stone=c/'work/map001/assets/03/K-STONE-001/donor/originals/worn_rock_natural_01_disp_2k.png';plaster=c/'work/map001/assets/03/K-PLASTER-001/production/textures/TEX_URB_Plaster_Painted_001_HeightSource16.png';frame=h/'assets/map001/architecture/A-DOOR_FRAME-002'
s,t,p=[out/v for v in ['original-sidelights-shell','final-stone','assembled']]
for n in [s,t,p]:
 for d in ['native','checks']:(n/d).mkdir(parents=True)
run(r1/'form_socket.py',part,plaster,s);run(r1/'form_fixed_sidelights.py',part,sash,s)
run(r13a/'seat_concave_quad.py',r1/'cut_entry_stone.py',r11/'repair_corner_parameterization.py',r12/'close_concave_footprint.py',r13/'optimize_walk_grain.py',stone,t)
run(r12/'assemble_threshold.py',t)
run(r14/'form_headstone.py',part,weather,stone,p);run(r14/'form_stopped_jambs.py',part,weather,p);run(r14/'fold_shadow_tray.py',part,weather,p);run(r14/'assemble_native_portal.py',p,s,t,frame)
ref=root/'r1.4-assembled/native';rows={};sha=lambda b:hashlib.sha256(b).hexdigest()
for f in sorted(ref.iterdir()):
 if f.suffix not in {'.obj','.tscn','.import'}:continue
 got=p/'native'/f.name;assert got.is_file(),got;want=sha(f.read_bytes());actual=sha(got.read_bytes());assert actual==want,(f.name,actual,want)
 rows[f.name]={'bytes':got.stat().st_size,'sha256':actual}
assert sum(k.endswith('.obj') for k in rows)==20 and sum(k.endswith('.tscn') for k in rows)==2
(out/'complete-byte-identical-rebuild.json').write_text(json.dumps({'scope':'Actual complete authored portal reconstructed from canonical editable source and original verified photographic height/renderer receivers, compared to packed native production bytes. No gameplay or rendering claim.','all_rebuilt_files':rows},indent=2)+'\n')
print('WICKLOW EXACT REBUILD',len(rows),'total files, 20 original geometry, 20 importer settings and 2 native prefabs.')
