"""Independent sliced-polyline audit on actual written R3 stone vertices.
Not a general continuous-time proof; tests all authored ring planes and three interior levels per triangulated slab."""
import numpy as np,json,sys
from pathlib import Path
p=Path(sys.argv[1]);rep=json.loads((p/'native/source-dimensions.json').read_text());report=[]
def cross2(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def overlaps(r):
 a=r;b=np.roll(r,-1,axis=0);d=b-a;n=len(r);i,j=np.triu_indices(n,1);ok=(j!=i+1)&~((i==0)&(j==n-1));i=i[ok];j=j[ok]
 c1=cross2(d[i],a[j]-a[i]);c2=cross2(d[i],b[j]-a[i]);c3=cross2(d[j],a[i]-a[j]);c4=cross2(d[j],b[i]-a[j]);return int(np.sum((c1*c2<-1e-17)&(c3*c4<-1e-17)))
for k in ['QuoinsNear','QuoinsFar']:
 role=rep['roles'][k];v=np.array([list(map(float,s.split()[1:]))for s in (p/'native'/role['file']).read_text().splitlines()if s.startswith('v ')]);start=0;tested=0;collisions=0;bad=[];last_top=-1
 for comp in role['components']:
  w=v[start:start+comp['vertices']];start+=comp['vertices'];ys=np.unique(w[:,1]);rings=np.array([w[w[:,1]==y][:,[0,2]]for y in ys])
  assert len(rings)>2 and min(np.diff(ys))>0
  assert ys[0]-last_top>=.00799 or last_top<0
  last_top=ys[-1]
  for a in rings:
   tested+=1;nc=overlaps(a);collisions+=nc
  for a,b in zip(rings,rings[1:]):
   for t in [.25,.5,.75]:
    # R3 side two triangles per quad: horizontal section includes exact interpolated edge and diagonal cuts.
    e=(1-t)*a+t*b;di=(1-t)*a+t*np.roll(b,-1,axis=0);r=np.empty((2*len(a),2));r[0::2]=e;r[1::2]=di
    tested+=1;nc=overlaps(r);collisions+=nc
    if nc:bad.append(comp['name'])
 assert start==len(v)
 report.append(dict(tier=k,actual_vertices=len(v),horizontal_ring_and_slab_samples=tested,proper_nonadjacent_segment_crossings=collisions,failed_components=sorted(set(bad))))
res={'asset':'A-CORNER-003 R3','scope':'Independent sampled section audit on written source meshes: every authored ring and 0.25/0.5/0.75 interpolated triangulated slab levels. Positive-volume/oriented manifold/UV checks separate; no proof for untested exact fractional levels.','reports':report};(p/'checks/actual-sliced-stone-crossing-audit.json').write_text(json.dumps(res,indent=2)+'\n');print(res)
assert all(x['proper_nonadjacent_segment_crossings']==0 for x in report)
