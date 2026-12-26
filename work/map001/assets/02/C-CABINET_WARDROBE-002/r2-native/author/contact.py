"""Measure actual sampled triangle intersections by original named components, not design input dimensions."""
from pathlib import Path
import numpy as np,json,sys,hashlib
R=Path(__file__).resolve().parents[1]
def obj(fname):
 vs=[];tris={};part=''
 for row in Path(fname).read_text().splitlines():
  w=row.split()
  if not w:continue
  if w[:2]==['#','component']:part=w[2];tris[part]=[]
  if w[0]=='v':vs.append(list(map(float,w[1:])))
  if w[0]=='f':tris[part].append([int(s.split('/')[0])-1 for s in w[1:]])
 return {k:np.array(vs,dtype=np.float64)[np.array(t)]for k,t in tris.items()}
def depths(mesh,xy):
 p=mesh[:,:,:2];u=p[:,0];v=p[:,1]-u;w=p[:,2]-u;l=xy-u;den=v[:,0]*w[:,1]-v[:,1]*w[:,0]
 good=abs(den)>1e-12
 a=np.zeros(len(p));b=a.copy();a[good]=(l[good,0]*w[good,1]-l[good,1]*w[good,0])/den[good];b[good]=(v[good,0]*l[good,1]-v[good,1]*l[good,0])/den[good]
 good&=(a>=-1e-7)&(b>=-1e-7)&(a+b<=1+1e-7)
 z=mesh[:,0,2]+(mesh[:,1,2]-mesh[:,0,2])*a+(mesh[:,2,2]-mesh[:,0,2])*b;return np.unique(np.round(z[good],8))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def audit(d):
 ret={}
 for lod in ['Near','Far']:
  f=d/'production/Map001/Props/C-CABINET_WARDROBE-002/meshes'/f'SM_VelinFlatFile_{lod}.obj';m=obj(f);old=[];back=[];new=[];rim=[]
  for i in range(5):
   cy=.145+i*.12245;main=m[f'pressed_drawer_face_{i}'];card=m[f'label_card_{i}'];pan=m.get(f'folded_register_pan_{i}')
   for x in [.3145,.3317,.3421,.3579,.371]:
    for dy in [-.007,.001,.0065]:
     xy=[x,cy+dy];body=depths(main,xy);paper=depths(card,xy);assert len(body)>=2 and len(paper)>=2
     old.append((paper.min()-body.max())*1000)
     if pan is not None:
      p=depths(pan,xy);assert len(p)==2,(p,xy)
      back.append((p.min()-body.max())*1000);new.append((paper.min()-p.max())*1000)
   if pan is not None:
    for sx in [-1,1]:
     for dy in [-.0065,.003,.008]:
      xy=[.342+sx*.0371,cy+dy];p=depths(pan,xy);rib=depths(m[f'label_side_{i}_{sx}'],xy);assert len(p)>=2 and len(rib)>=2
      rim.append((rib.min()-p.max())*1000)
  ret[lod]={'path':f.name,'sha256':sha(f),'direct_drawer_to_paper_airgap_mm': [min(old),max(old)],'samples':len(old),'pan_present':bool(back),'mount_pan_to_face_mm':([min(back),max(back)]if back else None),'paper_to_pan_mm': [min(new),max(new)] if new else None,'side_rim_to_pan_mm':[min(rim),max(rim)]if rim else None,'rim_samples':len(rim)}
 return ret
if __name__=='__main__':
 _,control,output=sys.argv;a=audit(Path(control));b=audit(R);result={'asset':'C-CABINET_WARDROBE-002','cause':'R1 shadowed air between card and actual drawn drawer; R2 physical metal pan closes this locally without flattening pocket. Negative signed gap = tiny visual bed overlap.','control_R1':a,'candidate_R2':b}
 for lod in b:
  assert a[lod]['direct_drawer_to_paper_airgap_mm'][0]>1.5 and b[lod]['samples']==75
  assert -.08 < b[lod]['paper_to_pan_mm'][0] <= b[lod]['paper_to_pan_mm'][1] < 0
  assert -.42 < b[lod]['mount_pan_to_face_mm'][0] <= b[lod]['mount_pan_to_face_mm'][1] < -.30
  assert -.14 < b[lod]['side_rim_to_pan_mm'][0] <= b[lod]['side_rim_to_pan_mm'][1] < 0
 Path(output).write_text(json.dumps(result,indent=2)+'\n');print('PASS',b['Near'])
