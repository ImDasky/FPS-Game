"""Stage clean separate Godot native validation host and optionally the exact previously retained sidewalk donor. Never stage caches or publish/modify originals. Files in donor API are content-checked against recorded exact identities."""
from pathlib import Path
import hashlib,os,sys,json,shutil
R=Path(__file__).resolve().parents[1];out=Path(sys.argv[1]);donor=Path(sys.argv[2]) if len(sys.argv)>2 else None;out.mkdir(parents=True,exist_ok=True);ds=[]
def cp(p,q):
 q.parent.mkdir(parents=True,exist_ok=True)
 if not q.exists():os.link(p,q)
 elif hashlib.sha256(q.read_bytes()).digest()!=hashlib.sha256(p.read_bytes()).digest():raise ValueError(q)
for p in (R/'production').rglob('*'):
 rel=p.relative_to(R/'production')
 if p.is_file() and not set(rel.parts).intersection({'.godot','__pycache__'}) and p.suffix not in ('.import','.uid'):cp(p,out/rel)
if donor:
 controls=R/'proof/receiver-identities.json';want=json.loads(controls.read_text()) if controls.exists() else None
 paths=['D-SIDEWALK-001.tscn','D-SIDEWALK-001-Near.glb','D-SIDEWALK-001-Far.glb','sidewalk_lod.gd','MAT_URB_Sidewalk_ConcreteShared.tres','MAT_URB_Sidewalk_Joint.tres']+['textures/TEX_URB_Concrete_Cast_001_'+s+'.png'for s in ['BaseColor','Roughness','NormalGL','AO']]
 for nm in paths:
  p=donor/nm;b=p.read_bytes();d={'host_path':nm,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
  if want is not None and not d in want['files']:raise ValueError(('Sidewalk mismatch',nm))
  cp(p,out/nm);ds.append(d)
 if not controls.exists():controls.write_text(json.dumps({'source':'Retained independently verified court host genuine D-SIDEWALK-001 R4 GLB near/far, actual native scene/script/shaders/registered concrete. Physical source may be in private Library rather than Git LFS; this file contains identities and is not a backup of those bytes.','files':ds},indent=2)+'\n')
 cp(R/'receiver/verify_street.gd',out/'verify_street.gd')
print('STAGED',out,len(ds))
