"""Rebuild without stale native files, then verify each source/native output incl. the actual chart resources."""
from pathlib import Path
import sys,json,subprocess,hashlib
here,primitives,heights,root,report=map(Path,sys.argv[1:6]);home=here/'source';nat=root/'native';fix=root/'fixtures';checks=root/'checks'
assert not root.exists() or not any(root.iterdir()),'needs an empty directory'
for d in (nat,fix,checks):d.mkdir(parents=True,exist_ok=True)
def run(py,*xs):subprocess.run([sys.executable,str(home/py),*map(str,xs)],check=True)
run('form_souter_cast.py',primitives,nat,heights,checks/'cast.json');run('form_coped_frame.py',primitives,nat,checks/'rolled.json');run('build_native.py',nat,fix);run('form_native_transom_charts.py',home,nat,checks/'native_charts.json')
out=[];testing=list(sorted((here/'native').iterdir()))+[here/'fixtures'/'PF_Souter_In_Open_2m_Socket_002.tscn']
for orig in testing:
 p=orig.relative_to(here);a=orig.read_bytes();b=(root/p).read_bytes();out.append({'path':p.as_posix(),'bytes':len(a),'byte_identical':a==b,'sha256':hashlib.sha256(a).hexdigest()})
ok=all(x['byte_identical'] for x in out);report.write_text(json.dumps({'asset':'A-WINDOW_FRAME-002 new R3','empty_directory':True,'identical':sum(x['byte_identical'] for x in out),'outputs':len(out),'source':'signed original CC0 Concrete040 height + prior shared geometry writer; actual 8 native meshes, eight sidecars, three native UV2 resource/script additions, collision, main scene and true receiving test scene. Historical R2 bytes not inferred.','files':out,'pass':ok},indent=2)+'\n');print('SOUTER complete actual rebuild',sum(x['byte_identical'] for x in out),'/',len(out));sys.exit(0 if ok else 4)
