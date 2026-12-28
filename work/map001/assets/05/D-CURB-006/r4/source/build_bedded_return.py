"""D-CURB-006 R4 inspection candidate: new fitted pointing ONLY in existing three-sided
granite-repair joint. Measure surrounding face positions from true retained R3/R1 meshes before
choosing the narrow physical return. No stone, source textures, snap points or collision are replaced."""
from pathlib import Path
import argparse,hashlib,json,math
import numpy as np
class Scan:
 def __init__(self,p):
  vv=[];ff=[]
  for l in p.read_text().splitlines():
   q=l.split()
   if not q:continue
   if q[0]=='v':vv.append(list(map(float,q[1:])))
   elif q[0]=='f':ff.append([int(z.split('/')[0])-1 for z in q[1:]])
  tr=np.asarray(vv)[np.asarray(ff)];sel=np.min(-tr[:,:,2],axis=1)<1.912;sel&=np.max(-tr[:,:,2],axis=1)>1.756;self.tr=tr[sel]
 def hi(self,x,t):
  v=self.tr;x0=v[:,0,0];t0=-v[:,0,2];dx=v[:,1,0]-x0;dt=-v[:,1,2]-t0;ex=v[:,2,0]-x0;et=-v[:,2,2]-t0
  den=dx*et-dt*ex;keep=abs(den)>1e-15;u=np.zeros(len(v));w=u.copy();u[keep]=((x-x0[keep])*et[keep]-(t-t0[keep])*ex[keep])/den[keep];w[keep]=(dx[keep]*(t-t0[keep])-dt[keep]*(x-x0[keep]))/den[keep]
  s=keep&(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)
  if not np.any(s):raise ValueError((x,t,'no genuine stone hit'))
  return float(np.max(v[s,0,1]+u[s]*(v[s,1,1]-v[s,0,1])+w[s]*(v[s,2,1]-v[s,0,1])))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pt(x,y,t):return (round(float(x),8),round(float(y),8),round(-float(t),8))
