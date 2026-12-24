#!/usr/bin/env python3
import argparse,hashlib,shutil,sys,subprocess,re
from pathlib import Path
q=argparse.ArgumentParser();q.add_argument('new_host',type=Path);q.add_argument('--mount',default='work/map001/assets/03/K-PLASTIC-003/production');q.add_argument('--emit-canonical-sidecars',action='store_true');a=q.parse_args();p=Path(__file__).resolve().parent;root=a.new_host; assert not root.exists() and not Path(a.mount).is_absolute() and '..' not in Path(a.mount).parts;root.mkdir(parents=True)
dest=root/a.mount;dest.mkdir(parents=True);(root/'fixtures').mkdir();sigma='work/map001/assets/03/K-PLASTIC-003/production'
def sidecar(file,mount):
 res='res://'+mount+'/'+file;key=hashlib.md5(res.encode()).hexdigest();imp='res://.godot/imported/'+file+'-'+key+'.ctex'
 return ('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\npath="'+imp+'"\nmetadata={\n"vram_texture": false\n}\n\n[deps]\n\nsource_file="'+res+'"\ndest_files=["'+imp+'"]\n\n[params]\n\n'+'\n'.join(['compress/mode=0','compress/normal_map='+('1' if 'NormalGL' in file else '2'),'compress/channel_pack=0','mipmaps/generate=true','mipmaps/limit=-1','roughness/mode=0','roughness/src_normal=""','process/normal_map_invert_y=false','process/fix_alpha_border=false','process/premult_alpha=false','process/size_limit=0','detect_3d/compress_to=0'])+'\n')
for s in sorted((p.parent/'production').iterdir()):
 if s.suffix not in ('.gd','.tres','.png'): continue
 d=dest/s.name;shutil.copy2(s,d)
 if s.suffix=='.png':
  (dest/(s.name+'.import')).write_text(sidecar(s.name,a.mount))
  if a.emit_canonical_sidecars:
   sc=s.parent/(s.name+'.import');v=sidecar(s.name,sigma);assert not sc.exists() or sc.read_text()==v;sc.write_text(v)
(root/'verify.gd').write_text((p/'verify.gd').read_text().replace(sigma,a.mount))
(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="K003 original moulded polymer proof"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
subprocess.run([sys.executable,str(p/'coupon.py'),str(root/'fixtures')],check=True)
