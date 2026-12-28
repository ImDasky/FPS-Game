"""Install the only changed asset reference and its R1.1 native offline-baked aggregate into an actual R1 host."""
from pathlib import Path
import sys,shutil,hashlib
old,new,host=map(Path,sys.argv[1:4]);p=host/'assets/map001/architecture/A-WALL-007';name='SM_URB_RidgemereTwinWeatherSills_007.obj';b='SM_URB_RidgemereThroatedSillsCharted_007.res';side=name+'.import';f='PF_URB_RidgemereTwinSashResidence_007.tscn'
x=(old/'native'/side).read_text().replace('generate_lightmap_uv2=true','generate_lightmap_uv2=false');(new/'native'/side).write_text(x);(p/side).write_text(x)
s=(old/'native'/f).read_text();assert s.count(name+'"')==1;s=s.replace(name+'"',b+'"');(new/'native'/f).write_text(s);(p/f).write_text(s);shutil.copyfile(new/'native'/b,p/b)
for t in (new/'fixtures').glob('*'):shutil.copyfile(t,host/t.name)
