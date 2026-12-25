"""Original fixed contemporary produce-stall awning, stylised fictional business. Fully editable curved native source, Godot metres, +Z away from receiver; no actual structure, load or mounting guidance."""
from pathlib import Path
import math,json,hashlib
import numpy as np
from collections import defaultdict
base=Path(__file__).resolve().parents[1];out=base/'project/Map001/Props/B-AWNING-001/meshes';pi=math.pi
def norm(p):
 p=np.asarray(p,float);v=np.linalg.norm(p);assert v>1e-9;return p/v
class Solid:
 def __init__(s,name,role):s.name=name;s.role=role;s.v=[];s.f=[]
 def ring(s,pts):n=len(s.v);s.v+=np.asarray(pts,float).tolist();return list(range(n,len(s.v)))
 def tri(s,face):s.f.append(list(face))
 def quad(s,a,b,c,d):s.tri([a,b,c]);s.tri([a,c,d])
 def band(s,a,b):
  for i in range(len(a)):
   j=(i+1)%len(a);s.quad(a[i],a[j],b[j],b[i])
 def cap(s,r,ctr,rev):
  k=s.ring([ctr])[0]
  for i,a in enumerate(r):
   b=r[(i+1)%len(r)];s.tri([k,b,a]if rev else[k,a,b])
 def done(s):
  v=np.asarray(s.v);f=np.asarray(s.f);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
  if vol<0:f=f[:,::-1];vol=-vol
  k=np.unique(f);r=np.full(len(v),-1);r[k]=np.arange(len(k));s.v=v[k];s.f=r[f];assert vol>.001,(s.name,vol);return s
def cl(t):return max(0.,min(1.,float(t)))
def smooth(t):t=cl(t);return t*t*(3.-2.*t)
CX=[-1200.,-400.,400.,1200.];SLOPE=.335;R=13.2;T=1.8;FA=math.atan(SLOPE);E=1018.;Z0=68.;FY=504.-SLOPE*(E-Z0);CY=FY-R*math.cos(FA);CZ=E-R*math.sin(FA)
def slope_y(z):return 504.-SLOPE*(z-Z0)
def physical_sag(x,z):
 if z<=Z0 or z>=E:return 0.
 j=min(2,max(0,int(math.floor((x+1200.)/800.))));t=cl((x-CX[j])/800);s=cl((z-Z0)/(E-Z0));env=math.sin(pi*s)**1.22*math.sin(pi*t)**1.52
 # Actual gentle bowed fields, differing tension at the eaves, restrained diagonal return folds.
 return env*([24.2,18.6,26.7][j]+4.6*math.sin(2*pi*t+.50*j)*math.sin(pi*s)+3.3*math.sin(3.4*pi*t-1.4*pi*s+.8*j)*(1.13-s))
def ybase(x,z):return slope_y(z)-physical_sag(x,z)
def overlap_lift(x,j):
 if j==0:return 0.
 q=x-CX[j];return 2.24*(1-smooth((q-4.8)/14.6))
def hemrise(x):
 return .86*(1-smooth(abs(abs(x)-1195.5)/2.9))
def unroll(x,v,j,low=False):
 a=overlap_lift(x,j)+hemrise(x)-(T if low else 0.)
 if v<=1.:z=Z0+(E-Z0)*v;return [x,ybase(x,z)+a*math.cos(FA),z+a*math.sin(FA)]
 ang=FA+(v-1.);return [x,CY+(R+a)*math.cos(ang),CZ+(R+a)*math.sin(ang)]
def sheet(name,role,up,lo,xx,zz):
 s=Solid(name,role);u=np.asarray(up);l=np.asarray(lo);nx=len(xx);nz=len(zz);a=s.ring(u);b=s.ring(l)
 for i in range(nx-1):
  for j in range(nz-1):
   k=i*nz+j;v0=k+nz;w=v0+1;h=k+1;s.quad(a[k],a[v0],a[w],a[h]);s.quad(b[h],b[w],b[v0],b[k])
 e=[i*nz for i in range(nx)]+[(nx-1)*nz+j for j in range(1,nz)]+[i*nz+nz-1 for i in range(nx-2,-1,-1)]+[j for j in range(nz-2,0,-1)]
 for i,k in enumerate(e):h=e[(i+1)%len(e)];s.quad(a[h],a[k],b[k],b[h])
 return s.done()
