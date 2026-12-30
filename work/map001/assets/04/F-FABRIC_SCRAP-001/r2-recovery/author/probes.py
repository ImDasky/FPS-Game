"""Independent physical queries of actual saved source OBJ triangles, without procedural rebuild or painted height. 
Vertical cross sections capture both actual thin wall interfaces, formed open neck through-axis and off-axis lip strike. 
All coordinates in mm for stable ray intersections."""
from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parents[1];D=P/'production';out={}
def load(k):
 path=(P/'proof/controls'if k.startswith('Smooth')else D/'meshes')/f'SM_URB_Larkwell_{k}.obj';V=[];F=[]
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
# Actual saved body source triangles only; independent of analytic authored formula.
import math
data=json.loads((P/'proof/source-geometry.json').read_text())
for k in ['Near','Far']:
 true=load(k);flat=load('Smooth'+k);stations=[];fold=[];gap=[];frays=0
 def put(kind,a,b,nearest=False):
  r=ray(true,np.array(a),np.array(b));s=ray(flat,np.array(a),np.array(b))
  if not nearest and any(any(x-y<.075 for y,x in zip(g,g[1:]))for g in [r,s]):return r,s,False
  d=dict(kind=kind,start_mm=a,end_mm=b,actual_hit_distance_mm=r[:1]if nearest else r,clean_control_hit_distance_mm=s[:1]if nearest else s,nearest_only=nearest)
  stations.append(d);return r,s,True
 for x in np.linspace(-89,89,12)+.193:
  for z in [-48.51,-27.31,-5.29,16.61,37.17,58.38]:
   r,s,ok=put('actual_shallow_drape',[float(x),20,float(z)],[float(x),-5,float(z)])
   if ok and r and s:fold.append(s[0]-r[0])
 # Actual double layer hem probes from saved source geometry paired rows.
 v,f=true;m=data[k]['surface_rows'];n=data[k]['cols'];mi=data[k]['main_surface_row'];A=v[:m*n].reshape(m,n,3);B=v[m*n:2*m*n].reshape(m,n,3)
 # actual under-return mid position in the second return row.
 for j in range(7,n-7,max(1,n//12)):
  # Avoid exact edge coincident vertices; interpolation gives real overlap under actual original main lip.
  for row in [0,1,2]:
   a=.63*(A[row,j]+B[row,j])*.5+.37*(A[row,j+1]+B[row,j+1])*.5
   x,z=float(a[0])+.019,float(a[2])-.043;r,s,ok=put('actual_turned_under_hem',[x,20,z],[x,-5,z])
   if ok and len(r)==4:gap.append(r[2]-r[1])
 assert len(gap)>=12 and float(np.median(gap))>.30,(k,len(gap),gap)
 assert len(fold)>=45 and max(fold)>5 and sum(x>2 for x in fold)>=10,(k,len(fold),max(fold),sum(x>2 for x in fold))
 # Real source frays outside torn boundary: nearest physically seen very fine strand, not actual flat sheet negative.
 for f0 in data[k]['fibers']:
  root=np.array(f0['root_mm']);tip=np.array(f0['tip_mm'])
  for t in (.55,.75,.91):
   pt=root+(tip-root)*t;x,z=float(pt[0]),float(pt[2]);r,s,ok=put('actual_fine_fray_tip',[x,14,z],[x,-3,z],True)
   if r and not s:frays+=1;break
 assert frays>=min(8,data[k]['fiber_count']//2),(k,frays)
 supports=[]
 # support points actual near source lower surface, spread across low flat regions.
 low=v[:2*m*n][v[:2*m*n,1]<.004]
 for anchor in [(-79,-36),(-49,38),(1,-40),(52,24),(81,-7)]:
  order=np.argsort(np.linalg.norm(low[:,::2]-np.array(anchor),axis=1))
  for i in order:
   pt=low[i];x,z=float(pt[0])+.017,float(pt[2])+.029;rr=ray(true,np.array([x,20,z]),np.array([x,-5,z]))
   if rr and abs(20-rr[-1])<.035:
    supports.append({'xz_mm':[x,z],'bottom_contact_mm':20-rr[-1]});break
 assert len(supports)==5,(k,supports)
 out[k]={'stations':stations,'actual_drape_delta_mm_range':[float(min(fold)),float(max(fold))],'actual_drape_gt2_count':sum(x>2 for x in fold),'actual_turned_under_4interface_count':len(gap),'actual_real_hem_gap_mm_min_max_median':[float(min(gap)),float(max(gap)),float(np.median(gap))],'actual_fray_nearest_outside_flat_count':frays,'supports':supports}
 print(k,len(stations),'fold',min(fold),max(fold),sum(x>2 for x in fold),'hem',len(gap),min(gap),max(gap),'frays',frays,'supports',supports,flush=True)
(P/'proof/actual-source-probes.json').write_text(json.dumps({'tiers':out,'scope':'Actual saved triangle intersections: shallow drape versus flat, true turned-under hem 4-interface gap, actual fine fray nearest outside flat source boundary, physical actual ground contacts. No cloth simulation.'},indent=2)+'\n')
