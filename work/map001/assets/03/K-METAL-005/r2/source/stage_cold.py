from pathlib import Path
import sys,hashlib,shutil
r,proj=map(Path,sys.argv[1:]);rel='work/map001/assets/03/K-METAL-005/r2/production';d=proj/rel;d.mkdir(parents=True,exist_ok=True);(proj/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Merrow actual cold import"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
for f in (r/'production').glob('*'):
 if f.suffix in ['.import','.uid'] or 'Height16' in f.name:continue
 shutil.copy2(f,d/f.name)
 if f.suffix in ['.png','.obj']:
  key='res://'+rel+'/'+f.name;target='res://.godot/imported/'+f.name+'-'+hashlib.md5(key.encode()).hexdigest()+('.mesh' if f.suffix=='.obj' else '.ctex')
  imp='wavefront_obj' if f.suffix=='.obj' else 'texture';ty='Mesh' if f.suffix=='.obj' else 'CompressedTexture2D';body='generate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\nforce_disable_mesh_compression=true\n' if f.suffix=='.obj' else ('compress/mode=0\ncompress/normal_map='+('1' if 'NormalGL' in f.name else '2')+'\ncompress/channel_pack=0\nmipmaps/generate=true\nroughness/mode=0\nprocess/fix_alpha_border=false\n')
  (d/(f.name+'.import')).write_text('[remap]\nimporter="'+imp+'"\ntype="'+ty+'"\npath="'+target+'"\n[deps]\nsource_file="'+key+'"\ndest_files=["'+target+'"]\n[params]\n'+body)
shutil.copy2(r/'source/check_merrow.gd',proj/'check_merrow.gd')
