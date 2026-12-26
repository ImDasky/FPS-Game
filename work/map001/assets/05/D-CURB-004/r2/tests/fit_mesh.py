"""Detached, independently sampled actual Godot-decoded geometry, not generator formulas as proof."""
from pathlib import Path
import json,numpy as np,hashlib,math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'evidence'
def get(name,role=None):
 data=json.loads((E/name).read_text());obs=[]
 for s in (data if role is None else [data[role]]):
  v=np.asarray(s['p']);i=np.asarray(s['i']).reshape(-1,3);obs.append(v[i])
 return np.concatenate(obs)
def hit(tris,o,d):
 d=np.asarray(d,float);o=np.asarray(o,float);a,b,c=tris.transpose(1,0,2);p=np.cross(d,c-a);det=((b-a)*p).sum(-1)
 mask=np.abs(det)>1e-12;inv=np.zeros_like(det);inv[mask]=1/det[mask];rel=o-a;u=(rel*p).sum(-1)*inv;q=np.cross(rel,b-a);v=(q*d).sum(-1)*inv;t=((c-a)*q).sum(-1)*inv
 t=t[mask&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>1e-7)]
 return None if len(t)==0 else float(t.min())
def geom(tr):
 pts, inv=np.unique(np.round(tr.reshape(-1,3),6),axis=0,return_inverse=True);i=inv.reshape(-1,3)
 # A piece represents its true solid including cap. UV/normal seams do not split geometry.
 ed=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]);ed.sort(axis=1)
 ep,cnt=np.unique(ed,axis=0,return_counts=True);mat=coo_matrix((np.ones(len(ep)),ep.T),shape=(len(pts),len(pts)))
 n,lab=connected_components(mat,directed=False); cp=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]);v=-np.einsum('ij,ij->i',tr[:,0],cp)/6.
 return {'closed_parts':n,'nonpaired_edges':int(np.sum(cnt!=2)),'degenerate_faces':int(np.sum(np.linalg.norm(cp,axis=1)<1e-12)),'signed_volumes_m3':[float(sum(v[lab[i[:,0]]==k])) for k in range(n)]}
def centre(t):
 a=np.clip((t-.25)/3.5,0.,1.);x=.5*a**3*(a*(6*a-15)+10);s=.5/3.5*30*a*a*(a-1)**2;return float(x),float(s)
def p(t,q,y):
 x,s=centre(t);n=np.array([1.,0,s]);n/=np.linalg.norm(n);return np.array([x,y,-t])+n*q,n
out={'model':'D-CURB-004 R2','source':'native Godot 4.8 ArrayMesh arrays; recomputed genuine geometry of R2 D-CURB-001 Blender source receiver; external exact PBR data. Not a native GPU screenshot or map acceptance.','systems':{},'joins':{},'failures':[]}
T={}
for tier in ['Near','Far']:
 key=tier;pos=get(f'curb004-{tier}-native.json');neg=get(f'curb004-{tier}-blind-flat-control.json');old=get(f'straight-{tier}.json');T[tier]=(pos,old);g=[geom(get(f'curb004-{tier}-native.json',j)) for j in [0,1]]
 z0,z1=[],[];fall=[];outside=[];depressed=[]
 for t in np.linspace(2.33,2.68,33):
  for y in [.029,.035,.039]:
   a,n=p(t,-.09,y);r=hit(pos,a,n);b=hit(neg,a,n);depressed.append((r-b)*1000)
 for t in [.205,.712,1.33,1.71,2.10,2.202,2.83,3.22,3.61,3.89]:
  a,n=p(t,-.09,.035);outside.append(abs(hit(pos,a,n)-hit(neg,a,n))*1000)
 for t in np.r_[np.linspace(.01,.99,19),np.linspace(1.01,1.99,19),np.linspace(2.01,2.99,19),np.linspace(3.01,3.99,19)]:
  a,_=p(t,.086,.5);r=hit(pos,a,[0,-1,0]);z0.append(.5-r)
 for t in [0.001,1.,2.,3.,3.999]:
  a,_=p(t,.083,.5);z1.append(.5-hit(pos,a,[0,-1,0]))
 # Reverse direction looks toward back of stone below slot: no complete hole.
 for t in np.linspace(2.34,2.67,9):
  a,n=p(t,.23,.035);v=hit(pos,a,-n);fall.append(v)
 rec={'topology':g,'real_blind_relief_mm_range_99':list(map(float,[min(depressed),max(depressed)])),'outside_cut_positive_vs_flat_mm_max':max(outside),'unaltered_adjacent_stations':len(outside),'top_height_m_76':list(map(float,[min(z0),max(z0)])),'joint_backing_height_m_5':z1,'rear_wall_hit_m_9':fall}
 out['systems'][tier]=rec;
 if any(g[i]['closed_parts']!=n or g[i]['nonpaired_edges'] or g[i]['degenerate_faces'] or any(v<=0 for v in g[i]['signed_volumes_m3']) for i,n in enumerate([4,5])):out['failures'].append(tier+' shell topology')
 if min(depressed)<16. or max(depressed)>20. or max(outside)>.03:out['failures'].append(tier+' missing relief')
 if any(abs(v-.1)>.00002 for v in z0) or any(abs(v-.093)>.00005 for v in z1):out['failures'].append(tier+' wrong grade')
for ct in ['Near','Far']:
 for wt in ['Near','Far']:
  new,orig=T[ct][0],T[wt][1]
  for s in [0,1]:
   offset=.5*s;zn=-4*s;zo=-4*(1-s);dn=1 if s else -1;do=-dn;pack=[]
   hits=ref=agree=gaps=0
   for xx in np.linspace(-.015,.213,13):
    for y in [-.13,-.093,-.037,.009,.037,.075,.085,.097,.112]:
     a=[xx+offset,y,zn-dn*.00065];b=[xx,y,zo-do*.00065]
     def approx(t):return t is not None and abs(t-.00065)<.000010
     h,j=approx(hit(new,a,[0,0,dn])),approx(hit(orig,b,[0,0,do]));hits+=int(h);ref+=int(j);agree+=int(h==j)
     if h and j:
      neg=hit(orig,[xx,y,zo-do*.02065],[0,0,do]);gaps+=int(neg is not None and neg>.0205)
   name=f'{ct}-to-{wt}-'+str(s);out['joins'][name]={'physical_end_cross_section_agreement':agree,'sample_points':117,'both_support_face_samples':hits,'witness_support_face_samples':ref,'shift_20mm_actual_gap_detected':gaps}
   if agree!=117 or hits!=ref or ref<60 or gaps!=hits:out['failures'].append(name)
(E/'actual-fit-and-depth.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=1));raise SystemExit(int(bool(out['failures'])))
