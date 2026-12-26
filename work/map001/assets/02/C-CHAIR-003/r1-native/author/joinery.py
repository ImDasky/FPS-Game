"""Measured from the final exported face indices, independent of author geometry routines. Fails if a socket is filled, an arm ends early, or an upholstery/side-rail support floats."""
from pathlib import Path
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];base=r/'production/Map001/Props/C-CHAIR-003/meshes'
def obj(f):
 v=[];groups={};cur=None
 for line in f.read_text().splitlines():
  d=line.split()
  if d[:2]==['#','component']:cur=d[2];groups[cur]=[]
  elif d[:1]==['v']:v.append(list(map(float,d[1:4])))
  elif d[:1]==['f']:groups[cur].append([int(q.split('/')[0])-1 for q in d[1:]])
 v=np.array(v)*1000
 return {k:v[np.array(o)]for k,o in groups.items()}
def hits(T,pos,axis=1):
 ax=[i for i in range(3)if i!=axis];q=T[:,:,ax];p=np.asarray(pos)[ax];v=q[:,1]-q[:,0];w=q[:,2]-q[:,0];d=p-q[:,0];cross=lambda u,b:u[:,0]*b[:,1]-u[:,1]*b[:,0];den=cross(v,w);keep=abs(den)>1.e-9
 a=np.zeros_like(den);b=a.copy();a[keep]=cross(d,w)[keep]/den[keep];b[keep]=cross(v,d)[keep]/den[keep];keep&=(a>=-1e-7)&(b>=-1e-7)&(a+b<=1.+1e-7)
 k=T[keep];hh=k[:,0,axis]+a[keep]*(k[:,1,axis]-k[:,0,axis])+b[keep]*(k[:,2,axis]-k[:,0,axis]);return sorted(set(np.round(hh,5)))
