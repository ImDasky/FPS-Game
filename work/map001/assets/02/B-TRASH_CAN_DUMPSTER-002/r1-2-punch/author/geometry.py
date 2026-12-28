"""Fenwick: original decorative municipal litter receptacle for Map001.
Parametric, open and fully editable. Units below millimetres, exported OBJ is Y-up metres.
One continuous perforated formed upper wrap (not a cutout texture), genuinely open mouth
and separate removable vessel with physically closed low floor. Reversible private game art."""
import math,json,hashlib
from pathlib import Path
import numpy as np
from collections import defaultdict
T=math.tau;R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-002'
class Part:
 def __init__(self,name,role):self.name=name;self.role=role;self.v=[];self.f=[];self.weld={}
 def at(self,p,weld=True):
  key=tuple(round(float(x),7)for x in p)
  if weld and key in self.weld:return self.weld[key]
  n=len(self.v);self.v.append(key);self.weld[key]=n;return n
 def tri(self,a,b,c):
  if a!=b and a!=c and b!=c:self.f.append([a,b,c])
 def bridge(self,l,q,close=True):
  if len(l)==1:
   for i in range(len(q)):self.tri(l[0],q[i],q[(i+1)%len(q)])
  elif len(q)==1:
   for i in range(len(l)):self.tri(l[i],q[0],l[(i+1)%len(l)])
  else:
   assert len(l)==len(q)
   for i in range(len(l)if close else len(l)-1):
    j=(i+1)%len(l);self.tri(l[i],q[i],q[j]);self.tri(l[i],q[j],l[j])
 def inspect(self):
  v=np.array(self.v)/1000;f=np.array(self.f);used=np.unique(f); v=v[used]; f=np.searchsorted(used,f);vv=v[f]
  cp=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);length=np.linalg.norm(cp,axis=1)
  assert np.min(length)>1e-14,(self.name,np.min(length))
  t=(vv[:,0]*np.cross(vv[:,1],vv[:,2])).sum()/6
  if t<0:f=f[:,[0,2,1]];cp=-cp;t=-t
  edges=defaultdict(list)
  for a,b,c in f:
   for i,j in ((a,b),(b,c),(c,a)):edges[tuple(sorted((int(i),int(j))))].append(i>j)
  bad=[k for k,x in edges.items()if len(x)!=2 or x[0]==x[1]]
  assert not bad,(self.name,len(bad),bad[:6]);assert t>1e-10
  return v,f,cp/length[:,None],dict(name=self.name,material=self.role,triangles=len(f),vertices=len(v),edges=len(edges),euler=len(v)-len(edges)+len(f),volume_m3=t,aabb_m=[v.min(0).tolist(),v.max(0).tolist()])
def pt(t,r,y):return (math.sin(t)*r,y,math.cos(t)*r)
def decimate_profile(q,tol):
 # RDP in actual radius/elevation/flute-depth space (millimetres); retain every terminal, real local return and material seam.
 a=np.array([[x[0],x[1],x[2] if len(x)>2 else 0] for x in q]);keep={0,len(q)-1};todo=[(0,len(q)-1)]
 while todo:
  i,j=todo.pop()
  if j<=i+1:continue
  v=a[j]-a[i];w=a[i+1:j]-a[i];r=(w@v)/max(float(v@v),1e-12);err=np.linalg.norm(w-np.clip(r,0,1)[:,None]*v,axis=1);k=int(err.argmax())
  if err[k]>tol:keep.add(i+1+k);todo.extend([(i,i+1+k),(i+1+k,j)])
 return [q[i] for i in sorted(keep)]
def spin(name,role,profile,n,amp=None):
 p=Part(name,role);rows=[]
 if FAR:profile=decimate_profile(profile,.72)
 for r,y,*a in profile:
  if r==0:rows.append([p.at((0,y,0))])
  else:
   vv=[]
   for i in range(n):
    t=i*T/n;rr=r+(amp(t,y)*a[0] if amp and a else 0.);vv.append(p.at(pt(t,rr,y)))
   rows.append(vv)
 for u,v in zip(rows,rows[1:]):p.bridge(u,v)
 if not(len(rows[0])==1 and len(rows[-1])==1):p.bridge(rows[-1],rows[0])
 return p
def rbox(x,y,hx,hy,r):
 a=abs(x)-hx+r; b=abs(y)-hy+r
 return math.hypot(max(a,0),max(b,0))+min(max(a,b),0)-r
