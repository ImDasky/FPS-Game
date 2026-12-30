from pathlib import Path
import json,sys
import numpy as np
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def area(a):
 if len(a)<3:return 0.
 return abs(sum(cross(a[i],a[(i+1)%len(a)])for i in range(len(a))))*.5
def clip(subject,clipper):
 if sum(cross(clipper[i],clipper[(i+1)%len(clipper)]) for i in range(len(clipper)))<0:clipper=clipper[::-1]
 out=list(subject)
 for i in range(len(clipper)):
  a=clipper[i];b=clipper[(i+1)%len(clipper)];edge=b-a;old=out;out=[]
  if not old:break
  for j,p in enumerate(old):
   q=old[(j+1)%len(old)];dp=cross(edge,p-a);dq=cross(edge,q-a);pi=dp>=-1e-11;qi=dq>=-1e-11
   if pi:out.append(p)
   if pi!=qi and abs(dp-dq)>1e-15:out.append(p+dp/(dp-dq)*(q-p))
 return area(out)
d=json.loads(Path(sys.argv[1]).read_text());out={}
for k in ['A-BALCONY-003 Rail','A-BALCONY-005 Rail','A-BALCONY-004 Stone+TerminalCap']:
 if '+TerminalCap'in k:
  a=np.asarray(d['A-BALCONY-004 Stone'])[:,:,[0,2]];b=np.asarray(d['A-BALCONY-004 TerminalCap'])[:,:,[0,2]];pairs=[(i,j)for i in range(len(a))for j in range(len(b))]
 else:
  a=np.asarray(d[k])[:,:,[0,2]];b=a;pairs=[(i,j)for i in range(len(a))for j in range(i+1,len(b))]
 hits=[]
 for i,j in pairs:
  q=clip(a[i],b[j])
  if q>1e-9:hits.append([i,j,q])
 out[k]={'actual_coplanar_overlap_pairs':hits,'sum_area_m2':sum(x[2]for x in hits),'pass':not hits}
Path(sys.argv[2]).write_text(json.dumps({'scope':'Actual imported indexed planar top face triangle intersection. Adjacent zero-area edge contacts accepted; >1e-9m² overlap held. No optical proof.','checks':out},indent=2)+'\n');print([(k,len(v['actual_coplanar_overlap_pairs']),v['sum_area_m2'])for k,v in out.items()])
