"""Exact previous source matrix; all three adjoining curb modules swapped together to paired R5 visual, never mix an old uncorrected port."""
from pathlib import Path
import sys,json,hashlib
root,r,prior=map(lambda p:Path(p).resolve(),sys.argv[1:4]);p=prior/'tests/probe_assembly_source.py';j=json.loads((root/'CivicStreetMixed001-final-actual-source-assembly-handoff.json').read_text());expected=next(a['sha256']for a in j['files']if Path(a['local_source'])==p);assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
s=p.read_text();old="pins=json.loads((a/'production/existing-source-pins.json').read_text())";assert s.count(old)==1;s=s.replace(old,"pins=json.loads((prior/'production/existing-source-pins.json').read_text())",1)
key="road=mesh('D-ROAD-001-'+tier+'.glb');curb=mesh('D-CURB-001-'+tier+'.glb');walk=mesh('D-SIDEWALK-001-'+tier+'.glb')";assert s.count(key)==1
s=s.replace(key,"""road=mesh('D-ROAD-001-'+tier+'.glb')
 patch=a/'production'/('D-CURB-001-R5PairedCandidate-'+tier+'.glb')
 exact=json.loads((a/'production/R5-physical-register.json').read_text())['actual_native'][tier]['R5_corrected_native_sha256']
 assert sha(patch)==exact
 curb=np.concatenate([tri(v)for v in read(patch).values()])
 walk=mesh('D-SIDEWALK-001-'+tier+'.glb')""",1)
s=s.replace("'scope':'Actual existing GLB source triangles transformed by new test scene, no donor duplication. Exact pairwise mixed-tier adjacency; not engine GPU or real infrastructure engineering.'","'scope':'Exact previous full civic matrix with all three curb instances using separate R5 paired candidate together. Other source/placement/algorithm retained. No old-version unilateral port mix, GPU/performance or real infrastructure engineering.'",1)
sys.argv=[str(p),str(root),str(r)];exec(compile(s,str(p),'exec'),globals())