class Sliver:
 def __init__(self,part):self.name=part;self.fs=[];self.ct=[]
 def qu(self,a,b,c,d,t):self.fs.extend([(a,b,c),(a,c,d)]);self.ct.extend([t,t])
 def skin(self,lo,hi):
  m,n=np.shape(lo)[:2]
  for j in range(m-1):
   for i in range(n-1):
    self.qu(hi[j][i],hi[j][i+1],hi[j+1][i+1],hi[j+1][i],'top')
    self.qu(lo[j][i],lo[j+1][i],lo[j+1][i+1],lo[j][i+1],'under')
  for j in range(m-1):
   self.qu(lo[j][0],hi[j][0],hi[j+1][0],lo[j+1][0],'front');self.qu(lo[j][-1],lo[j+1][-1],hi[j+1][-1],hi[j][-1],'back')
  for i in range(n-1):
   self.qu(lo[0][i],lo[0][i+1],hi[0][i+1],hi[0][i],'end-a');self.qu(lo[-1][i],hi[-1][i],hi[-1][i+1],lo[-1][i+1],'end-b')
 def checked(self):
  v=np.asarray(self.fs);vol=(v[:,0]*np.cross(v[:,1],v[:,2])).sum()/6
  if vol<0:self.fs=[(a,c,b)for a,b,c in self.fs];vol=-vol
  v=np.array(self.fs);verts,idx=np.unique(v.reshape(-1,3),axis=0,return_inverse=True);idx=idx.reshape(-1,3);pairs=np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]);keys,inv,ct=np.unique(np.sort(pairs,axis=1),axis=0,return_inverse=True,return_counts=True);balance=np.bincount(inv,weights=np.where(pairs[:,0]<pairs[:,1],1,-1));assert (ct==2).all()and (balance==0).all() and vol>0
  return {'name':self.name,'triangles':len(v),'closed':True,'volume_m3':float(vol)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--r1',type=Path,required=True);ap.add_argument('--r3',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True);r=Path(__file__).resolve().parents[1];ev=r/'evidence';ev.mkdir(exist_ok=True)
 reg=json.loads((a.r1/'evidence/actual-parametric-geometry.json').read_text())['dimensions'];TL,TR=reg['old_front_pocket_t_m'];xb=reg['old_back_x_m'];px=xb-.00135;ylo=reg['patch_bottom_m']+.000025
 evidence={'scope':'New additive, physically fitted mortared return for the previous deep-appearing repair sides. Actual old and insert sampled at each shoulder; true normal setback and narrow clearances, not a decal or light change. Decorative game geometry, not real-world material practice.','tiers':{},'source_origin':{}}
 for tier in ['Near','Far']:
  oldf=a.r3/'production'/f'OldWorkedGranite-{tier}.obj';insf=a.r1/'production'/f'CroppedDutchman-{tier}.obj'
  pins={'Near':('178da6823e86186d1a831be6836027e11a541fbfe597f6b40cf0bb472b2c55ef',None),'Far':('a23074ac7c19bb2976c10b03455a339b299386a4db0f749d3139d563a6ff0b34',None)}
  assert sha(oldf)==pins[tier][0];expected=json.loads((a.r1/'evidence/actual-parametric-geometry.json').read_text())[f'CroppedDutchman-{tier}']['sha256'];assert sha(insf)==expected
  old,ins=Scan(oldf),Scan(insf);evidence['source_origin'][tier]={'uncut_R3':sha(oldf),'original_R1_insert':sha(insf)}
  parts=[];meas=[]
  for side,c,sg in [('Entry',TL,1.),('Exit',TR,-1.)]:
   m=Sliver('SideReturn_'+side);parts.append(m);uvals=[0.,.24,.53,.76,1.]if tier=='Near'else[0.,.5,1.]
   xx=[.00105,.00165,.00245,.00350,.00465,.0064,.0083,.0106,.0132,.0161,.0193,.0228,.0262,.0300,.037,.048,.062,.075,.086,px-.00007]if tier=='Near'else[.00105,.0019,.0036,.0064,.0106,.0161,.0228,.030,.051,.073,px-.00007];lo=[];hi=[]
   def ycap(x):
    s1=old.hi(x,c-sg*.00012);s2=ins.hi(min(px-.00002,x),c+sg*.00195);return min(s1,s2)
   for u in uvals:
    t=c+sg*(.000065+u*(.0018-.000065-.00007));rr=[];gg=[]
    for k,x0 in enumerate(xx):
     x=x0+(.00013*math.sin(math.pi*u) if k==0 else 0.);srf=ycap(x);a0=ycap(x-.00005);a1=ycap(x+.00005);slope=(a1-a0)/.0001
     # Slight concave point, with a single worn exit return, intentionally oriented.
     gap=(.00092+.00023*math.sin(math.pi*u))*(1+.22*math.exp(-((x-.028)/.011)**2)if side=='Exit'else 1.)
     setback=min(.0035,gap*math.sqrt(1+slope*slope));top=srf-setback
     rr.append(pt(x,ylo,t));gg.append(pt(x,top,t));meas.append((side,k,u,srf,top,setback))
    lo.append(rr);hi.append(gg)
   if sg<0:lo.reverse();hi.reverse()
   m.skin(lo,hi)
  m=Sliver('BackReturn_OriginalSeat');parts.append(m);lo=[];hi=[]
  tn=37 if tier=='Near'else 12
  for t in np.linspace(TL+.00186,TR-.00186,tn):
   l=[];g=[]
   for u in ([0,.285,.60,1]if tier=='Near'else[0,.5,1]):
    x=px+.00006+u*(xb-.00010-px-.00006);srf=min(ins.hi(px-.00006,t),old.hi(xb+.00010,t))
    setback=.00105+.00018*math.sin(math.pi*u)+.00038*math.exp(-((t-(TR-.02))/.015)**2)
    l.append(pt(x,ylo,t));g.append(pt(x,srf-setback,t));meas.append(('Back',0,u,srf,srf-setback,setback))
   lo.append(l);hi.append(g)
  m.skin(lo,hi)
  stats=[m.checked()for m in parts];dst=a.out/f'PointedRepairReturns-{tier}.obj';db={};rows=[];fc=[];gr=[];ns=[]
  for m in parts:
   for vs,kind in zip(m.fs,m.ct):
    n=np.cross(np.subtract(vs[1],vs[0]),np.subtract(vs[2],vs[0]));ff=[]
    for v in vs:
     # Shared retained mortar uses world-triplanar, UV0 is independently valid.
     ax=int(np.argmax(np.abs(n)))
     uv=(v[0]/1.4,-v[2]/1.4)if ax==1 else(-v[2]/1.4,v[1]/1.4)if ax==0 else(v[0]/1.4,v[1]/1.4);k=(v,m.name,kind,ax)
     if k not in db:db[k]=len(rows);rows.append((v,uv));ns.append(np.zeros(3))
     idx=db[k];ns[idx]+=n;ff.append(idx)
    gr.append(m.name);fc.append(ff)
  with dst.open('w')as f:
   f.write('# Additional closed mortar returns only; old granite is linked separately. Original authored game geometry.\no RecessedPointingR4\n')
   for v,u in rows:f.write('v %.8f %.8f %.8f\n'%v)
   for v,u in rows:f.write('vt %.8f %.8f\n'%u)
   for n in ns:f.write('vn %.8f %.8f %.8f\n'%tuple(n/np.linalg.norm(n)))
   last=None
   for ids,g in zip(fc,gr):
    if last!=g:last=g;f.write('g '+g+'\n')
    f.write('f '+' '.join(f'{i+1}/{i+1}/{i+1}'for i in ids)+'\n')
  sec=[v[5]for v in meas];evidence['tiers'][tier]={'file':dst.name,'bytes':dst.stat().st_size,'sha256':sha(dst),'parts':stats,'tris':len(fc),'minimum_vertical_setback_mm':1000*min(sec),'maximum_vertical_setback_mm':1000*max(sec),'sampled_both_old_and_insert':len(meas),'side_clearance_t_mm':[.065,.07],'rear_clearance_x_mm':[.060,.100],'actual_side_and_back_limits_m':[TL,TR,px,xb]}
 (ev/'physical-pointing-source.json').write_text(json.dumps(evidence,indent=2)+'\n');print([(k,v['tris'],v['minimum_vertical_setback_mm'],v['maximum_vertical_setback_mm'])for k,v in evidence['tiers'].items()])
if __name__=='__main__':main()
