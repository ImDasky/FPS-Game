from pathlib import Path
import sys,shutil,hashlib,subprocess,json
root=Path(sys.argv[1]).resolve();copy=root/(sys.argv[2] if len(sys.argv)>2 else 'clean-original');assert not copy.exists(), 'Use an empty destination for independent reproduction';prod=copy/'production';(copy/'evidence').mkdir(exist_ok=True,parents=True);prod.mkdir(exist_ok=True);h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for name in ['native_body_mesh.py','author_optical_skin.py','build_native_wrappers.py']:
 subprocess.run([sys.executable,str(root/'source'/name),str(prod)],check=True,stdout=subprocess.DEVNULL)
res={};A=prod;B=root/'production'
for f in sorted(A.iterdir()):
 o=B/f.name;assert o.is_file() and h(f)==h(o),(f.name,h(f),h(o));res[f.name]={'sha256':h(f),'size':f.stat().st_size}
for q in ['body-source.json','original-optics.json']:
 assert h(copy/'evidence'/q)==h(root/'evidence'/q)
out={'id':'K-METAL-005 R2','scope':'Fresh deterministic execution from original procedural author and wrappers into empty directory. Does not mean Godot graphics. All three near/reduced/filled geometry files, five actual optical+original16-bit PNGs, material wrapper and scene byte-identical; native .gdshader/scene script are source, not image-derived.','actual_files':res,'total_bytes':sum(q['size'] for q in res.values()),'records':{q:h(copy/'evidence'/q) for q in ['body-source.json','original-optics.json']}}
(root/'evidence/reproduced-cast-fields.json').write_text(json.dumps(out,indent=2)+'\n');print(len(res),out['total_bytes'],h(root/'evidence/reproduced-cast-fields.json'))
