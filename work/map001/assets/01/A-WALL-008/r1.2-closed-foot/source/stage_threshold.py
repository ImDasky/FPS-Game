"""Separate, empty Godot project; exact stone runtime pins, stage editables, repair no external files."""
from pathlib import Path
import hashlib,shutil,json,sys
r,stock,host=map(Path,sys.argv[1:]);assert not host.exists();(host/'textures').mkdir(parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'BaseColor':'317959b078db21c7d4bca0b7d9f4e036cf6132a183820878510784ff0807f851','Roughness':'71b17fc23c46d726f2c86e48988a6e81a92019759bfde2010eb722f6a56489db','NormalGL':'f463ff001269e7aaca4bdc18304a9357e077fb829f4ca65e23a9286476073298','AO':'aa663862cc0a98416a58eb13181337311613b926ee61043ec9294d8189685672'}
for name,s in pins.items():
 f=stock/'textures'/('TEX_URB_Stone_Plinth_001_'+name+'.png');assert sha(f)==s;shutil.copyfile(f,host/'textures'/f.name)
shutil.copyfile(stock/'MAT_URB_Stone_Plinth_001.tres',host/'MAT_URB_Stone_Plinth_001.tres');d=host/'assets/map001/architecture/A-WALL-008';shutil.copytree(r/'native',d)
for f in (r/'fixtures').iterdir():shutil.copyfile(f,host/('project.godot' if f.name=='project.fixture' else f.name))
