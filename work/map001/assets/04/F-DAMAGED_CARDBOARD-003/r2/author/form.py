"""Mallow: original flattened produce-crate end. A physical kidney handle, two turned side ears, scored double return and a local face-liner peel. +Y is up, metres."""
from pathlib import Path
import numpy as np,math,json,hashlib,collections,sys
P=Path(__file__).resolve().parents[1];OUT=P/'production/meshes';OUT.mkdir(exist_ok=True);FLAT='--unfolded' in sys.argv
if FLAT:OUT=P/'proof/unfolded-control';OUT.mkdir(exist_ok=True)
W=.194;RR=.00157;RS=W+math.pi*RR;END=.226;pitch=.0063;dx=.000023;grain=json.loads((P/'author/captured/Mallow_torn_edge.json').read_text());rx=np.array(grain['samples_x_m']);ry=np.array(grain['delta_m']);norm=lambda v:v/max(np.linalg.norm(v),1e-12)
def lap(s):
 if FLAT:return s-.109,0.
 if s<W:return s-.109,0.
 if s<RS:
  a=(s-W)/RR;return W-.109+RR*math.sin(a),RR*(1-math.cos(a))
 return W-.109-(s-RS),2*RR
def base(x,s):
 z,h=lap(s); # Side ears turn up on the edges of an otherwise broadly seated flattened panel.
 le=max(0,-x-.164);re=max(0,x-.174);b=(min(s,.194)-.070)/.150
 turnL=.58+.16*b;turnR=.29+.11*min(1,max(0,b));side=math.sin(turnL)*le+math.sin(turnR)*re if not FLAT else 0
 xx=x+(1-math.cos(turnL))*le-(1-math.cos(turnR))*re if not FLAT else x
 lift=(.0028*max(0,(x-.097)/.099)**1.5*(max(0,(.070-s)/.070)**1.5)+.0023*max(0,(.038-s)/.038)**2*max(0,(-x-.070)/.125)) if not FLAT else 0
 return np.array([xx,h+side+lift,z])
def bframe(x,s):
 p=base(x,s);xx=(base(x+dx,s)-base(x-dx,s))/(2*dx);ss=(base(x,s+dx)-base(x,s-dx))/(2*dx);return p,norm(np.cross(ss,xx))
def estock(x,s):
 # A pressed return cannot keep original caliper through a 180-degree fold.
 press=.00145*math.exp(-((s-(W+RR*math.pi/2))/.0056)**4)
 return .00274-press
def left(s):return np.interp(s,[0,.015,.035,.065,.090,.128,.154,.178,.194,.207,.226],[-.192,-.203,-.205,-.205,-.202,-.199,-.199,-.195,-.194,-.184,-.176])
def right(s):return np.interp(s,[0,.023,.048,.090,.120,.157,.177,.191,.208,.226],[.185,.195,.204,.203,.200,.198,.200,.19,.176,.164])
def bcut(x):
 return float(np.interp(x,[-.205,-.185,-.16,-.140,-.113,-.089,-.065,-.05,.045,.15,.207],[.014,.008,.017,.0175,.021,.006,.0008,0,0,.003,.012]))
def peel(x):
 y=float(np.interp(x,[-.185,-.178,-.16,-.144,-.130,-.115,-.104,-.085,-.068,-.061],[0,0,.007,.005,.012,.016,.010,.009,.004,0],left=0,right=0))
 res=np.interp(x+.166,rx,ry,left=0,right=0);# One shortened tongue and two unequal losses expose different lengths of the same real fluted stock.
 y+=.0039*math.exp(-((x+.1282)/.0062)**4)-.0023*math.exp(-((x+.1422)/.0033)**2)+.0021*math.exp(-((x+.1101)/.0042)**2)
 return max(0.,y+res)
def convert(x,s,role):
 # UVs follow the developed blank; only the intended exposed face skin leans back from its own torn end.
 origX=x
 if x<-.152:x=left(s)+(x+.205)/.053*(-.152-left(s))
 if x>.145:x=.145+(x-.145)/.060*(right(s)-.145)
 q=bcut(x)+(peel(x) if role=='Face' else 0.)
 if s<.044:s=q+s/.044*(.044-q)
 if s>.212:
  taper=np.interp(x,[-.205,-.15,.090,.170,.205],[.008,0,0,.0015,.006]);s-=taper*np.clip((s-.212)/.014,0,1)
 return float(x),float(s)
def uv(x,s,role):
 yy=.028+.895*(s+.001)/.231;u=.025+.943*(x+.207)/.414;return (u,1-yy)
def handle(theta,factor=1):
 # Slightly asymmetric kidney: rounded ends and a lifted shallow finger ledge, not an oval alpha card.
 co,si=math.cos(theta),math.sin(theta);span=.0474+(.0014*co)
 return (.019+factor*span*co,.132+factor*(.0148*si-.0030*max(0,si)*(1-co*co)**1.8+.0017*co))
