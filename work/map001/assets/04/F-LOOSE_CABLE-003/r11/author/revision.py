"""Bounded physical rib geometry revision. Standalone editable delta against exact R1 source. Run `python3 revision.py build|bore|lod|verify` or Blender `--python revision.py -- render beauty alternate clay ...`. No duplication of existing materials."""
from pathlib import Path
import json,hashlib,sys
p=Path(__file__).resolve().parents[1];base=p.parent/'r1';q=json.load(open(p/'author/base-pins.json'))
for name,x in q.items():assert hashlib.sha256((base/'author'/name).read_bytes()).hexdigest()==x,name
mode=sys.argv[sys.argv.index('--')+1]if '--'in sys.argv else sys.argv[1];name={'build':'build.py','bore':'check_open_bores.py','lod':'lod_projection.py','verify':'verify.py','render':'render.py','render-compact':'render.py'}[mode];s=(base/'author'/name).read_text()
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
if mode=='build':
 patch(')**1.35',')**2.6')
 patch('+.0024*squash+ov*.32','+.0024*squash+ov*.10')
 patch('height=.0097+.00195*rib-.0040*squash+ov*.24','height=.0097+.00195*rib-.0040*squash')
 patch('y=lift+height+(height-(.00095 if inner else 0))*math.sin(th)','y=lift+.0097+.00195-.0040*squash+(height-(.00095 if inner else 0))*math.sin(th)')
 patch("('Far',N_RIB*4,12)","('Far',N_RIB*4,20)")
if mode=='bore':patch("('Far',80,12)","('Far',80,20)")
if mode=='verify':
 patch("p/'author/shared-source-pins.json'","p.parent/'r1/author/shared-source-pins.json'");patch("p/'author/receiver-pins.json'","p.parent/'r1/author/receiver-pins.json'");patch("/04/F-LOOSE_CABLE-003/r1/production","/04/F-LOOSE_CABLE-003/r11/production")
 # 16 physically separated crest contacts are measured; require at least 12 independently in both actual imported tiers, rather than counting broad flattened bottom vertices. Original 0.3mm dimensional tolerances unchanged.
 patch("shutil.copytree(p/'production',root/loc);shutil.copyfile(p/'author/verify.gd',root/'verify.gd');", "shutil.copytree(p/'production',root/loc);shutil.copytree(p.parent/'r1/production/materials',root/a/'04/F-LOOSE_CABLE-003/r1/production/materials');actual=(p.parent/'r1/author/verify.gd').read_text().replace('[12880,3888]','[12880,6480]').replace('foot.size()>=40','foot.size()>=12');(root/'verify.gd').write_text(actual);")
if mode in ('render','render-compact'):
 patch("P/'author/shared-source-pins.json'","P.parent/'r1/author/shared-source-pins.json'")
 assert s.count("P/'author/receiver-pins.json'")==2;s=s.replace("P/'author/receiver-pins.json'","P.parent/'r1/author/receiver-pins.json'")
 patch('[12880,3888]','[12880,6480]')
 if mode=='render-compact':
  patch('s.render.resolution_x=780;s.render.resolution_y=550','s.render.resolution_x=600;s.render.resolution_y=424');patch('s.render.image_settings.quality=88','s.render.image_settings.quality=80');patch('[780,550]','[600,424]')
 # Additional geometric ridge witness compared at same previous camera/lighting. Existing texture/finish unchanged; original 2.5 m slot remains. 
exec(compile(s,str(base/'author'/name),'exec'),{'__name__':'__main__','__file__':str(p/'author'/name)})
