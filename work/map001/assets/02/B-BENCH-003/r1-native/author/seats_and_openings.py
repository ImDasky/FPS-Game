"""Ray measurements on the actual four Silvo OBJ exports only; no author geometry helpers or assumed CAD datum as a substitute for intersection."""
from pathlib import Path
import numpy as np,json,hashlib,sys
r=Path(__file__).resolve().parents[1];base=r/'production/Map001/Props/B-BENCH-003/meshes'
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
def V(tier):
 D={};pins={}
 for role in ['wood','steel']:
  f=base/f'SM_Silvo_{role}_{tier}.obj';D.update(obj(f));pins[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
 assert len(D)==46
 seats=[];backs=[];endseats=[];lugcast=[];fas=[];windows=[];feet=[];tierlogs={};errors=[]
 def line(a,b,at,axis):
  A=hits(a,at,axis);B=hits(b,at,axis)
  return (A,B)if len(A)>=2 and len(B)>=2 else None
 for sx in [-1,1]:
  cast=D[f'cast_pier_with_two_open_apertures_{sx}']
  for e,z in enumerate([-267.7,253.]):
   shoe=D[f'integral_sole_{sx}_{e}']
   for dx in[-8.31,-3.14,4.66,8.43]:
    for dz in[-11.28,.43,9.82]:
     p=[sx*788+dx,0,z+dz];q=line(cast,shoe,p,1);assert q,(p,'sole')
     A,B=q;feet.append(A[0]-B[-1]);assert abs(B[0])<.00005
  for y in[479.,500.,536.,370.,376.,382.]:
   for z in[-44.,-18.,9.,38.]:
    fl=hits(cast,[0,y,z],0);windows.append(not len(fl))
  for y in[399.,403.,408.]:
   for z in[-40.,5.,36.]:
    fl=hits(cast,[0,y,z],0);windows.append(len(fl)==2 and abs((fl[-1]-fl[0])-27.)<.002)
  for back,n in[(False,5),(True,3)]:
   for j in range(n):
    label='back'if back else'seat';wood=D[f'{label}_laminated_individual_slat_{j}'];lug=D[f'{label}_shoe_{j}_{sx}'];fit=D[f'{label}_keeper_{j}_{sx}']
    cy=(wood.min(axis=(0,1))+wood.max(axis=(0,1)))/2;ty=(lug.min(axis=(0,1))+lug.max(axis=(0,1)))/2;fc=(fit.min(axis=(0,1))+fit.max(axis=(0,1)))/2
    key=f'{sx}:{label}{j}';tierlogs[key]={'lug_origin':ty.tolist()}
    for dx in[746.2,749.8,754.83,760.86,763.12]:
     for v in[-5.01,.324,4.78]:
      axis=2 if back else 1;p=cy.copy();p[0]=sx*dx;p[1 if back else 2]+=v
      q=line(wood,lug,p,axis)
      if not q:errors.append([key,'no wood/lug station',p.tolist()]);continue
      W,L=q;contact=W[0]-L[-1]
      (backs if back else seats).append(contact)
    for offset in[-4.8,.673,4.65]:
     for bias in[-1.06,.21,1.28]:
      q=ty.copy();q[1 if back else 2]+=offset;q[2 if back else 1]+=bias;da=line(cast,lug,q,0)
      if not da:errors.append([key,'shoe does not meet pierced cast profile',q.tolist()]);continue
      C,L=da;lugcast.append(min(C[-1],L[-1])-max(C[0],L[0]))
    for offset in[-3.52,.315,3.27]:
     q=fc.copy();q[0]+=offset;q[1 if back else 2]+=.983;g=line(lug,fit,q,2 if back else 1)
     if not g:errors.append([key,'fastener',q.tolist()]);continue
     L,F=g;fas.append(min(L[-1],F[-1])-max(L[0],F[0]))
    # Lower face of every wood member ends short of the sidewall; support travels through the attached shoe instead.
    wbound=float(wood.max(axis=(0,1))[0]*sx if sx>0 else wood.min(axis=(0,1))[0]*sx);endseats.append((788-13.5)-wbound)
 if errors:
  (r/f'proof/{tier}-pending-contact-failure.json').write_text(json.dumps({'errors':errors,'per_lug':tierlogs},indent=2)+'\n');raise ValueError(('Real support errors require geometry correction',tier,len(errors),errors[:3]))
 assert len(seats)==150 and len(backs)==90 and len(lugcast)==144 and len(fas)==48
 assert all(windows),('sealed geometry in an aperture/control',sum(windows),len(windows))
 assert -.55<min(seats)<=max(seats)<-.19,(tier,'seat bearing',lim(seats));assert -1.55<min(backs)<=max(backs)<-.08,(tier,'back bearing',lim(backs))
 assert min(lugcast)>6.0 and min(fas)>.10,(tier,'receiver metal',lim(lugcast),lim(fas))
 assert -.43<min(feet)<=max(feet)<-.36 and 6.98<min(endseats)<=max(endseats)<7.02
 return {'sources':pins,'individual_wood_seating':{'seat_positions':len(seats),'signed_mm':lim(seats),'back_positions':len(backs),'back_signed_mm':lim(backs),'offsetting_only_slat_5mm_leaves_min_air_mm':min(min(backs),min(seats))+5},'metal_lug_to_cast_volume':{'stations':len(lugcast),'overlap_mm':lim(lugcast)},'keeper_to_lug_contact':{'stations':len(fas),'overlap_mm':lim(fas)},'four_soles':{'actual_stations':len(feet),'floor_bottom_mm':0,'cast_to_sole_signed_mm':lim(feet)},'wood_end_to_cast_inner_plane_mm':lim(endseats),'two_actual_opening_plus_web_ray_controls':int(sum(windows)),'topology':'46 independently closed pieces but open cast through-holes; actual paired shell tested from all exports.'}
out={tier:V(tier)for tier in['Near','Far']};(r/'proof/blind-seat-and-cast-face-tests.json').write_text(json.dumps({'asset':'B-BENCH-003 original Silvo','passed':True,'source_only_not_gpu':True,'tiers':out},indent=2)+'\n');print('SILVO_SEATS',str(out)[:660])
