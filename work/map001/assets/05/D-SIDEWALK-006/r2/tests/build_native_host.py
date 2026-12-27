"""Assemble a clean native host with originals, no source project modifications. Run then import as indicated in USAGE."""
from pathlib import Path
import argparse, shutil, json, hashlib
p=argparse.ArgumentParser();p.add_argument('--street',required=True,type=Path);p.add_argument('--zinc',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args();root=Path(__file__).resolve().parents[1];P=root/'production';O=a.out;L=O/'larkspur';L.mkdir(parents=True,exist_ok=True);(O/'textures').mkdir(exist_ok=True);(L/'maps').mkdir(exist_ok=True)
pins=json.loads((root/'evidence/geometry.json').read_text())['tiers'];src=json.loads((root/'evidence/source-and-pbr-crop.json').read_text());d=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name,row in json.loads((root/'evidence/donor-lock.json').read_text())['files'].items():
 scope,rel=name.split('/',1);path=(a.street if scope=='street' else a.zinc)/rel
 assert path.stat().st_size==row['bytes'] and d(path)==row['sha256'],'Wrong canonical donor: '+name
def cp(x,y):shutil.copy2(x,y)
for tier in ['Near','Far']:
 s=a.street/f'D-SIDEWALK-001-{tier}.glb';assert d(s)==pins[tier]['source']['source_sha256'];cp(s,O/s.name)
 for name,v in pins[tier]['geometry'].items():
  q=P/f'{name}-{tier}.obj';assert d(q)==v['sha256'];
  if name not in ['RemovableAggregate','LidSockets']:cp(q,L/q.name)
for f in [*a.street.glob('*.tscn'),*a.street.glob('*.tres'),*a.street.glob('*.gd')]:
 if f.name in ['D-SIDEWALK-001.tscn','sidewalk_lod.gd','MAT_URB_Sidewalk_ConcreteShared.tres','MAT_URB_Sidewalk_Joint.tres']:cp(f,O/f.name)
for f in a.street.glob('textures/TEX_URB_Concrete_Cast_001_*.png'):cp(f,O/'textures'/f.name)
cp(a.zinc/'production/MAT_URB_Zinc_Weathered_001.tres',O/'MAT_URB_Zinc_Weathered_001.tres')
for k in ['BaseColor','NormalGL','Roughness','Metallic','AO']:
 f=a.zinc/'maps'/('TEX_URB_Zinc_Weathered_001_'+k+'.png');cp(f,O/'textures'/f.name)
for f in [*P.glob('*.tres'),*P.glob('*.tscn')]:cp(f,L/f.name)
for k,c in src['channels'].items():
 f=P/'maps'/c['png'];assert d(f)==c['sha256']
 if k!='aggregate-height':cp(f,L/'maps'/f.name)
for f in (root/'tests').glob('*.gd'):cp(f,O/f.name)
for f in P.glob('*.obj.import'):
 if (L/f.name.removesuffix('.import')).is_file():cp(f,L/f.name)
for f in (P/'maps').glob('*.png.import'):cp(f,L/'maps'/f.name)
(O/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Larkspur isolated source loop"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