def gridbody(tier):
 near=tier=='Near';X=sorted(set([-.205,-.180,-.164,-.152,-.137,-.113,-.089,-.060,-.039,-.010,.019,.048,.077,.105,.145,.174,.189,.205]+ ([-.196,-.173,-.158,-.148,-.133,-.125,-.118,-.105,-.098,-.080,-.075,-.066,-.050,-.026,.002,.035,.060,.092,.126,.157,.169,.178,.199]if near else[])));S=sorted(set([0.,.011,.023,.039,.044,.065,.088,.106,.119,.132,.145,.158,.175,.187,W-.003,W]+[W+(RS-W)*i/(9 if near else 5)for i in range(1,(9 if near else 5)+1)]+[.201,.205,.213,.226]+([.004,.016,.030,.052,.077,.098,.16,.182,.19,.219]if near else[])))
 if not near:
  X=[-.205,-.180,-.164,-.145,-.117,-.095,-.066,-.039,.019,.077,.127,.174,.192,.205]
  S=[0,.025,.044,.088,.106,.132,.158,.178,.182,.186,.1887,.191,W]+[W+(RS-W)*i/4 for i in range(1,5)]+[.205,.2094,.213,END]
 coords=[];memo={};F=[]
 def point(x,s):
  key=(round(x,9),round(s,9))
  if key not in memo:memo[key]=len(coords);coords.append([x,s])
  return memo[key]
 for x,nx in zip(X,X[1:]):
  for s,ns in zip(S,S[1:]):
   if x>=-.039-1e-8 and nx<=.077+1e-8 and s>=.106-1e-8 and ns<=.158+1e-8:continue
   a,b,c,d=[point(k,t)for k,t in [(x,s),(x,ns),(nx,ns),(nx,s)]]
   if near and s==0 and x<-.085 and nx>-.170:
    sub=[point(q,0)for q in [-.166+i*.00077 for i in range(89)]if x+1e-7<q<nx-1e-7]
    low=[a,*sub,d]
    for aa,bb in zip(low,low[1:]):F.append((aa,b,bb))
    F.append((d,b,c))
   else:F.extend([(a,b,c),(a,c,d)])
 xs=[a for a in X if -.039-1e-9<=a<=.077+1e-9];ss=[a for a in S if .106-1e-9<=a<=.158+1e-9]
 outer=[(xs[0],y)for y in ss[:-1]]+[(x,ss[-1])for x in xs[:-1]]+[(xs[-1],y)for y in ss[:0:-1]]+[(x,ss[0])for x in xs[:0:-1]]
 angles=[math.atan2((y-.132)/.026,(x-.019)/.058) for x,y in outer];prev=[point(x,y)for x,y in outer]
 # Keep circular end resolution in both tiers without increasing every panel row.
 fine=[]
 for i,a in enumerate(angles):
  z=angles[(i+1)%len(angles)]
  while z>=a:z-=2*math.pi
  ct=max(1,int(np.ceil((a-z)/(2*math.pi/(90 if near else 44)))))
  fine.extend([(a+(z-a)*j/ct,i,j,ct)for j in range(ct)])
 mid=[point(*handle(a,1.13))for a,i,j,c in fine];inside=[point(*handle(a))for a,i,j,c in fine]
 for k,(_,idx,j,ct) in enumerate(fine):
  nn=(k+1)%len(fine);nidx=(idx+1)%len(prev)
  F.append((prev[idx],mid[nn],mid[k]))
  if j==ct-1:F.append((prev[idx],prev[nidx],mid[nn]))
  F.extend([(mid[k],mid[nn],inside[nn]),(mid[k],inside[nn],inside[k])])
 return coords,F