def top(j,near):
 a=CX[j]-(7. if j else 0.);b=CX[j+1]+(6 if j<2 else 0);xs=set(np.round(np.linspace(a,b,21 if near else 12),4));xs.update(k for k in [a+1.8,a+4.5,a+8.,CX[j]+4.8,CX[j]+12,CX[j]+19.4,b-4.5,b-2.2]if a<k<b)
 xs=sorted(xs);vs=sorted(set(np.r_[np.linspace(0,1,13 if near else 8),.024,.968,1+np.linspace(FA,2.76,11 if near else 7)[1:]-FA]));up=[unroll(x,v,j)for x in xs for v in vs];lo=[unroll(x,v,j,True)for x in xs for v in vs];return sheet('canopy_'+['left','middle','right'][j]+'_lapped_woven_web','web',up,lo,xs,vs)
def valbase(x,t,j):
 a=CX[j]+(4.40 if j else 0.);b=CX[j+1]-(4.40 if j<2 else 0.);u=cl((x-a)/(b-a));dist=min(x-a,b-x);reach=math.sqrt(max(0,1-(cl(1.-dist/24.0))**2));base=32.+22.*(1.-reach)+5.9*math.cos(2*pi*u)+[0.,-2.1,2.5][j]
 Y=172.2+(base-172.2)*t;Z=(CZ+R-.6)+2.3*math.sin(pi*t)+t**1.85*(2.6+4.6*math.sin(1.4*pi*u+[.4,-.4,.62][j]))+2.2*math.sin(3.1*pi*u+.9*t)*.7*math.sin(pi*u)*t
 # Backed double turned hem with two compact fold crests rather than a razor bottom.
 Z+=1.43*smooth((t-.925)/.038)-.41*smooth((t-.985)/.013);return x,Y,Z
def valance(j,near):
 a=CX[j]+(4.40 if j else 0.);b=CX[j+1]-(4.4 if j<2 else 0.);xs=set(np.linspace(a,b,23 if near else 12));xs.update(a+k for k in [1.0,3.2,6.0,10,17.,24.]);xs.update(b-k for k in [1.,3.2,6.,10,17.,24.]);xs=sorted(xs);vs=[0,.03,.12,.35,.60,.78,.87,.925,.943,.963,.985,1.]if near else[0,.12,.45,.73,.925,.96,1.];up=[valbase(x,t,j) for x in xs for t in vs];lo=[[x,y,z-1.7] for x,y,z in up];return sheet('drop_'+['left','middle','right'][j]+'_bound_valance','drop',up,lo,xs,vs)
def tube(nm,role,path,r,seg=10,other=None):
 p=np.asarray(path,float);q=Solid(nm,role);rs=[];ts=[]
 for i,pt in enumerate(p):ts.append(norm(p[min(i+1,len(p)-1)]-p[max(i-1,0)]))
 d=ts[0];ref=np.array([0.,1.,0.])if abs(d[1])<.88 else np.array([1.,0.,0.]);prior=norm(ref-d*(ref@d))
 for i,(c,t)in enumerate(zip(p,ts)):
  if nm.startswith('running_lock_thread_'):prior=np.array([1.,0.,0.])
  u=norm(prior-t*(t@prior));w=norm(np.cross(t,u));prior=u;rad=float(r[i]if hasattr(r,'__len__')else r);rv=rad if other is None else float(other[i]if hasattr(other,'__len__')else other);rs.append(q.ring([c+u*rad*math.cos(2*pi*k/seg)+w*rv*math.sin(2*pi*k/seg)for k in range(seg)]))
 for a,b in zip(rs,rs[1:]):q.band(a,b)
 q.cap(rs[0],p[0],True);q.cap(rs[-1],p[-1],False);return q.done()
def prism_x(nm,role,xs,profiles):
 # Common convex/chamfered YZ sectional sweeps; real thickness and end faces.
 q=Solid(nm,role);rings=[]
 for x,pr in zip(xs,profiles):rings.append(q.ring([[x,y,z]for y,z in pr]));
 for a,b in zip(rings,rings[1:]):q.band(a,b)
 for ring,x,p,rev in [(rings[0],xs[0],profiles[0],True),(rings[-1],xs[-1],profiles[-1],False)]:q.cap(ring,[x,*np.mean(p,axis=0)],rev)
 return q.done()
def rect(y0,y1,z0,z1,r):
 return [(y0,z0+r),(y0+r,z0),(y1-r,z0),(y1,z0+r),(y1,z1-r),(y1-r,z1),(y0+r,z1),(y0,z1-r)]
def yzextr(nm,role,a,b,prof,bev=.9):
 p=np.asarray(prof);centre=p.mean(0);dirs=p-centre;n=np.linalg.norm(dirs,axis=1);pi=p-dirs/np.maximum(n[:,None],1)*bev;return prism_x(nm,role,[a,a+bev,b-bev,b],[pi,p,p,pi]);
