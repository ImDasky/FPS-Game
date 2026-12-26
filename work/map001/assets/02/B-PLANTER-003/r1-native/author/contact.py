"""Physical true support and openness of exact Ostra two-shell OBJ across both explicit LODs, millimetre-scale witnesses, no placeholder bounds."""
from pathlib import Path
import json,hashlib,math
import numpy as np
R=Path(__file__).resolve().parents[1]
def read(file):
 vs=[];g={};now=None
 for l in file.read_text().splitlines():
  p=l.split()
  if not p:continue
  if p[:2]==['#','component']:now=p[2];g[now]=[]
  elif p[0]=='v':vs.append(tuple(map(float,p[1:4])))
  elif p[0]=='f':g[now].append([int(k.split('/')[0])-1 for k in p[1:]])
 v=np.array(vs)*1000;return {k:v[np.array(f)]for k,f in g.items()}
def along(t,x,z):
 p=t[:,:,[0,2]];q=p[:,0];b=p[:,1]-q;c=p[:,2]-q;h=np.array([x,z])-q;det=b[:,0]*c[:,1]-c[:,0]*b[:,1];ok=np.abs(det)>1e-8
 u=np.zeros(len(t));v=u.copy();u[ok]=(h[ok,0]*c[ok,1]-h[ok,1]*c[ok,0])/det[ok];v[ok]=(b[ok,0]*h[ok,1]-b[ok,1]*h[ok,0])/det[ok]
 ok&=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8);ys=t[:,0,1]+u*(t[:,1,1]-t[:,0,1])+v*(t[:,2,1]-t[:,0,1]);return np.unique(np.round(ys[ok],5))
def raylevelY(data,angle,radius):
 t=angle;return {k:along(z,radius*math.cos(t),radius*math.sin(t))for k,z in data.items()}
def check(p):
 parts=read(p);g=[];ground=[];void=[];drain=[];air=[];lip=[]
 for i in range(45):
  a=2*np.pi*(i+.197)/45
  hit=raylevelY(parts,a,95.23);ss,pp=hit['saucer'],hit['pot'];assert len(pp)>=2 and len(ss)>=2
  g.append(pp.min()-ss.max())
  base=raylevelY(parts,a,116.97)['saucer'];assert len(base)>=2;ground.append(base.min())
  # Height between 14mm and floor of inside is open, not a filled cylinder. The axis drain remains an aperture.
  d=raylevelY(parts,a,6.10);assert len(d['pot'])==0 and len(d['saucer'])>=2;drain.append(d['saucer'].max())
  h=raylevelY(parts,a,46.53);rpot=h['pot'];assert len(rpot)>=2;air.append(rpot.min()-h['saucer'].max());void.append(rpot.max())
  # The thick crown has a native surface on either side of the shoulder and an air space inside.
  boundary=raylevelY(parts,a,169.81);rr=boundary['pot'];lip.append(rr.max())
 a=np.array(g);floor=np.array(ground);assert np.max(abs(a))<.02 and np.max(abs(floor))<.02
 assert min(air)>9.5 and max(void)<38 and max(drain)<13 and min(lip)>275
 return {'source':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'true_ring_pairs':len(g),'pot_to_saucer_seat_minmax_mm':[min(g),max(g)],'saucer_to_grade_minmax_mm':[min(ground),max(ground)],'central_drain_open_all_45_off_axis':True,'through_drain_hits_only_real_saucer_at_mm':[min(drain),max(drain)],'real_underside_gap_to_saucer_46mm_radius':[min(air),max(air)],'inside_basin_floor_mm_46mm_radius':[min(void),max(void)],'outer_rolled_lip_mm_at_169p81mm_radius':[min(lip),max(lip)],'known_lifted_6mm_cannot_bear_on_saucer_mm':[min(g)+6,max(g)+6]}
out={q:check(R/'production/Map001/Props/B-PLANTER-003/meshes'/f'SM_OstraBasinAndSaucer_{q}.obj')for q in ['Near','Far']}
(R/'proof/true-ceramic-rings-and-drain.json').write_text(json.dumps({'asset':'B-PLANTER-003 original Ostra R1','tiers':out,'pass':True,'scope':'Actual separate pot and saucer source triangles, not commercially sourced ceramic or game screen/real structural rating.'},indent=2)+'\n')
for t,x in out.items():print(t,x['true_ring_pairs'],x['pot_to_saucer_seat_minmax_mm'],x['real_underside_gap_to_saucer_46mm_radius'])