class Obj:
 def __init__(self):self.v=[];self.n=[];self.u=[];self.f=[];self.parts=[]
 def shell(self,name,coords,F,mid,thick,uvrole,normal_override=None):
  # mid returns metric skin/core/adhesive point; finite side and raw edge UVs independently formed.
  vo=len(self.v);uo=len(self.u);no=len(self.n);N=len(coords);assert N>2
  loc=[];ns=[]
  for x,s in coords:
   p=mid(x,s)
   if normal_override is None:xx=mid(x+dx,s)-mid(x-dx,s);ss=mid(x,s+dx)-mid(x,s-dx);n=norm(np.cross(ss,xx))
   else:n=normal_override(x,s)
   loc.append(p);ns.append(n)
  for sign in [1,-1]:
   for (x,s),p,n in zip(coords,loc,ns):
    self.v.append(p+sign*thick(x,s)/2*n);self.n.append(sign*n);self.u.append(uv(x,s,uvrole))
  ledges=collections.Counter((i,j)for ff in F for i,j in zip(ff,ff[1:]+ff[:1]));start=len(self.f)
  def tri(ii,ia,ib,ic):
   self.f.append([(vo+i,uo+i,no+i)for i in ((ii,ia,ib)if ic==1 else (ii+N,ib+N,ia+N))])
  for a,b,c in F:tri(a,b,c,1);tri(a,b,c,0)
  for a,b in ((i,j)for i,j in ledges if (j,i)not in ledges):
   idx=[vo+b,vo+a,vo+a+N,vo+b+N];w=[self.v[k]for k in idx];nn=norm(np.cross(w[1]-w[0],w[2]-w[0]));ni=len(self.n);self.n.append(nn);ui=len(self.u);dl=np.linalg.norm(w[1]-w[0]);self.u.extend([[.40,.045],[.40+dl/.415,.045],[.40+dl/.415,.040],[.40,.040]])
   for ff in ((0,1,2),(0,2,3)):self.f.append([(idx[j],ui+j,ni)for j in ff])
  self.parts.append({'name':name,'start_face':start,'end_face':len(self.f)})
 def stats(self):
  v=np.array(self.v);f=np.array([[a[0]for a in ff]for ff in self.f]);u=np.array(self.u)[np.array([[a[1]for a in ff]for ff in self.f])];q=v[f];gg=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);du=u[:,1]-u[:,0];dv=u[:,2]-u[:,0];ua=abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0]);edges=collections.Counter(tuple(sorted((int(a),int(b))))for t in f for a,b in zip(t,np.roll(t,-1)));sv=[float(np.einsum('ij,ij->i',k[:,0],np.cross(k[:,1],k[:,2])).sum()*1e6/6) for i in self.parts for k in [q[i['start_face']:i['end_face']]]]
  return {'triangles':len(f),'vertices':len(v),'parts':self.parts,'open_boundary_edges':sum(c!=2 for c in edges.values()),'zero_area_triangles':int((gg<1e-16).sum()),'zero_area_UV_faces':int((ua<1e-13).sum()),'signed_part_volumes_cm3':sv,'bounds_m':[v.min(0).tolist(),v.max(0).tolist()]}
 def write(self,p,shift):
  with p.open('w')as f:
   f.write('# Original Mallow collapsed produce-carton end; metres +Y up\n')
   for v in self.v:f.write('v %.8f %.8f %.8f\n'%(v[0],v[1]-shift,v[2]))
   for u in self.u:f.write('vt %.7f %.7f\n'%tuple(u))
   for n in self.n:f.write('vn %.7f %.7f %.7f\n'%tuple(n))
   parts={a['start_face']:a['name']for a in self.parts}
   for i,ff in enumerate(self.f):
    if i in parts:f.write('# component '+parts[i]+'\n')
    f.write('f '+' '.join('%d/%d/%d'%(a+1,b+1,c+1)for a,b,c in ff)+'\n')
def regular(widths,depths,fn,cyclic=False):
 C=[fn(x,d)for x in widths for d in depths];F=[];ny=len(depths);nx=len(widths)
 for i in range(nx if cyclic else nx-1):
  for j in range(ny-1):
   a=i*ny+j;b=a+1;d=((i+1)%nx)*ny+j;c=d+1;F.extend([(a,b,c),(a,c,d)])
 return C,F