def beam(nm,role,p0,p1,w,h):
 p0=np.asarray(p0);p1=np.asarray(p1);d=norm(p1-p0);lat=np.array([1.,0.,0.]);up=norm(np.cross(d,lat));r=min(w,h)*.16;profile=rect(-w/2,w/2,-h/2,h/2,r);q=Solid(nm,role);rings=[]
 for dist,dr in [(0,.80),(.95,0),(np.linalg.norm(p1-p0)-.95,0),(np.linalg.norm(p1-p0),.80)]:
  c=p0+d*dist;pts=[c+lat*(x-np.sign(x)*dr)+up*(y-np.sign(y)*dr) for x,y in profile];rings.append(q.ring(pts))
 for a,b in zip(rings,rings[1:]):q.band(a,b)
 q.cap(rings[0],p0,True);q.cap(rings[-1],p1,False);return q.done()
def body(near):
 parts=[top(j,near)for j in range(3)]+[valance(j,near)for j in range(3)];n=18 if near else 12
 parts.append(tube('leading_painted_round_nose_behind_cloth','coat',[[-1209,CY,CZ],[-1206,CY,CZ],[1206,CY,CZ],[1209,CY,CZ]],[10.7,11.4,11.4,10.7],n))
 parts.append(yzextr('rear_headrail_with_capped_return','coat',-1207.,1207.,rect(478.,506.,35.,78.,4.),1.5))
 for j,x in enumerate([-1167.,-400.,400.,1167.]):
  tag='rib_%s_'%('ABCD'[j]);parts.append(yzextr(tag+'wall_receiver_pad','alloy',x-31.,x+31.,rect(93.,489.,0.,17.,2.4),1.75))
  parts.append(beam(tag+'under_cloth_long_member','coat',[x,483.,14.6],[x,CY-4.6,CZ-7.],29.,18.6));parts.append(beam(tag+'open_diagonal_return','coat',[x,128.,15.4],[x,257.,752.],18.8,15.2));parts.append(beam(tag+'rear_raised_stand','coat',[x,478.,11.8],[x,491.,58.5],32.,23.))
  # Simple decorative heads, no threads, real-world fastening or engineering functionality.
  for k,y in enumerate([111.5,471.5]):parts.append(tube(tag+'decorative_pad_head_'+str(k+1),'alloy',[[x,y,15.7],[x,y,18.65],[x,y,19.9]],[6.8,6.8,5.8],10 if near else 7))
 for j,x in enumerate([-1207.,1207.]):
  si=-1. if j==0 else 1.;parts.append(tube('nose_end_'+str(j+1)+'_cuffed_cap','alloy',[[x-si*1.8,CY,CZ],[x+si*2.1,CY,CZ],[x+si*4.1,CY,CZ]],[12.0,12.0,10.4],n))
 # Continuous substantial 3D seam welts on upper thirds; the real lapped fabric edge is separate.
 for j in [1,2]:
  x=CX[j]-2.25;pts=[]
  for v in np.r_[np.linspace(0,1,19 if near else 10),1+np.linspace(FA,2.63,8 if near else 4)[1:]-FA]:
   a=np.asarray(unroll(x,v,j));dy=FA if v<=1 else FA+v-1;pts.append(a+np.array([0,.63*math.cos(dy),.63*math.sin(dy)]))
  parts.append(tube('recessed_seam_piping_'+str(j),'binding',pts,1.58,8 if near else 6))
  if near:
   # This is an actual continuous single thread, not an image-space ladder. It emerges on
   # the upper lap for each long stitch and passes back through the hidden underlying web.
   # Each 0.82mm shoulder is subpixel after the authored far cutover and is removed at LOD1.
   pts=[];n=96;z0=78.0;pitch=(996.0-z0)/n;xx=CX[j]+2.45
   for h in range(n):
    for tt,depth in [(0,-3.63),(.15,.32),(.62,.38),(.80,-3.54)]:
     z=z0+(h+tt)*pitch;v=(z-Z0)/(E-Z0);pose=np.asarray(unroll(xx,v,j));pose=pose+np.array([.12*math.sin(h*.61+tt),math.cos(FA)*depth,math.sin(FA)*depth]);pts.append(pose)
   parts.append(tube('running_lock_thread_'+str(j),'binding',pts,.405,4))
 return parts
