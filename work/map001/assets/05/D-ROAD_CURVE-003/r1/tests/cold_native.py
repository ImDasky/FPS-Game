"""Cold, isolated native import. No originals modified. Engine-authored sidecars are locked on a second import."""
from pathlib import Path
import subprocess,hashlib,json,argparse,shutil
from sys import executable
ap=argparse.ArgumentParser();ap.add_argument('--foundation',required=True,type=Path);ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();out=a.out.resolve();r=Path(__file__).resolve().parents[1];P=r/'production';S=r/'source'
if out.exists():raise ValueError('New empty cold output required')
(out/'palmer').mkdir(parents=True)
for side in ['D-ROAD-001','D-CURB-001','D-SIDEWALK-001']:
 for suffix in ['.tscn','-Near.glb','-Far.glb']:shutil.copyfile(a.foundation/(side+suffix),out/(side+suffix))
for n in ['road_lod.gd','curb_lod.gd','sidewalk_lod.gd','MAT_URB_Asphalt033.tres','MAT_URB_AsphaltDetail.tres','MAT_URB_Curb_Joint.tres','MAT_URB_Curb_Limestone.tres','MAT_URB_Sidewalk_ConcreteShared.tres','MAT_URB_Sidewalk_Joint.tres']:shutil.copyfile(a.foundation/n,out/n)
(out/'textures').mkdir()
for p in (a.foundation/'textures').glob('*.png'):shutil.copy2(p,out/'textures'/p.name)
for pattern in ['*.glb','*.tscn','*.gd','*.uid','*.glb.import']:
 for p in P.glob(pattern):shutil.copy2(p,out/'palmer'/p.name)
shutil.copy2(P/'geometry-register.json',out/'palmer/geometry-register.json')
shutil.copy2(r/'tests/verify_palmer.gd',out/'verify_palmer.gd')
(out/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Palmer cold street receiver"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
def run(name,args):
 with(out/name).open('wb')as ff:subprocess.run(['godot','--headless','--path',str(out),*args],stdout=ff,stderr=subprocess.STDOUT,check=True,timeout=240)
run('initial-import.log',['--editor','--import'])
for p in (out/'palmer').glob('*.glb.import'):
 s=p.read_text().replace('meshes/generate_lods=true','meshes/generate_lods=false').replace('meshes/force_disable_compression=false','meshes/force_disable_compression=true').replace('meshes/light_baking=0','meshes/light_baking=1')
 assert 'generate_lods=false' in s and 'force_disable_compression=true' in s and 'meshes/light_baking=1' in s
 if not (P/p.name).is_file():raise ValueError('Canonical sidecar missing: '+p.name)
 p.write_text(s)
run('locked-import.log',['--editor','--import'])
run('native-proof.log',['--fixed-fps','60','--script','res://verify_palmer.gd','--',str(out/'native.json')])
