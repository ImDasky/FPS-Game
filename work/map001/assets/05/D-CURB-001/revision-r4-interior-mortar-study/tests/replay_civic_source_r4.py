"""Reuse exact previously held full civic source proof; only central curb source substituted by R4. All previous original source inputs and interaction definitions unchanged."""
from pathlib import Path
import sys,json,hashlib
root,r,prior=map(lambda p:Path(p).resolve(),sys.argv[1:4]);p=prior/'tests/probe_assembly_source.py';j=json.loads((root/'CivicStreetMixed001-final-actual-source-assembly-handoff.json').read_text());expected=next(a['sha256']for a in j['files']if Path(a['local_source'])==p);assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
s=p.read_text();old="pins=json.loads((a/'production/existing-source-pins.json').read_text())";assert s.count(old)==1;s=s.replace(old,"pins=json.loads((prior/'production/existing-source-pins.json').read_text())",1)
key="m=mesh('marshfold/Marshfold-'+tier+'.glb')";assert s.count(key)==1
s=s.replace(key,key+"""
 patch=a/'production'/('D-CURB-001-R4InteriorCandidate-'+tier+'.glb')
 exact=json.loads((a/'production/R4-physical-register.json').read_text())['actual_native'][tier]['R4_corrected_native_sha256']
 assert sha(patch)==exact
 corrected_curb=np.concatenate([tri(v)for v in read(patch).values()])
""",1)
key="'CURB_CENTER':curb,";assert s.count(key)==1;s=s.replace(key,"'CURB_CENTER':corrected_curb,",1)
s=s.replace("'scope':'Actual existing GLB source triangles transformed by new test scene, no donor duplication. Exact pairwise mixed-tier adjacency; not engine GPU or real infrastructure engineering.'","'scope':'Exact previous complete civic matrix; only separate R4 interior visual central curb substituted. Original other sources and tests unmodified. No GPU or real infrastructure engineering.'",1)
sys.argv=[str(p),str(root),str(r)];exec(compile(s,str(p),'exec'),globals())