def lim(q):return [float(min(q)),float(max(q))]
def verify(tier):
 D={};pins={}
 for role in['wood','cloth']:
  f=base/f'SM_Idra_{role}_{tier}.obj';D.update(obj(f));pins[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
 assert len(D)==22
 m=[];sh=[];wrong=[];back=[];shoe=[];under=[];bearing_glue=[];felt_wrong=[];blank=[];rims=[];cord_cross=[]
 for s in [-1,1]:
  arm=D[f'mortised_palm_rail_{s}'];stay=D[f'curved_tilt_back_stile_{s}'];ring=D['curved_sprung_back_rail']
  for flag,z,y in[(-1,-165,559),(1,169,557)]:
   leg=D[f'tenoned_splayed_stile_{s}_{flag}'];felt=D[f'felt_sole_{s}_{flag}']
   for dx in[-4.7,-1.43,2.26,4.8]:
    for dz in[-3.64,.43,3.3]:
     p=[s*263+dx,0,z+dz];q=hits(arm,p);v=hits(leg,p);assert len(q)==2 and len(v)==2,(s,flag,'pocket',p,q,v)
     m.append(q[0]-v[-1]);blank.append(q[0]-y)
     # lift only the tenon/carcass by 2.2mm: real arm roof penetrated; geometry coordinates unchanged.
     wrong.append(q[0]-(v[-1]+2.2))
   for dx in[-10.6,10.6]:
    for dz in[-3.19,.33,3.2]:
     p=[s*263+dx,0,z+dz];a=hits(arm,p);v=hits(leg,p);assert len(a)==2 and len(v)==2
     sh.append(a[0]-v[-1])
   center=(felt.min(axis=(0,1))+felt.max(axis=(0,1)))/2
   for u in[-4.6,.42,4.47]:
    for k in[-5.1,1.23,5.14]:
     p=center+[u,0,k];vf=hits(felt,p);vl=hits(leg,p)
     assert len(vf)==2 and len(vl)>=2 and vf[0]==0.,('floor/felt',p,vf,vl);shoe.append(vl[0]-vf[-1]);felt_wrong.append(vl[0]-(vf[-1]-2.2))
  for y in[630,637,643,647]:
   for dx in[-5.5,-.47,3.15,5.68]:
    pos=[s*247+dx,y,0];sg=hits(stay,pos,2);bg=hits(ring,pos,2)
    assert len(sg)>=2 and len(bg)>=2,(s,y,dx,sg,bg);back.append(min(sg[-1],bg[-1])-max(sg[0],bg[0]))
  apron=D[f'seat_side_apron_{s}']
  for j,z in enumerate([-121,0,121]):
   slat=D[f'pitched_underseat_lamella_{j}']
   for x in [236.9,239.21,242.3]:
    for k in[-9.1,4.33,13.68]:
     pos=[s*x,0,z+k];a=hits(apron,pos);b=hits(slat,pos);assert len(a)==2 and len(b)==2
     bearing_glue.append(min(a[-1],b[-1])-max(a[0],b[0]))
  for z in[-28.13,8.1,43.62]:
   # Resolve separate welt material geometry and actual broad upholstery rather than illustration or color alone.
   for yoff in[-.24,.08,.33]:
    p=[0,359+.035*z+49.7+yoff,z];v=hits(D['gusseted_soft_seat'],p,0);w=hits(D['breather_piping_around_crown'],p,0)
    assert len(v)>=2 and len(w)==4,(p,v,w)
    outer=(v[-1]if s>0 else-v[0]);out=(w[-1]if s>0 else-w[0]);inn=(w[-2]if s>0 else-w[1]);rims.append(out-outer);cord_cross.append(outer-inn)
 for j,z in enumerate([-121,0,121]):
  for x in[-139.,-84.,-20.6,42.17,126.8]:
   for off in[-7.32,.57,9.12]:
    pos=[x,0,z+off];vf=hits(D['gusseted_soft_seat'],pos);vs=hits(D[f'pitched_underseat_lamella_{j}'],pos);assert len(vf)==2 and len(vs)==2
    under.append(vf[0]-vs[-1])
 assert .93<min(m)<=max(m)<1.11,(tier,'end relief',lim(m))
 assert -.145<min(sh)<=max(sh)<-.11,(tier,'arm shoulder',lim(sh))
 assert 13.04<min(blank)<=max(blank)<13.15,(tier,'carved mortise depth',lim(blank))
 assert max(wrong)<-1.,(tier,'raised',lim(wrong))
 assert min(back)>5.,(tier,'back join',lim(back))
 assert -.33<min(shoe)<=max(shoe)<-.20 and min(felt_wrong)>1.85,(tier,'foot fit',lim(shoe))
 assert -.23<min(under)<=max(under)<-.17,(tier,'slat seat',lim(under))
 assert min(bearing_glue)>7,(tier,'crossrail fit',lim(bearing_glue))
 assert min(rims)>.45 and min(cord_cross)>.09,(tier,'sewn overlap',lim(rims),lim(cord_cross))
 return {'triangles_source_sha256':pins,'measured_stations':{'socket_or_tenon':len(m),'arm_shoulders':len(sh),'stile_to_back_rail':len(back),'floor_sole':len(shoe),'cushion_bottom_to_slats':len(under),'support_slat_to_apron':len(bearing_glue),'corded_seam':len(rims)},'blind_mortise_real_depth_mm':lim(blank),'tenon_tip_to_socket_roof_air_mm':lim(m),'post_shoulder_bite_into_arm_mm_signed':lim(sh),'raised_only_tenon_2p2mm_intrusion_signed_mm':lim(wrong),'upper_back_stay_inscribed_overlap_mm':lim(back),'felt_to_real_post_mm_signed':lim(shoe),'drop_only_sole_2p2mm_gap_mm':lim(felt_wrong),'three_bearing_slats_to_seat_signed_mm':lim(under),'lamella_side_apron_real_overlap_mm':lim(bearing_glue),'piping_projection_from_seat_mm':lim(rims),'piping_inset_into_cushion_mm':lim(cord_cross)}
D={k:verify(k)for k in['Near','Far']};fs=r/'proof/physical-joinery-from-exports.json';fs.write_text(json.dumps({'asset':'C-CHAIR-003 Idra R1 original source','passed':True,'checks_from_actual_obj_faces_only':True,'tiers':D,'scope':'Static original game-art fit only. No engineering rating, target GPU or gameplay networking demonstrated.'},indent=2)+'\n');print('TRUE_IDRA_FIT',[(k,D[k]['measured_stations'])for k in D])