def rayround(x,y,rx,ry,r):
 l,h=0.,math.hypot(rx,ry)+.1
 for _ in range(28):
  t=(l+h)*.5
  if rbox(x*t,y*t,rx,ry,r)<0:l=t
  else:h=t
 return .5*(l+h)
N=18;RAD=222.8;BOT=637.;TOP=767.
def pierced(far):
 p=Part('Single_rolled_18_punched_aperture_mantle','enamel');pitch=T*RAD/N;hx=pitch/2;hy=(TOP-BOT)/2;per=4 if far else 8
 # All bevel stages use the SAME quarter-circle angle rather than the angle from
 # a point at the center of the long capsule; this is what keeps the short cap curved.
 # Guides on cell diagonals produce the four rectangular manufacturing corners;
 # corresponding border positions weld exactly to their neighbours.
 def profile(ref,ofs):
  if ref[0]=='arc':
   a,cx,cy=ref[1:];return cx+(10.+ofs)*math.cos(a),cy+(10.+ofs)*math.sin(a)
  a=ref[1];u=math.cos(a);v=math.sin(a);q=rayround(u,v,11.2+ofs,43.5+ofs,10.+ofs);return u*q,v*q
 guides={}
 def add(ref):
  x,y=profile(ref,0.);a=round(math.atan2(y,x)%T,10);guides[a]=ref
 for corner,(cx,cy) in enumerate([(1.2,33.5),(-1.2,33.5),(-1.2,-33.5),(1.2,-33.5)]):
  for j in range(per+1):add(('arc',(corner+j/per)*math.pi/2,cx,cy))
 for x in [-hx,hx]:
  for y in [-hy,hy]:add(('guide',math.atan2(y,x)%T))
 for i in range(4):add(('guide',i*math.pi/2))
 guides=[v for k,v in sorted(guides.items())]
 for cell in range(N):
  mid=cell*T/N
  def pos(x,y,r):return p.at(pt(mid+x/RAD,r,702.+y))
  ou=[];bk=[];rows=[[] for i in range(5)];oc=[]
  for ref in guides:
   x,y=profile(ref,0.);scale=min(hx/max(abs(x),1e-10),hy/max(abs(y),1e-10));xo,yo=x*scale,y*scale;oc.append((xo,yo));ou.append(pos(xo,yo,RAD));bk.append(pos(xo,yo,RAD-2.4))
   for row,(r,ofs)in zip(rows,[(RAD,.72),(RAD-.23,.20),(RAD-.71,0.),(RAD-1.9,0.),(RAD-2.4,0. if far else .48)]):
    x,y=profile(ref,ofs);row.append(pos(x+.095*y,y,r))
  used=([ou,rows[0],rows[-1],bk] if far else [ou]+rows+[bk])
  for l,q in zip(used,used[1:]):p.bridge(l,q)
  for i,(x,y)in enumerate(oc):
   j=(i+1)%len(oc);x2,y2=oc[j]
   if abs(abs(y)-hy)<1e-7 and abs(y-y2)<1e-7:
    p.tri(ou[j],bk[j],bk[i]);p.tri(ou[j],bk[i],ou[i])
 return p
def panel_at(t,y):
 return float(np.interp(y,[435.,451.,461.,469.,477.,541.,562.],[219.9,220.8,221.1,221.4,221.7,221.9,222.]))