def build(tier):
 near=tier=='Near';data={k:Obj()for k in ['Face','Reverse','Core','Adhesive']};C,F=gridbody(tier)
 def flap(x,s):
  if x<-.172 or x>-.083 or s>.054:return 0.
  behind=max(0.,s-(bcut(x)+peel(x)))
  lift=.0025*math.exp(-((x+.1435)/.0054)**2)+.00065*math.exp(-((x+.1512)/.0025)**2)
  return lift*math.exp(-(behind/.0054)**2)
 def skinP(x,s,d):
  p,n=bframe(x,s);return p+(d*(estock(x,s)/2-.000105)+(flap(x,s) if d>0 else 0.))*n
 def skinn(x,s,d):
  n=bframe(x,s)[1]
  if d<=0 or not (-.172<x<-.083 and s<.054):return n
  # Preserve the original healthy ear-fold frame. Differentiating its finite-thickness offset directly at the fold creates a backwards normal unrelated to the new tear.
  xx=(base(x+dx,s)-base(x-dx,s))+n*(flap(x+dx,s)-flap(x-dx,s));ss=(base(x,s+dx)-base(x,s-dx))+n*(flap(x,s+dx)-flap(x,s-dx));return norm(np.cross(ss,xx))
 for role,d in [('Face',1),('Reverse',-1)]:
  coords=[convert(x,s,role)for x,s in C];data[role].shell('pressed_diecut_'+role,coords,F,lambda x,s:skinP(x,s,d),lambda x,s:.00021,role,lambda x,s:skinn(x,s,d))
 def wave(x,s):
  p,n=bframe(x,s);a=max(.00021,estock(x,s)/2-.00021-.000070);# Three localized crushes fall off into the intact die-cut interior; no global wear or material replacement.
  edge=max(0.,s-bcut(x));depth=math.exp(-(edge/.0125)**2);fall=.0 if x<-.172 or x>-.083 or s>.055 else depth
  c1=.74*math.exp(-((x+.1495)/.0050)**4);c2=.58*math.exp(-((x+.1299)/.0042)**2);c3=.72*math.exp(-((x+.1052)/.0035)**4)
  squeeze=min(.82,(c1+c2+c3)*fall);phase=2*math.pi*x/pitch+.12*math.sin(29*s)+.54*fall*(c1-c2)
  return p+n*(a*((1+math.sin(phase))*(1-squeeze)-1))
 # Fully real flutes where a player can see into a free edge or hand hole. Opaque unbroken liner fields do not hide hundreds of wasteful full-depth sheets.
 xx=np.linspace(-.2046,.2046,int((.4092/pitch)*(7 if near else 3.35))+1);ds=[0,.38,1.]if near else [0,1.]
 # Extra local near/Far samples land on the few visibly damaged flute crowns, not on every sheet in the object.
 xx=sorted(set(xx.tolist()+[float((xc-left(0))/(right(0)-left(0))*.4092-.2046) for xc in np.arange(-.155,-.099,.00043 if near else .00083)]))
 def edges(x,k,which):
  if which=='torn':
   xmin,xmax=left(0),right(0);x=xmin+(x+.2046)/.4092*(xmax-xmin);edge=bcut(x);w=.005+peel(x);return(x,edge+k*w)
  x0,x1=left(END),right(END);x=x0+(x+.2046)/.4092*(x1-x0);tail=convert(x,END,'Reverse')[1];return(x,tail-.0062*(1-k))
 core=data['Core']
 for nm in ('torn','free_return'):
  co,fa=regular(xx,ds,lambda x,d:edges(x,d,nm));core.shell('flute_'+nm,co,fa,wave,lambda x,s:.00014,'Core')
 # Ring around the geometric handhold; return covers ~5mm beside its actual cut boundary, not its empty center.
 angles=-np.linspace(0,2*math.pi,146 if near else 66,endpoint=False);co,fa=regular(angles,[0,.5,1.] if near else [0,1.],lambda th,k:handle(th,1+.115*(1-k)),True)
 core.shell('flute_handhold',co,[(a,c,b) for a,b,c in fa],wave,lambda x,s:.00014,'Core')
 for side in ('left','right'):
  ss=np.linspace(.026,.183,26 if near else 12)
  if side=='left':fn=lambda k,s:(left(s)+k*.005,s)
  else:fn=lambda k,s:(right(s)-.005+k*.005,s)
  co,fa=regular(np.linspace(0,1,8 if near else 4),ss,fn);core.shell('split_side_'+side,co,fa,wave,lambda x,s:.00014,'Core')
 # Discontinuous narrow adhesive land, physically seated between two liners where the long return lies folded back. Not random speckles.
 ad=data['Adhesive']
 for j,(a,b)in enumerate([(-.143,-.069),(-.054,.011),(.035,.124)]):
  def gp(x,s):
   zb,_=lap(s);neutral=zb+.109;pf,n=bframe(x,neutral);pr,n2=bframe(x,s);top=pf+(estock(x,neutral)/2)*n;bot=pr+(estock(x,s)/2)*n2;return (top+bot)/2
  # Normal of returned paper points down; order the adhesive panel in non-returned development orientation.
  co,fa=regular(np.linspace(a,b,5 if near else 3),[.205,.2094],lambda x,s:(x,s));ad.shell('dry_glue_lane_'+str(j),co,fa,gp,lambda x,s:.00045,'Adhesive')
 return data
if __name__=='__main__':
 rec={};shift=None
 for tier in ['Near','Far']:
  d=build(tier);rec[tier]={k:o.stats()for k,o in d.items()};shift=min(a['bounds_m'][0][1]for a in rec[tier].values())if shift is None else shift
  for k,o in d.items():
   s=rec[tier][k];s['common_y_shift']=shift;o.write(OUT/f'{tier}_{k}.obj',shift);print(tier,k,s['triangles'],s['open_boundary_edges'],s['zero_area_triangles'],s['zero_area_UV_faces'],s['signed_part_volumes_cm3']);assert not s['open_boundary_edges'] and not s['zero_area_triangles'] and not s['zero_area_UV_faces'] and min(s['signed_part_volumes_cm3'])>0,(tier,k,s)
 (P/'proof'/('incorrect-flat-topology.json' if FLAT else 'mesh-topology.json')).write_text(json.dumps(rec,indent=2)+'\n')
