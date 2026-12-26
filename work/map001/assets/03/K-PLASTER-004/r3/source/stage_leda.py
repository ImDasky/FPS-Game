from pathlib import Path
import hashlib,shutil,sys
r=Path(sys.argv[1]);h=Path(sys.argv[2]);dest='map001/materials/leda';work=h/dest;work.mkdir(parents=True,exist_ok=False)
(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Leda isolated native acceptance"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
for k in sorted((r/'production').glob('*')):
 if k.suffix in ('.import','.uid'):continue
 shutil.copy2(k,work/k.name)
 if k.suffix=='.obj':
  # Layer thickness reaches only .14 mm. Default per-surface quantization separates the very vertices
  # that share these edges. Use the explicit art-authored LODs; no independent automatic collapsing.
  key='res://'+dest+'/'+k.name;target='res://.godot/imported/'+k.name+'-'+hashlib.md5(key.encode()).hexdigest()+'.mesh'
  (work/(k.name+'.import')).write_text('[remap]\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\npath="'+target+'"\n[deps]\nsource_file="'+key+'"\ndest_files=["'+target+'"]\n[params]\ngenerate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\ngenerate_lightmap_uv2=false\nscale_mesh=Vector3(1,1,1)\noffset_mesh=Vector3(0,0,0)\nforce_disable_mesh_compression=true\n')
 if k.suffix!='.png':continue
 src='res://'+dest+'/'+k.name;targ='res://.godot/imported/'+k.name+'-'+hashlib.md5(src.encode()).hexdigest()+'.ctex'
 (work/(k.name+'.import')).write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\npath="'+targ+'"\nmetadata={"vram_texture": false}\n[deps]\nsource_file="'+src+'"\ndest_files=["'+targ+'"]\n[params]\ncompress/mode=0\ncompress/normal_map='+('1' if 'Normal' in k.name else '2')+'\ncompress/channel_pack=0\nmipmaps/generate=true\nroughness/mode=0\nprocess/fix_alpha_border=false\n')
for f in ['inspect_native.gd','validate_leda.gd']:
 k=r/'source'/f
 if k.exists():shutil.copy2(k,h/f)