def badge():
 # Curved badge skins sampled across the entire face. An n-gon fan across the
 # cylindrical front would leave the white inlay floating near its edges.
 def tile(name,role,xs,ys,rad,offs,dy=0,dx=0):
  p=Part(name,role);d=2 if FAR else 4
  xx=sorted(set([float(v) for v in np.linspace(-xs+rad,xs-rad,max(2,math.ceil((xs-rad)*2/(9. if FAR else 5.))))]+
   [s*(xs-rad+rad*math.cos(i*math.pi/(2*d)))for s in [-1,1]for i in range(d+1)]))
  xx=[v for i,v in enumerate(xx)if i==0 or v-xx[i-1]>1e-5]
  xy=[(x,ys-rad+math.sqrt(max(0.,rad**2-max(0.,abs(x)-xs+rad)**2))) for x in xx]
  def pp(x,y,k):
   yy=487+dy+y;tt=(dx+x)/221.7;return p.at(pt(tt,panel_at(tt,yy)+k,yy))
  rings=[]
  for n,(sc,ss)in enumerate([(.98,offs-.35),(1.,offs),(1.,offs+.67),(.98,offs+.98)]):
   a=[pp(x*sc,y*sc,ss) for x,y in xy];b=[pp(x*sc,-y*sc,ss) for x,y in xy];rings.append(a+b[::-1])
   if n in (0,3):
    for j in range(len(a)-1):
     q=[a[j],a[j+1],b[j+1],b[j]]
     if n==3:q=q[::-1]
     p.tri(*q[:3]);p.tri(q[0],q[2],q[3])
  for l,q in zip(rings,rings[1:]):p.bridge(l,q)
  return p
 return [tile('Enamel_identity_backing','zinc',35.,39.,5.,.25),
         tile('Smalt_identity_inlay','enamel',33.2,37.2,3.8,1.55),
         tile('Original_civic_disposal_mark_lid','mark',15.5,1.35,1.1,2.65,9.0),
         tile('Original_civic_disposal_mark_base','mark',9,1.15,.95,2.65,-18.2),
         tile('Original_civic_disposal_mark_left','mark',1.25,10.7,.95,2.65,-6.4,-10.8),
         tile('Original_civic_disposal_mark_right','mark',1.25,10.7,.95,2.65,-6.4,10.8),
         tile('Original_civic_glass_and_paper_mark','mark',4.4,3.55,1.2,2.65,18.,3.)]
def made(far):
 global FAR;FAR=far
 n=56 if far else 154 # radial resolution for 14 actual cast flutes
 p=[];p.append(spin('Recessed_foot_shoe_open_underside','rubber',[(152,0),(192,0),(193.2,1.3),(193.5,5.4),(192,9),(188,10),(151,10),(150,7),(150,1)],32 if far else 80))
 def flute(t,y):
  w=((1+math.cos(14*t-.11))/2)**1.7
  angs=abs((t+math.pi)%math.tau-math.pi);land=np.clip((angs-.18)/.07,0.,1.) if 435.<=y<=477. else 1.
  return -w*land
 sections=[(151.5,9),(192.,9),(197,10),(201,14),(204,20),(205.3,32),(205.6,39),(208,43),(208.5,47),(208,51),(206.7,53),
 (209,65,0.),(210,87,1.7),(211,103,4.8),(212.3,134,6.85),(219.9,435,6.85),(220.8,451,5.8),(221.1,461,2.7),(221.4,469,0.5),(221.7,477,0),(221.9,541,0),(222,562),(223,581),(224.2,602),(224.4,618),(224.2,629.5),(223.7,633.1),(222.9,635.8),(222.6,637),(219,637),(218.8,639),(213,639),(212.5,636),(208,632),(207,625),(196,84),(184,65),(152,48)]
 if far:sections=[v for i,v in enumerate(sections)if i not in [2,5,6,9,11,12,18,19,23,26,28,37]]
 p.append(spin('Single_tapered_fluted_mineral_cast_with_seated_crown','stone',sections,n,flute))
 p.append(pierced(far))
 p.append(spin('Receiver_liner_pressed_base_closed_and_stiffened','liner',[(0,74),(48,74),(53,72),(62,72),(67,75),(146,75),(153,78),(158,85),(159,93),(169,287),(171.3,291),(172,294),(171.9,299),(171,302),(170,304),(181.8,556),(183.3,559),(184,561),(184.1,566),(183.6,569),(182.5,572),(190.2,729),(191.7,735),(196,736.5),(198.8,740.1),(199,743.1),(197.2,746.7),(194,748),(191.2,747.5),(190.9,745.8),(194.2,746),(196.3,744.2),(197.2,741.4),(195.4,739.2),(190.4,737.5),(188.6,734.5),(157.4,95),(155.4,87.5),(151.8,81.6),(145,77),(65.5,77),(60.4,74.2),(54,74.2),(49.4,76.5),(0,76.5)],36 if far else 72))
 p.append(spin('Rolled_crown_with_separate_returned_throat','zinc',[(219.8,764.9),(220.45,767),(222.85,767),(226.8,768.9),(229.6,773.2),(230.25,777.4),(229.4,781.2),(226.9,784.6),(223.5,786.3),(219.2,786.65),(211.1,785.9),(188.6,780.8),(163.2,771.3),(154.2,766.8),(151.1,763.3),(150.2,759),(150.2,747.8),(149.8,744.5),(150.9,741.6),(153.2,740.8),(155.8,741.5),(157.1,744.2),(156.5,746.1),(155.2,745.1),(154,743.1),(152.9,744.),(152.7,747.5),(152.7,758.6),(154.3,762.8),(164.3,768.4),(189.8,778.1),(211.8,783.2),(220,783.9),(224.5,783.2),(226.8,780.9),(227.6,777.6),(226.9,775.),(225.1,772.2),(221.7,770.2),(218.65,769.4),(217.5,766.4),(217.5,764.9)],48 if far else 112))
 p+=badge()
 return p
