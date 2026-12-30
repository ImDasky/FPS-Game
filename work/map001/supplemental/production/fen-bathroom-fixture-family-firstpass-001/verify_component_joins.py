"""Actual mesh-coordinate interval contact tests on each authored closed source part.
Sampled contact/overlap only; intentional small decorative join intersections.
No operational hardware, no image generation.
"""
import numpy as np, pathlib,json,time
p=pathlib.Path(__file__).resolve().parent
rows=[];t0=time.monotonic()
def get(f):
 v=[];g={}
 for l in f.read_text().splitlines():
  x=l.split()
  if not x:continue
  if x[0]=='o':name=x[1];g.setdefault(name,[])
  elif l.startswith('# component: '):name=l[13:];g[name]=[]
  elif x[0]=='v':v.append(list(map(float,x[1:])))
  elif x[0]=='f':g[name].append(tuple(int(y.split('/')[0])-1 for y in x[1:]))
 v=np.asarray(v)
 return {k:v[np.asarray(f)] for k,f in g.items() if f}
def intervals(tri,x,z):
 a,b,c=tri[:,0],tri[:,1],tri[:,2]
 u=b[:,[0,2]]-a[:,[0,2]];v=c[:,[0,2]]-a[:,[0,2]];q=np.array([x,z])-a[:,[0,2]]
 cross=lambda x,y:x[:,0]*y[:,1]-x[:,1]*y[:,0]
 d=cross(u,v);nz=abs(d)>1e-13;dd=np.where(nz,d,1)
 t=cross(q,v)/dd;s=cross(u,q)/dd;ok=nz&(t>=-1e-6)&(s>=-1e-6)&(t+s<=1.000001)
 h=np.sort((a[:,1]+t*(b[:,1]-a[:,1])+s*(c[:,1]-a[:,1]))[ok])
 y=[]
 for x in h:
  if not y or abs(x-y[-1])>1e-7:y.append(float(x))
 if len(y)%2: return []
 return list(zip(y[::2],y[1::2]))
def test(g,a,b,region=None,k=11):
 aa,bb=g[a],g[b]
 alo=aa.reshape(-1,3).min(0);ahi=aa.reshape(-1,3).max(0);blo=bb.reshape(-1,3).min(0);bhi=bb.reshape(-1,3).max(0)
 lo=np.maximum(alo,blo);hi=np.minimum(ahi,bhi)
 if region:
  lo[[0,2]]=np.maximum(lo[[0,2]],region[0]);hi[[0,2]]=np.minimum(hi[[0,2]],region[1])
 ds=[];good=[]
 if np.all(hi[[0,2]]>lo[[0,2]]):
  for x in np.linspace(lo[0],hi[0],k+2)[1:-1]:
   for z in np.linspace(lo[2],hi[2],k+2)[1:-1]:
    ia=intervals(aa,x,z);ib=intervals(bb,x,z)
    if ia and ib:
     gap=max(min(s1,s2)-max(l1,l2) for l1,s1 in ia for l2,s2 in ib)
     ds.append(gap)
     if gap>=-.00015:good.append((float(x),float(z),float(gap)))
 return {'parts':[a,b],'actual_common_column_samples':len(ds),'contact_within_0p15mm':len(good),'max_actual_overlap_or_signed_gap_mm':float(max(ds)*1e3) if ds else None,'example':good[:3]}
for f in sorted((p/'host/Map001/Props').glob('C-BATHROOM_FIXTURE-00[234]/meshes/*.obj')):
 g=get(f);name=f.name;ts=[]
 if 'Toilet' in name:
  for a,b in [('BowlAndPedestal','RearCisternSupport'),('RearCisternSupport','CisternBody'),('CisternBody','SeparateCisternLid'),('BowlAndPedestal','SeparateOpenSeatRing')]:ts.append(test(g,a,b))
 elif 'Bath' in name:ts.append(test(g,'ContinuousMoldedBathShell','PassiveWasteTrim'))
 else:
  for k in range(2):
   for j in range(2):
    for kind in ['Side','End']:
     pad='Grate'+kind+'Seat'+str(k)+'_'+str(j)
     ts.append(test(g,'ClosedMoldedLowThresholdShell',pad))
     ts.append(test(g,'Grate'+kind+str(k),pad))
  for k in range(6):
   for side in range(2):ts.append(test(g,'GrateSide'+str(side),'GrateBar'+str(k),k=5))
 for t in ts:rows.append({'mesh':name,**t})
(p/'source-component-joins.json').write_text(json.dumps({'scope':'Actual authored closed-part source-column contact samples. Intended local joins; no whole collision/placement/visual review.','results':rows},indent=2)+'\n')
print('Actual sampled component joins',len(rows),'elapsed',time.monotonic()-t0)
for r in rows:
 if not r['contact_within_0p15mm']:print('NO CONTACT',r['mesh'],r['parts'],r['actual_common_column_samples'],r['max_actual_overlap_or_signed_gap_mm'])

assert all(r['contact_within_0p15mm']>0 for r in rows), 'Actual source component join missing'
