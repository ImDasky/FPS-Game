"""Independent physical queries of actual saved source OBJ triangles, without procedural rebuild or painted height. 
Vertical cross sections capture both actual thin wall interfaces, formed open neck through-axis and off-axis lip strike. 
All coordinates in mm for stable ray intersections."""
from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parents[1];D=P/'production';out={}
def load(k):
 path=(P/'proof/controls'if k.startswith('Smooth')else D/'meshes')/f'SM_URB_Dunmere_{k}.obj';V=[];F=[]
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
for k in ['Near','Far']:
 true=load(k);clean=load('Smooth'+k);stations=[];tops=[];four=0
 def put(kind,a,b):
  r=ray(true,np.array(a),np.array(b));s=ray(clean,np.array(a),np.array(b));d=dict(kind=kind,start_mm=a,end_mm=b,actual_hit_distance_mm=r,clean_control_hit_distance_mm=s);stations.append(d);return r,s
 for x in np.linspace(-104,52,13)+.139:
  for z in [-22.31,-11.73,-.37,10.91,21.27]:
   r,s=put('vertical_double_shell',[float(x),85,float(z)],[float(x),-8,float(z)])
   if r and s:tops.append(s[0]-r[0]);four+=int(len(r)==4)
 # Physically open formed hollow neck we test short throat axis, inward vs deliberately offset lip strike.
 for y,z in [(26.51,.23),(24.18,1.39),(29.54,-2.07),(33.23,.41),(26.38,7.82)]:
  r,s=put('open_throat',[145,y,z],[96,y,z]);assert not r and not s,(k,'open throat',y,z,r,s)
 for y,z in [(37.4,.31),(36.96,1.2),(26.71,11.18),(15.46,-.31)]:
  r,s=put('off_axis_lip',[145,y,z],[96,y,z]);assert r and s,(k,'lip sensitivity',y,z,r,s)
 # Through actual hollow collar vs false cap, physical interior ray eventually sees cavity bottom/dented wall.
 for y,z in [(26.51,.23),(24.18,1.39),(29.54,-2.07)]:
  r,s=put('deep_inside',[145,y,z],[-140,y,z]);assert r and min(r)>49,(k,'deep',r)
 # Exact actual support candidates from authored near outer surface on low centreline; test slightly off exact shared triangle edge.
 v,f=true;supports=[]
 for anchor in (-103,-68,-25,12,42):
  low=v[(v[:,1]<.00005)&(np.abs(v[:,0]-anchor)<8)]
  for pt in low:
   q=[float(pt[0])+.021,60,float(pt[2])+.078];e=[q[0],-8,q[2]];r=ray(true,np.array(q),np.array(e))
   if r and abs(q[1]-r[-1])<.065:
    supports.append(dict(xz_mm=[q[0],q[2]],ground_hit_mm=q[1]-r[-1]));break
 assert len(supports)==5,(k,supports)
 assert four>=20 and min(tops)<-3 and sum(abs(x)>2 for x in tops)>=12,(k,four,min(tops),max(tops),sum(abs(x)>2 for x in tops))
 out[k]={'stations':stations,'actual_four_interface_cross_sections':four,'actual_top_dent_delta_mm_range':[min(tops),max(tops)],'actual_abs_top_dent_gt_2mm':sum(abs(x)>2 for x in tops),'supports':supports}
 print(k,len(stations),four,[min(tops),max(tops)],sum(abs(x)>2 for x in tops),supports,flush=True)
(P/'proof/actual-source-probes.json').write_text(json.dumps({'tiers':out,'scope':'Independent analytic intersections of saved actual source triangles; shell interfaces with true open throat and deliberately off-axis real lip negative, clean physical molded same-body control, actual grounded support. Intersections at mm along finite ray.'},indent=2)+'\n')