def output(lv,parts):
 out=A/'meshes';out.mkdir(parents=True,exist_ok=True);recs=[];files={};counts={}
 for role in sorted(set(m.role for m in parts)):
  V=[];ns={};ts={};F=[];glen=0
  for p in [m for m in parts if m.role==role]:
   vv,ff,nn,rec=p.inspect(); recs.append(rec);off=len(V);V+=vv.tolist();adj=defaultdict(list)
   for j,tri in enumerate(ff):
    for k in tri:adj[k].append(j)
   F.append('# component '+p.name);glen+=len(ff)
   for face,normal in zip(ff,nn):
    Pts=vv[face];theta=np.arctan2(Pts[:,0],Pts[:,2]);theta=np.unwrap(theta)
    # Use metric cylindrical coordinates for walls, planar metric maps only on flat top/bottom. Use face unwrap across seam; no mirrored cast texture.
    horizontal=abs(normal[1])>.74;src=[]
    for i,idx in enumerate(face):
     pos=vv[idx];cand=nn[adj[idx]];N=cand[(cand@normal)>.78].sum(0);N/=np.linalg.norm(N);ni=ns.setdefault(tuple(np.round(N,7)),len(ns)+1)
     if role=='stone':
      uv=(pos[0]/.57,pos[2]/.57) if horizontal else (theta[i]*2/T,pos[1]*2/(T*.222))
     elif role=='zinc':
      # Curved rim is lathe finished: U follows the spun direction, V follows the radial/height section.
      uv=(theta[i]*9.0/T, (math.hypot(pos[0],pos[2])+.52*pos[1])/.16) if 'crown' in p.name else (pos[0]/.16,pos[1]/.16)
     elif role=='mark' or 'identity' in p.name:uv=(pos[0]*8.,pos[1]*8.)
     else:uv=(pos[0]/.2,pos[2]/.2)if horizontal else(theta[i]*7.0/T,pos[1]*7/(T*.222))
     src.append((off+idx+1,uv,ni))
    uv=np.array([v[1]for v in src]);ab,ac=uv[1]-uv[0],uv[2]-uv[0]
    if abs(ab[0]*ac[1]-ab[1]*ac[0])<1.e-10:
     dom=int(np.argmax(abs(normal)));axes={0:(2,1),1:(0,2),2:(0,1)}[dom];uv=Pts[:,axes]*6
    ab,ac=uv[1]-uv[0],uv[2]-uv[0];assert abs(ab[0]*ac[1]-ab[1]*ac[0])>1e-12
    F.append('f '+' '.join('%d/%d/%d'%(item[0],ts.setdefault(tuple(np.round(q,8)),len(ts)+1),item[2]) for item,q in zip(src,uv)))
  q=out/('SM_Fenwick_'+role+'_'+lv+'.obj');data=('# Fenwick original editable mesh in metres, Y up. Finish '+role+'\n'+'\n'.join(['v %.7f %.7f %.7f'%tuple(x)for x in V]+['vt %.7f %.7f'%k for k in ts]+['vn %.7f %.7f %.7f'%k for k in ns]+F)+'\n').encode();q.write_bytes(data);files[q.name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()); counts[role]=glen
 return dict(tier=lv,parts=recs,triangles=sum(counts.values()),role_counts=counts,files=files)
if __name__=='__main__':
 (R/'proof').mkdir(exist_ok=True);obj={}
 for far in [False,True]:
  lv='Far'if far else'Near';obj[lv]=output(lv,made(far))
 (R/'proof/geometry.json').write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
 print([(s,obj[s]['triangles'],len(obj[s]['parts']))for s in obj])
