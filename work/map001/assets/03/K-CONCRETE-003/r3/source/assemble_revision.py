"""Build the revised physical mesh and registered optical compensation, preserving original R1/R2 evidence.
Use: python3 assemble_revision.py R1 R2 R3 empty-intermediate-directory. Tested offline; no game edit."""
from pathlib import Path
import sys,os,shutil,subprocess,json,hashlib
r1,r2,r3,tmp=(Path(x).resolve() for x in sys.argv[1:5]);tmp.mkdir(exist_ok=True,parents=True);u=tmp/'pre-sewn';delta=tmp/'edge';up=u/'production';ue=u/'evidence';up.mkdir(exist_ok=True,parents=True);ue.mkdir(exist_ok=True,parents=True)
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',MPLCONFIGDIR=str(tmp/'mpl-config'))
# Never mutate a donor or base. Far sewing inherits the exact near boundary of this revision, never R1 geometry.
for f in (r3/'production').glob('*.png'):
 if f.name in ['Serrin_BaseColor.png','Serrin_ORM.png','Serrin_NormalMicroGL.png','Serrin_NormalFlatGL.png','Serrin_Relief16.png']:shutil.copyfile(f,up/f.name)
shutil.copyfile(r3/'evidence/authored-fields.json',ue/'authored-fields.json')
def run(*args):subprocess.run([sys.executable,*map(str,args)],check=True,env=env)
run(r3/'source/build_geometry.py',u);run(r2/'source/sew_far.py',u,delta)
for f in up.iterdir():
 if f.is_file() and f.name not in ['SM_URB_Serrin_Far.obj','Serrin_NormalFarMatchedGL.png']:shutil.copyfile(f,r3/'production'/f.name)
for f in (delta/'production').iterdir():shutil.copyfile(f,r3/'production'/f.name)
# Keep corrected physical far metrics; the original near/flat records are inherited from this freshly authored R3, not another revision.
for f in (delta/'evidence').iterdir():shutil.copyfile(f,r3/'evidence'/f.name)
shutil.copyfile(ue/'true-native-shape.json',r3/'evidence/presewn-candidate.json')
run(r1/'source/build_resources.py',r3)
for f in (r1/'production').glob('*.import'):shutil.copyfile(f,r3/'production'/f.name)
sums={str(f.relative_to(r3)):{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in (r3/'production').iterdir() if f.is_file()}
(r3/'evidence/actual-runtime-files.json').write_text(json.dumps({'slot':'K-CONCRETE-003 R3','files':sums,'scope':'Actual two LODs, flat negative, independent material and corrected optical maps. Pending native and art checks.'},indent=2)+'\n')

