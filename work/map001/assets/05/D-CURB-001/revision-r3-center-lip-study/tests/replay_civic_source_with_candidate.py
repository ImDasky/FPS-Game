"""Replay the exact previous source matrix after only the scoped center-curb source substitution; no changes to original proof or existing inputs."""
from pathlib import Path
import sys,json,hashlib
root,r,prior=map(lambda p:Path(p).resolve(),sys.argv[1:4]);p=prior/'tests/probe_assembly_source.py';manifest=json.loads((root/'CivicStreetMixed001-final-actual-source-assembly-handoff.json').read_text());exp=next(x['sha256']for x in manifest['files']if Path(x['local_source'])==p);assert hashlib.sha256(p.read_bytes()).hexdigest()==exp
s=p.read_text();old="pins=json.loads((a/'production/existing-source-pins.json').read_text())";assert s.count(old)==1;s=s.replace(old,"pins=json.loads((prior/'production/existing-source-pins.json').read_text())",1)
key="m=mesh('marshfold/Marshfold-'+tier+'.glb')";assert s.count(key)==1
s=s.replace(key,key+"""
 patch=a/'production'/('D-CURB-001-R3Candidate-'+tier+'.glb')
 exact=json.loads((a/'production/R3-physical-register.json').read_text())['actual_native'][tier]['corrected_native_sha256']
 assert sha(patch)==exact
 corrected_curb=np.concatenate([tri(v)for v in read(patch).values()])
""",1)
key="'CURB_CENTER':curb,";assert s.count(key)==1;s=s.replace(key,"'CURB_CENTER':corrected_curb,",1)
s=s.replace("'scope':'Actual existing GLB source triangles transformed by new test scene, no donor duplication. Exact pairwise mixed-tier adjacency; not engine GPU or real infrastructure engineering.'","'scope':'Exact previous complete civic matrix; only separate visual R3 center curb substituted. Original other sources and tests unmodified. No GPU or real infrastructure engineering.'",1)
sys.argv=[str(p),str(root),str(r)]
exec(compile(s,str(p),'exec'),globals())