def coords(v,n,p):
 x,y,z=v;ax=np.argmax(abs(n));j=1 if 'middle'in p.name else 2 if 'right'in p.name else 0;role=p.role
 if role=='web':
  lo=CX[j]-(7. if j else 0.);hi=CX[j+1]+(6. if j<2 else 0.);xp=(x-lo)/(hi-lo)
  if ax==0:return (.014+.606*cl((z-60)/980.),.019+.962*cl((y-147)/365.))
  if z<74 and abs(n[2])>.72:return (.014+.606*cl(xp),.019+.962*cl((y-497)/17.))
  theta=math.atan2(z-CZ,y-CY);ln=(E-Z0)+R*(theta-FA) if z>CZ+2. and y<FY+3.2 and theta>FA-.015 else z-Z0
  return (.014+.606*cl(xp),.019+.962*cl((ln+2.2)/988.5))
 if role=='drop':
  lo=CX[j]+(4.4 if j else 0.);hi=CX[j+1]-(4.4 if j<2 else 0.);u=cl((x-lo)/(hi-lo));drop=valbase(x,1,j)[1];t=cl((172.2-y)/(172.2-drop));a=[.636,.730,.824][j]
  if ax==1:t=cl((z-(CZ+R-6))/23.0)
  if ax==0:u=cl((z-(CZ+R-6))/23.0)
  return (a+.084*t,.018+.962*u)
 a=.923 if role=='coat' else .948 if role=='alloy' else .975
 c=(x+1222.)/2444 if ax!=0 else (z+6)/1050.;d=(z+6)/1050 if ax==1 else (y-15.)/510.
 return a+.017*cl(c),.018+.963*cl(d)
def save(near):
 parts=body(near);vs=[];ts=[];ns=[];ti={};ni={};gr=[];metrics={};bad=0
 def idx(d,ls,v):
  v=tuple(np.round(v,8));
  if v not in d:d[v]=len(ls)+1;ls.append(v)
  return d[v]
 for p in parts:
  v=p.v;f=p.f;offs=len(vs)+1;vs+=v.tolist();raw=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ls=np.linalg.norm(raw,axis=1);assert ls.min()>1.2e-6,(p.name,ls.min());n=raw/ls[:,None];aj=defaultdict(list)
  for i,face in enumerate(f):
   for k,h in enumerate(face):aj[h].append((i,math.acos(np.clip(norm(v[face[k-1]]-v[h])@norm(v[face[(k+1)%3]]-v[h]),-1,1))))
  rr=[]
  for i,face in enumerate(f):
   u=np.array([coords(v[h],n[i],p)for h in face]);a,b=u[1]-u[0],u[2]-u[0]
   if abs(a[0]*b[1]-a[1]*b[0])<.00000000002:
    # Reproject only thin end/perimeter areas, at their own original material swatch and
    # genuine physical face directions (never a collapsed cap UV or unrelated material).
    q=v[face].mean(0);n0=n[i];aa=norm(v[face[1]]-v[face[0]]);bb=norm(np.cross(n0,aa));d=np.c_[(v[face]-q)@aa,(v[face]-q)@bb];mm=np.max(abs(d));s=min(.00032,.003/max(mm,.01));u=u.mean(0)+d*s;bad+=1
   cs=[]
   for k,h in enumerate(face):
    N=norm(sum(n[j]*w for j,w in aj[h]if n[j]@n[i]>.73));cs.append([h+offs,idx(ti,ts,u[k]),idx(ni,ns,N)])
   rr.append(cs)
  gr.append((p.name,rr));metrics[p.name]={'triangles':len(f),'role':p.role,'bounds_mm':[v.min(0).round(5).tolist(),v.max(0).round(5).tolist()]}
 tier='Near'if near else'Far';path=out/('SM_Tallo_Market_Canopy_'+tier+'.obj')
 with path.open('w',newline='\n') as fp:
  fp.write('# Original fictional Tallo market canopy, compiled from editable geometry. Metres, Y up, +Z outward.\no Tallo_Cloth_Canopy_'+tier+'\n')
  for v in np.asarray(vs)*.001:fp.write('v %.8f %.8f %.8f\n'%tuple(v))
  for uv in ts:fp.write('vt %.8f %.8f\n'%uv)
  for nn in ns:fp.write('vn %.7f %.7f %.7f\n'%nn)
  for g,fs in gr:
   fp.write('# part '+g+'\n');
   for c in fs:fp.write('f '+' '.join('%d/%d/%d'%tuple(q) for q in c)+'\n')
 return {'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'tris':sum(len(t)for k,t in gr),'perimeter_face_uv_projections':bad,'parts':metrics,'bounds_mm':[np.min(vs,axis=0).tolist(),np.max(vs,axis=0).tolist()]}
if __name__=='__main__':
 result={s:save(k)for s,k in [('Near',True),('Far',False)]};(base/'proof/geometry.json').write_text(json.dumps(result,indent=2)+'\n');print({k:(v['tris'],len(v['parts']),v['bytes'],v['bounds_mm']) for k,v in result.items()})
