#!/usr/bin/env python3
"""Stage an explicit fresh no-overwrite Godot 4.8 detached resource test. No external requests."""
from pathlib import Path
import sys,hashlib,shutil
p=Path(__file__).resolve().parent;d=Path(sys.argv[1]);m=sys.argv[2] if len(sys.argv)>2 else 'work/map001/assets/03/K-PLASTIC-004/production'
assert not d.exists() and '..' not in Path(m).parts and not Path(m).is_absolute();r=d/m;r.mkdir(parents=True)
for f in (p.parent/'production').iterdir():
 if f.suffix not in ('.tres','.tscn','.gd','.png'):continue
 shutil.copy2(f,r/f.name)
 if f.suffix!='.png':continue
 path='res://'+m+'/'+f.name;imp='res://.godot/imported/'+f.name+'-'+hashlib.md5(path.encode()).hexdigest()+'.ctex';normal='1' if 'NormalGL' in f.name else '2'
 sc='[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\npath="'+imp+'"\nmetadata={\n"vram_texture": false\n}\n\n[deps]\n\nsource_file="'+path+'"\ndest_files=["'+imp+'"]\n\n[params]\n\ncompress/mode=0\ncompress/normal_map='+normal+'\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nroughness/mode=0\nroughness/src_normal=""\nprocess/normal_map_invert_y=false\nprocess/fix_alpha_border=false\nprocess/premult_alpha=false\nprocess/size_limit=0\ndetect_3d/compress_to=0\n'
 (r/(f.name+'.import')).write_text(sc)
 if len(sys.argv)==2:(p.parent/'production'/(f.name+'.import')).write_text(sc)
(d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="K004 original graphite rib optics"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
(d/'verify.gd').write_text((p/'verify.gd').read_text().replace('%%MOUNT%%',m))
