"""Independent physical queries of actual saved source OBJ triangles, without procedural rebuild or painted height. 
Vertical cross sections capture both actual thin wall interfaces, formed open neck through-axis and off-axis lip strike. 
All coordinates in mm for stable ray intersections."""
from pathlib import Path
import json,math,numpy as np
pi=math.pi
P=Path(__file__).resolve().parents[1];D=P/'production';out={}
def load(k):
 path=(P/'proof/controls'if k.startswith(('Smooth','Seamless'))else D/'meshes')/f'SM_URB_Alderkin_{k}.obj';V=[];F=[]
 for l in path.read_text().splitlines():
  if l.startswith('v '):V.append([float(x)*1000 for x in l.split()[1:]])
  if l.startswith('f '):F.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
 return np.array(V),np.array(F)
def ray(body,origin,end):
 v,f=body;tri=v[f];a,b,c=np.moveaxis(tri,1,0);dr=np.array(end)-origin;L=np.linalg.norm(dr);dr/=L
 e1=b-a;e2=c-a;p=np.cross(np.broadcast_to(dr,e2.shape),e2);det=np.einsum('ij,ij->i',e1,p);ok=abs(det)>1e-10
 inv=np.divide(1,det,out=np.zeros_like(det),where=ok);t=np.asarray(origin)-a;u=np.einsum('ij,ij->i',t,p)*inv;q=np.cross(t,e1);w=np.einsum('j,ij->i',dr,q)*inv;dist=np.einsum('ij,ij->i',e2,q)*inv
 hit=np.sort(dist[ok&(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)&(dist>=0)&(dist<=L)]);unique=[]
 for x in hit:
  if not unique or abs(x-unique[-1])>.018:unique.append(float(x))
 return unique
data=json.loads((P/'proof/source-geometry.json').read_text())
for k in ['Near','Far']:
 true=load(k);clean=load('Smooth'+k);seamless=load('SeamlessNear')if k=='Near'else None;stations=[];open_n=0;rim_d=[];side_shift=0;seam_d=[]
 def put(kind,a,b,third=False):
  r=ray(true,np.array(a),np.array(b));s=ray(clean,np.array(a),np.array(b));q=ray(seamless,np.array(a),np.array(b))if third else None
  # Exclude rays whose distinct intersections lie below native iterative ray epsilon; recorded physical stations only.
  if any(any(x-y<.075 for y,x in zip(g,g[1:]))for g in [r,s]+([q]if q is not None else [])):return r,s,q,False
  d=dict(kind=kind,start_mm=a,end_mm=b,actual_hit_distance_mm=r,clean_control_hit_distance_mm=s)
  if third:d['seamless_control_hit_distance_mm']=q
  stations.append(d);return r,s,q,True
 for x in [-31.3,-15.8,.33,16.2,31.7]:
  for z in [-16.7,.23,16.1]:
   r,s,_,ok=put('actual_open_cavity_to_base',[x,42,z],[x,-7,z])
   assert ok and len(r)==2 and len(s)==2 and r[0]>37,(k,'open cavity',x,z,r,s)
   open_n+=1
 # Actual side collapse and physically vacant raised nominal rim, horizontal source probes.
 for angle in np.linspace(-pi,pi,15,endpoint=False)+.017:
  d=np.array([math.cos(angle)*57,math.sin(angle)*37]);d=d/np.linalg.norm(d)
  for y in [9.31,14.23,19.21,22.17]:
   a=[d[0]*91,y,d[1]*91];b=[0,y,0];r,s,_,ok=put('side_crush_actual',[float(x)for x in a],b)
   if ok:side_shift+=int((bool(r)!=bool(s))or(bool(r)and bool(s)and abs(r[0]-s[0])>2))
 # Independent actual ring crown samples on true mesh from saved actual vertices; physical raised bead, not texture.
 v,f=true;m=data[k]['rings_body'];n=data[k]['angular_stations'];O=v[(m-1)*n:m*n];I=v[(2*m-1)*n:2*m*n]
 for j in range(0,n,max(1,n//15)):
  j1=(j+1)%n
  u=.67*.5*(O[j]+I[j])+.33*.5*(O[j1]+I[j1]);x,z=float(u[0]),float(u[2]);r,s,_,ok=put('actual_rolled_rim',[x,42,z],[x,-7,z])
  if ok and r:
   delta=42-r[0]-float(u[1]);rim_d.append(delta)
 assert len(rim_d)>=10 and np.median(rim_d)>.20,(k,rim_d)
 if seamless is not None:
  for y in [6.4,9.4,12.4,15.4,17.4]:
   for t in np.linspace(-.73,-.39,14):
    d=np.array([math.cos(t)*57,math.sin(t)*37]);d=d/np.linalg.norm(d)
    r,s,z,ok=put('actual_folded_seam_vs_same_crush_without_seam',[float(d[0]*91),y,float(d[1]*91)],[0,y,0],True)
    if ok and r and z:seam_d.append(z[0]-r[0])
  assert max(seam_d)>.85 and sum(x>.50 for x in seam_d)>=3,(k,max(seam_d),sum(x>.5 for x in seam_d))
 # Exact physical bottom contacts from actual source, distributed around actual annular foot.
 supports=[]
 for a in np.linspace(-pi,pi,5,endpoint=False)+.094:
  target=np.array([54*math.cos(a),0.,35*math.sin(a)])
  low=v[v[:,1]<.00005];order=np.argsort(np.linalg.norm(low-target,axis=1))
  for j in order:
   x,y,z=low[j];q=np.array([x*.9998+.013,42,z*.9998+.019]);end=np.array([q[0],-7,q[2]])
   hit=ray(true,q,end)
   if hit and abs(q[1]-hit[-1])<.055:
    supports.append(dict(xz_mm=[float(q[0]),float(q[2])],ground_hit_mm=float(q[1]-hit[-1])));break
 assert len(supports)==5,(k,supports)
 assert side_shift>=8,(k,side_shift)
 out[k]={'stations':stations,'actual_open_cavity_base_count':open_n,'actual_side_crush_distinct_count':side_shift,'actual_rim_true_crown_delta_mm':rim_d,'actual_seam_ridge_delta_mm_range':[min(seam_d),max(seam_d)]if seam_d else None,'actual_folded_seam_abs_count_gt_point5mm':sum(x>.5 for x in seam_d),'supports':supports}
 print(k,len(stations),'open',open_n,'side',side_shift,'crown',len(rim_d),float(np.median(rim_d)),'seam', ([min(seam_d),max(seam_d)],sum(x>.5 for x in seam_d))if seam_d else None,flush=True)
(P/'proof/actual-source-probes.json').write_text(json.dumps({'tiers':out,'scope':'Independent analytic actual saved OBJ triangle ray geometry: open cavity through absent lid to actual thin base, physical warped side, actual rolled lip crown, actual same-crush seamless control, physical foot contact. Native ray witnesses separate.'},indent=2)+'\n')
