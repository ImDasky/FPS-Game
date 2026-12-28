"""Remove eight redundant full-length subdivisions from the constant cross section of Ridgemere's near sills.
The two end chamfers, true 110-point weather section, glass seats and every stored optical stock coordinate
survive. The former 80mm physics-ray failure is recorded; do not delete or loosen that acceptance test."""
from pathlib import Path
import sys,hashlib,json,tempfile,shutil
r1,new,helper=map(Path,sys.argv[1:4]);orig=r1/'source/form_weathering.py';gold='7dee349293c5d0070c08c79e773479b0751aade7c27f6c2a986e9c316929b6e5'
assert hashlib.sha256(orig.read_bytes()).hexdigest()==gold
original=orig.read_text();assert original.count('3 if far else 12')==2;changed=original.replace('3 if far else 12','3 if far else 4')
with tempfile.TemporaryDirectory() as stage:
 td=Path(stage);out=td/'native';j=td/'original-sill-profile.json';sys.argv=[str(orig),str(helper),str(out),str(j)]
 exec(compile(changed,str(orig),'exec'),{'__name__':'__main__','__file__':str(orig)})
 report=json.loads(j.read_text());after={}
 for tier,row in report['tiers'].items():
  a=r1/'native'/row['file'];b=out/row['file'];before=hashlib.sha256(a.read_bytes()).hexdigest();updated=hashlib.sha256(b.read_bytes()).hexdigest();after[tier]={'before_SHA256':before,'after_SHA256':updated,**row}
  if tier=='Far':assert before==updated
  else:
   assert row['triangles']==3952 and all(u['cast_cross_section_points']==110 for u in row['units']);shutil.copyfile(b,new/'native'/b.name)
 (new/'checks/original-ruled-cast-optimization.json').write_text(json.dumps({'asset':'A-WALL-007 R1.2','source_recipe_SHA256':gold,'change':'Near longitudinal divisions 12 -> 4 only across 100%-constant ruled core; last 3.4mm end relief intact; original profile/physical material dimensions unchanged. Far untouched and verified byte-identical.','tiers':after},indent=2)+'\n')
