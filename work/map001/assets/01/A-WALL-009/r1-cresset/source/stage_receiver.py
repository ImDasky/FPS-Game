"""Stage only the new asset and its exact existing project dependencies in a diagnostic project.
Reuses an actual Wicklow receiver. --brick contains the original supplier maps and byte-identical native normal derivative.
"""
from pathlib import Path
import argparse,shutil,json,hashlib
a=argparse.ArgumentParser();a.add_argument('--receiver',type=Path,required=True);a.add_argument('--brick',type=Path,required=True);p=a.parse_args();root=p.receiver.resolve();assert (root/'project.godot').is_file() and (root/'PF_WicklowStreetRoom_008.tscn').is_file();d=Path(__file__).resolve().parents[1];ng=root/'assets/map001/architecture/A-WALL-009';ng.mkdir(exist_ok=True,parents=True)
for f in (d/'native').iterdir():
 if f.suffix in ['.obj','.import','.tscn']:shutil.copy2(f,ng/f.name)
for f in (d/'fixtures').iterdir():
 if f.suffix in ['.gd','.tscn']:shutil.copy2(f,root/f.name)
# Accept a checkout of K-BRICK-001/production or a separately restored photogrammetry folder.
# Do not convert loosely here: all runtime donor bytes must match the repository's verified ordinary blobs.
bd=p.brick/'textures' if (p.brick/'textures').is_dir() else p.brick
pins={"AO":"531f5af1a88c8fc24abd540d84dbaeb4706e66e0","BaseColor":"c0728e881809adcfe97128de423b116826a3341f","NormalGL":"c4e65187a5a0e496534391b9616c5138dc815e24","Roughness":"86ac547d265c1386be0ae0e0d96eae851a0379a5"}
for k,pin in pins.items():
 fn='TEX_URB_Brick_Aged_001_'+k+'.png'; src=bd/fn
 if k=='NormalGL' and (bd/'RGB8-production.png').is_file():src=bd/'RGB8-production.png'
 b=src.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==pin,src
 (root/'textures'/fn).write_bytes(b)
shutil.copy2(p.brick/'MAT_URB_Brick_Aged_001.tres',root/'MAT_URB_Brick_Aged_001.tres')
(d/'native'/'source-dimensions.json').read_text();shutil.copy2(d/'native'/'source-dimensions.json',root/'cresset-expected.json')
