#!/usr/bin/env python3
from pathlib import Path
import shutil,sys,hashlib
p=Path(__file__).resolve().parent.parent;d=Path(sys.argv[1]).resolve();m=sys.argv[2] if len(sys.argv)>2 else 'work/map001/assets/03/K-PLASTER-003/production'
assert not d.exists() and not Path(m).is_absolute() and '..' not in Path(m).parts
r=d/m;r.mkdir(parents=True);(d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Farrow source inspector"\nconfig/features=PackedStringArray("4.8","GL Compatibility")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
for f in (p/'production').iterdir():
 if f.suffix not in ('.gd','.png','.tscn','.tres'):continue
 shutil.copy2(f,r/f.name)
 if f.suffix!='.png':continue
 key='res://'+m+'/'+f.name;dest='res://.godot/imported/'+f.name+'-'+hashlib.md5(key.encode()).hexdigest()+'.ctex';nm='1' if 'Normal' in f.name else '2'
 (r/(f.name+'.import')).write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\npath="'+dest+'"\nmetadata={"vram_texture": false}\n[deps]\nsource_file="'+key+'"\ndest_files=["'+dest+'"]\n[params]\ncompress/mode=0\ncompress/normal_map='+nm+'\ncompress/channel_pack=0\nmipmaps/generate='+('false' if 'MeshHeight' in f.name else 'true')+'\nroughness/mode=0\nprocess/fix_alpha_border=false\nprocess/premult_alpha=false\nprocess/normal_map_invert_y=false\n')
(d/'validate.gd').write_text((p/'source/validate.gd').read_text().replace('%%PREFIX%%',m))
