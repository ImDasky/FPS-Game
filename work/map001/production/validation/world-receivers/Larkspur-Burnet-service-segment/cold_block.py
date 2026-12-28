"""Create one cold native integration fixture from the retained official foundation and both actual delta chains.
Requires separate complete R1/R3/R4 Burnet assets and frozen D-SIDEWALK-006 Larkspur asset; does not edit sources."""
from pathlib import Path
import argparse,shutil,subprocess,os
r=Path(__file__).resolve().parent;a=argparse.ArgumentParser()
for x in ['foundation','zinc','r1','r3','r4','larkspur','out']:a.add_argument('--'+x,required=True,type=Path)
k=a.parse_args();h=k.out.resolve()
if h.exists():raise ValueError('Cold output must be new')
subprocess.run(['python3',str(k.larkspur/'tests/build_native_host.py'),'--street',str(k.foundation),'--zinc',str(k.zinc),'--out',str(h)],check=True)
for n,d in [('r1',k.r1),('r3',k.r3),('r4',k.r4)]:shutil.copytree(d/'production',h/'kit'/n/'production')
for name in ['D-CURB-001.tscn','D-CURB-001-Near.glb','D-CURB-001-Far.glb','curb_lod.gd','D-ROAD-001.tscn','D-ROAD-001-Near.glb','D-ROAD-001-Far.glb','road_lod.gd','MAT_URB_Curb_Limestone.tres','MAT_URB_Curb_Joint.tres','MAT_URB_Asphalt033.tres','MAT_URB_AsphaltDetail.tres']:
 shutil.copy2(k.foundation/name,h/name)
for p in (k.foundation/'textures').glob('*.png'):
 x=h/'textures'/p.name
 if x.exists():
  if x.read_bytes()!=p.read_bytes():raise ValueError(('different shared texture',p.name))
 else:shutil.copy2(p,x)
for n in ['PF_Map001_Larkspur_Burnet_ServiceSegment.tscn','verify_mixed_street.gd']:shutil.copy2(r/n,h/n)
for out,commands in [('cold-import.log',['--editor','--import']),('native-combined.log',['--fixed-fps','60','--script','res://verify_mixed_street.gd','--',str(h/'native-combined.json')])]:
 with(h/out).open('wb')as f:subprocess.run(['godot','--headless','--path',str(h),*commands],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
