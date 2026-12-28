"""Recovery drill for Calver: exclusively read already-downloaded private archive bytes and two ordinary Git blobs. Never writes a repository, credential, LFS object or external file."""
from pathlib import Path
import argparse,zipfile,subprocess,sys,json,hashlib
p=argparse.ArgumentParser()
for k in ['out','foundation-archive','hollis-archive','calver-archive','ordinary-git','receipt']:p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--commit',required=True)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
digest=lambda b:hashlib.sha256(b).hexdigest()
records={};bodies={}
def write(folder,name,data):
 d=a.out/folder;d.mkdir(exist_ok=True,parents=True);(d/name).write_bytes(data)
def extract(z,member,folder,target):
 with zipfile.ZipFile(z)as h: data=h.read(member)
 write(folder,target,data)
for n in ['form_hollis.py','bake_metric_charts.py']:extract(a.hollis_archive,'source/'+n,'hollis',n)
for n in ['author_junction.py','form_leads.py','calver_header.py']:extract(a.calver_archive,'source/'+n,'calver',n)
for tier in ['Near','Far']:
 for module in ['D-CURB-001','D-SIDEWALK-001']:
  n=module+'-'+tier+'.glb';extract(a.foundation_archive,module+'/production/'+n,'foundation',n)
for branchpath,dst,name in [('work/map001/assets/05/D-ROAD_CURVE-001/r2/source/build_curve.py','palmer','build_curve.py'),('work/map001/assets/03/K-ASPHALT-001/production/textures/TEX_URB_Asphalt_Dry_001_HeightSource16.png','shared','height.png')]:
 data=subprocess.check_output(['git','-C',str(a.ordinary_git),'cat-file','blob',a.commit+':'+branchpath]);write(dst,name,data);records[branchpath]={'bytes':len(data),'sha256':digest(data)}
 assert not data.startswith(b'version https://git-lfs.github.com/')
out=a.out/'generated';out.mkdir()
for nm in ['author_junction.py','form_leads.py']:
 args=[sys.executable,str(a.out/'calver'/nm),'--hollis',str(a.out/'hollis'),'--palmer',str(a.out/'palmer'),'--foundation',str(a.out/'foundation'),'--out',str(out)]
 if nm.startswith('author'):args+=['--asphalt-height',str(a.out/'shared/height.png')]
 cmd=subprocess.run(args,text=True,capture_output=True);assert cmd.returncode==0,cmd.stderr
with zipfile.ZipFile(a.calver_archive)as z:
 for f in sorted(out.glob('*.glb')):
  native=f.read_bytes();original=z.read('production/'+f.name);bodies[f.name]={'bytes':len(native),'sha256':digest(native),'byte_identical_to_acquired_original':native==original}
assert len(bodies)==4 and all(v['byte_identical_to_acquired_original']for v in bodies.values())
r={'asset':'D-INTERSECTION-001 R1','newly_regenerated_files':bodies,'ordinary_git_revision':a.commit,'ordinary_source_bodies':records,'input_libraries_private_not_git_lfs':dict(Calver=digest(a.calver_archive.read_bytes()),Hollis=digest(a.hollis_archive.read_bytes()),original_street_foundation=digest(a.foundation_archive.read_bytes())),'scope':'No working-tree mesh or original unpacked worktree script used; four original binaries and cross-slot subroutines restored from independently obtained archives plus two plain Git files. This is reproducibility on this machine, not proof of Git-LFS upload or .blend determinism.'}
a.receipt.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r['newly_regenerated_files']))
