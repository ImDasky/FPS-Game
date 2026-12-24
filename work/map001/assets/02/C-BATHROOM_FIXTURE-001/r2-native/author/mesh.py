"""Original civic wall-hung lavatory as inert game dressing. Parametric editable surfaces, mm in authoring, metres in native output. No fluid system or operable hardware."""
from pathlib import Path
from collections import defaultdict
import numpy as np,math,json,hashlib
R=Path(__file__).resolve().parents[1];OUT=R/'project/Map001/Props/C-BATHROOM_FIXTURE-001/meshes';pi=math.pi
def unit(x):
 x=np.asarray(x,float);s=np.linalg.norm(x);assert s>1e-8;return x/s
class Q:
 def __init__(s,n):s.name=n;s.v=[];s.f=[];s.roles=[]
 def ring(s,v):pos=len(s.v);s.v.extend(np.asarray(v).tolist());return list(range(pos,len(s.v)))
 def tri(s,face,role):s.f.append(list(face));s.roles.append(role)
 def quad(s,a,b,c,d,role):s.tri((a,b,c),role);s.tri((a,c,d),role)
 def band(s,a,b,role,skip=None):
  for i in range(len(a)):
   if skip and i in skip:continue
   j=(i+1)%len(a);s.quad(a[i],a[j],b[j],b[i],role)
 def cap(s,ring,pt,role,reverse=False):
  c=s.ring([pt])[0]
  for i,a in enumerate(ring):
   b=ring[(i+1)%len(ring)];s.tri((c,b,a) if reverse else (c,a,b),role)
 def finish(s):
  v=np.asarray(s.v);f=np.asarray(s.f);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
  if vol<0:f=f[:,::-1];vol=-vol
  assert vol>.01,(s.name,vol)
  # Patch interiors removed for the actual aperture must not leave orphan vertices in either editable mesh.
  keep=np.unique(f);remap=np.full(len(v),-1,dtype=int);remap[keep]=np.arange(len(keep));s.v=v[keep];s.f=remap[f];return s
def superp(a,rx,rz,cx,cz,shape0,shape1):
 c=math.cos(a);d=math.sin(a);k=shape0 if d<0 else shape1
 rr=((abs(c)/rx)**k+(abs(d)/rz)**k)**(-1/k)
 return np.array([cx+rr*c,cz+rr*d])
DC=np.array([-28.5,159.5])
def outer(a):return superp(a,242.,176.,0.,184.,5.2,2.9)
def inner(a):return superp(a,197.,133.5,-13.,197.5,3.65,2.65)
def crown(a):return 172.80+2.90*(1-math.sin(a))*.5+.65*(1+math.cos(a))*.5
def xypos(v,y):return [v[0],y,v[1]]
def circle(a,r):return DC+r*np.array([math.cos(a),math.sin(a)])
def bown(a,t):
 r=circle(a,24.2);p=(1-t)*r+t*inner(a);y=63.20+(crown(a)-63.20)*(.05*t+.95*t**2.12)
 return np.array(xypos(p,y))
def case(n):
 q=Q('vitreous_shell_and_inset_overflow');A=np.arange(n)*2*pi/n;rr=[];rrole=[]
 def mk(func,role):
  rr.append(q.ring([func(a) for a in A]));rrole.append(role)
 mk(lambda a:xypos(circle(a,15.70),44.10),'glaze')
 mk(lambda a:xypos(circle(a,15.70),61.25),'glaze')
 mk(lambda a:xypos(circle(a,16.42),62.15),'glaze')
 mk(lambda a:xypos(circle(a,22.70),62.28),'glaze')
 mk(lambda a:xypos(circle(a,24.20),63.20),'glaze')
 levels=[.055,.13,.24,.39,.54,.64,.705,.75,.795,.84,.885,.93,.962,.982,1.] if n>=96 else [.10,.24,.39,.54,.64,.705,.75,.795,.84,.885,.93,.97,1.]
 jpos={}
 for t in levels:
  jpos[t]=len(rr);mk(lambda a,t=t:bown(a,t),'glaze')
 # Wide dry back deck and quieter front rim. The irregular outline is an authored D silhouette;
 # the sloped inner surface, physical crown, rounded front nosing and undercut are distinct.
 def shelf(a,u):
  a0=inner(a);a1=outer(a);p=(1-u)*a0+u*a1
  h=crown(a)+(3.6+3.4*(1-math.sin(a))*.5)*math.sin(u*pi*.72)+.55*u
  return xypos(p,h)
 for u in ([.022,.067,.14,.31,.53,.76,.90,.966,1.] if n>=96 else [.04,.14,.40,.67,.90,1.]):mk(lambda a,u=u:shelf(a,u),'glaze')
 for scale,down in [(1.0025,1.65),(1.0009,4.75),(.994,8.1),(.980,14.1),(.945,22.5),(.906,29.5)]:
  mk(lambda a,scale=scale,down=down:xypos(DC+(outer(a)-DC)*scale,shelf(a,1.)[1]-down),'glaze')
 # Underside tracks the cast bowl. A shallow raw heel and wall seating pieces stay unglazed.
 for t,v in [(.997,7.2),(.955,7.8),(.80,7.6),(.61,7.1),(.40,6.4),(.23,5.3),(.10,4.3)]:
  def below(a,t=t,v=v):
   ri=circle(a,27.7);p=(1-t)*ri+t*(inner(a)+unit(inner(a)-DC)*v);h=bown(a,t)[1]-12.30-1.65*t
   return xypos(p,h)
  mk(below,'underside' if t<.61 else 'lowerglaze')
 mk(lambda a:xypos(circle(a,30.1),48.2),'underside');mk(lambda a:xypos(circle(a,26.4),44.0),'underside');mk(lambda a:xypos(circle(a,18.4),43.9),'underside')
 # Carve an actual capsule-shaped, blind overflow recess in the inner back wall alone.
 j0=jpos[.705];j1=jpos[.885];i0=(3*n)//4-n//32;i1=(3*n)//4+n//32
 for j,aa in enumerate(rr):
  sk=set(range(i0,i1)) if j0<=j<j1 else set()
  q.band(aa,rr[(j+1)%len(rr)],rrole[j],sk)
 border=[(i,j0) for i in range(i0,i1+1)]+[(i1,j) for j in range(j0+1,j1+1)]+[(i,j1) for i in range(i1-1,i0-1,-1)]+[(i0,j) for j in range(j1-1,j0,-1)]
 old=[rr[j][i] for i,j in border]
 def tess(d,fx,fy):
  out=[]
  for i,j in border:
   u=(i-.5*(i0+i1))/(.5*(i1-i0))
   j_t=next(k for k,v in jpos.items()if v==j)
   v=(j_t-.795)/.090; ss=(abs(u)**3.1+abs(v)**3.1)**(-1/3.1)
   ang=2*pi/n*(.5*(i1+i0)+u*fx*ss*.5*(i1-i0));tt=.795+v*fy*ss*.09
   p=bown(ang,tt)+np.array([0.,-d*.46,-d]);out.append(p)
  return q.ring(out)
 for depth,fx,fy,role in [(0,.861,.689,'glaze'),(.32,.828,.650,'glaze'),(1.1,.793,.607,'glaze'),(5.7,.780,.590,'throat'),(7.9,.700,.520,'throat')]:
  nxt=tess(depth,fx,fy);q.band(old,nxt,role);old=nxt
 center=np.asarray([q.v[i] for i in old]).mean(axis=0);q.cap(old,center,'throat')
 return level_deck(q.finish(),n)
def level_deck(q,n):
 # Refine only the real wet deck near the tap seat. Shared-edge splits preserve closed
 # topology. The receiving ceramic is continuously molded into a local level landing;
 # the seal is not a flat hovering band or a cosmetic patch laid over an inclined sink.
 v=q.v.tolist();f=q.f.tolist();roles=list(q.roles);cx,cz=63.,43.
 def key(a,b):return (min(a,b),max(a,b))
 def relevant(face,role):
  if role!='glaze':return False
  a=np.array([v[i]for i in face]);nn=np.cross(a[1]-a[0],a[2]-a[0]);nn/=np.linalg.norm(nn)
  if nn[1]<.48 or a[:,1].max()<168:return False
  dx=max(a[:,0].min()-cx,cx-a[:,0].max(),0.);dz=max(a[:,2].min()-cz,cz-a[:,2].max(),0.);return dx*dx+dz*dz<38.8**2
 for iteration in range(4):
  splits=set()
  for face,role in zip(f,roles):
   if not relevant(face,role):continue
   for a,b in zip(face,np.roll(face,-1)):
    if np.linalg.norm(np.asarray(v[a])-v[b])>(6.2 if n>=96 else 7.5):splits.add(key(a,b))
  if not splits:break
  mid={}
  for a,b in sorted(splits):mid[a,b]=len(v);v.append(((np.array(v[a])+v[b])*.5).tolist())
  nf=[];nr=[]
  for face,role in zip(f,roles):
   a,b,c=face;ids=[mid.get(key(a,b)),mid.get(key(b,c)),mid.get(key(c,a))];mask=[m is not None for m in ids];cnt=sum(mask)
   if cnt==0:patch=[face]
   elif cnt==3:
    x,y,z=ids;patch=[[a,x,z],[x,b,y],[z,y,c],[x,y,z]]
   elif cnt==1:
    i=mask.index(True);a,b,c=face[i],face[(i+1)%3],face[(i+2)%3];m=ids[i];patch=[[a,m,c],[m,b,c]]
   else:
    i=(mask.index(False)+1)%3;a,b,c=face[i],face[(i+1)%3],face[(i+2)%3];m,o=ids[i],ids[(i+1)%3]
    patch=[[m,b,o],[a,m,o],[a,o,c]] if np.linalg.norm(np.array(v[a])-v[o])<np.linalg.norm(np.array(v[m])-v[c]) else [[m,b,o],[a,m,c],[m,o,c]]
   nf+=patch;nr+=[role]*len(patch)
  f,roles=nf,nr
 changed=set()
 for face,role in zip(f,roles):
  if relevant(face,role):changed.update(face)
 for i in changed:
  x,y,z=v[i];d=math.hypot(x-cx,z-cz);t=min(1,max(0,(d-24.)/10.5));w=1-t*t*(3-2*t);v[i][1]=y+(182.80-y)*w
 q.v=np.array(v);q.f=np.array(f,int);q.roles=roles;return q
def ann(nm,center,prof,role,n):
 q=Q(nm);prev=None;first=None
 for r,y in prof:
  cur=q.ring([[center[0]+r*math.cos(2*pi*i/n),y,center[1]+r*math.sin(2*pi*i/n)]for i in range(n)])
  if prev is None:first=cur
  else:q.band(prev,cur,role)
  prev=cur
 q.band(prev,first,role);return q.finish()
def rounded_slug(nm,center,half,rad,dep,role,seg,start=0.):
 # Rear seat pad: a passive wall-contact island, no real-world attachment hardware.
 q=Q(nm);cs=[];x,y=center;dx,dy=half
 for sx,sy,t0 in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)]:
  for k in range(seg+1):
   a=t0+pi/2*k/seg;cs.append(np.array([x+sx*(dx-rad)+rad*math.cos(a),y+sy*(dy-rad)+rad*math.sin(a)]))
 prev=None
 for z,shrink in [(start,.35),(start+.75,0),(dep-2.5,0),(dep,1.2)]:
  cur=q.ring([[x+(p[0]-x)*(1-shrink/dx),y+(p[1]-y)*(1-shrink/dy),z]for p in cs])
  if prev is None:q.cap(cur,[x,y,z],role,True)
  else:q.band(prev,cur,role)
  prev=cur
 q.cap(prev,[x,y,dep],role);return q.finish()
def fixture(nc,high):
 result=[case(nc)]
 for x in [-117.,117.]:result.append(rounded_slug('left_cast_wall_seat' if x<0 else 'right_cast_wall_seat',(x,145.),(55.,19.),6.2,39.,'underside',5 if high else 3))
 # Two folded-looking white back stays tie the underslung seats into the integrated deck.
 for x in [-117.,117.]:result.append(rounded_slug('left_apron_connection' if x<0 else 'right_apron_connection',(x,146.),(42.,14.),5.8,67.4 if x<0 else 73.0,'lowerglaze',5 if high else 3,35.8))
 cn=64 if high else 32
 result.append(ann('recessed_waste_trim',DC,[(14.65,58.4),(14.55,62.12),(15.30,63.16),(17.4,63.47),(21.8,63.35),(23.1,62.90),(23.15,62.47),(22.63,62.27),(16.02,62.09),(15.71,58.4)],'metal',cn))
 q=Q('retained_circular_strainer_centre');angs=np.arange(36 if high else 18)*2*pi/(36 if high else 18);pr=None
 for r,y in [(3.80,59.45),(4.32,59.85),(4.35,60.78),(3.60,61.28)]:
  pts=[xypos(circle(a,r),y)for a in angs];ids=q.ring(pts)
  if pr is None:q.cap(ids,xypos(DC,y),'metal',True)
  else:q.band(pr,ids,'metal')
  pr=ids
 q.cap(pr,xypos(DC,61.28),'metal');result.append(q.finish())
 for h in range(3):
  a=(.22+2*pi*h/3);st=Q('passive_strainer_arm_%d'%(h+1));pr=None
  for r,w,y in [(3.9,1.25,60.0),(7.0,1.13,59.72),(12.,1.17,60.22),(15.1,1.42,60.50)]:
   dir=np.array([math.cos(a),math.sin(a)]);ort=np.array([-dir[1],dir[0]]);mid=DC+r*dir
   p= [xypos(mid+w*ort,y-.47),xypos(mid+w*ort,y+.32),xypos(mid+(w-.23)*ort,y+.52),xypos(mid-(w-.23)*ort,y+.52),xypos(mid-w*ort,y+.32),xypos(mid-w*ort,y-.47)]
   cur=st.ring(p)
   if pr is None:st.cap(cur,np.mean(p,0),'metal',True)
   else:st.band(pr,cur,'metal')
   pr=cur
  st.cap(pr,np.mean(p,0),'metal');result.append(st.finish())
 # Quiet passive single-piece wash spout. This is a closed decorative surface with an inset dark
 # nozzle face, not a working mechanism, pump or simulated fluid circuit.
 foot=np.array([63.,43.]);result.append(ann('opaque_spout_escutcheon_seal',foot,[(13.,182.44),(13.,184.00),(21.2,184.00),(22.1,183.56),(22.02,182.44)],'seal',cn))
 result.append(ann('brushed_foot_return',foot,[(13.,183.47),(13.,189.0),(17.05,189.0),(19.35,187.32),(20.7,186.06),(21.20,184.05),(20.8,183.68)],'metal',cn))
 pth=np.array([[183.,43.,14.15,15.10],[186.,43.,14.50,15.37],[197.,43.1,14.56,15.18],[214.,44.1,14.55,15.0],[228.,47.,14.,14.6],[238.5,52.6,13.8,14.2],[247.,61.,13.7,13.75],[252.,72.5,13.3,13.1],[253.1,85.,12.9,12.45],[251.65,99.,12.55,11.8],[248.3,112.5,12.2,11.2],[243.9,124.,12.1,10.45],[239.7,133.1,12.0,10.0],[238.2,135.7,11.85,9.90],[237.6,136.55,11.47,9.30]])
 pth[:,0]+=2.0
 if high:
  ext=[]
  for i,row in enumerate(pth[:-1]):
   p0=pth[max(0,i-1)];p1=row;p2=pth[i+1];p3=pth[min(len(pth)-1,i+2)];ext +=[p1,.5*((2*p1)+(-p0+p2)*.5+(2*p0-5*p1+4*p2-p3)*.25+(-p0+3*p1-3*p2+p3)*.125)]
  pth=np.array(ext+[pth[-1]])
 def section(cen,dir,n,ax,az,shape):
  up=unit([0.,-dir[2],dir[1]]);other=np.array([1.,0,0]);return [np.asarray(cen)+other*superp(2*pi*h/n,ax,az,0,0,shape,shape)[0]+up*superp(2*pi*h/n,ax,az,0,0,shape,shape)[1]for h in range(n)]
 st=Q('single_piece_static_wash_spout');cn2=36 if high else 18;old=None
 for i,(y,z,rx,ry) in enumerate(pth):
  deriv=pth[min(len(pth)-1,i+1),:2]-pth[max(0,i-1),:2];tang=unit([0.,deriv[0],deriv[1]]);c=np.array([foot[0],y,z]);pts=section(c,tang,cn2,rx,ry,2.3+.16*i/len(pth));cur=st.ring(pts)
  if old is None:st.cap(cur,c,'metal',True)
  else:st.band(old,cur,'metal')
  old=cur
 for dd,rx,ry,ro in [(.22,10.30,8.5,'metal'),(-.35,9.90,8.17,'metal'),(-2.7,9.60,7.95,'metal'),(-3.1,9.05,7.5,'seal')]:
  ctr=c+tang*dd;cur=st.ring(section(ctr,tang,cn2,rx,ry,2.35));st.band(old,cur,ro);old=cur
 st.cap(old,ctr,'nozzle');result.append(st.finish())
 return result
def coords(v,n,role,part):
 x,y,z=v;axis=int(np.argmax(abs(n)))
 if axis==0:A,B=z,y;dA,dB=380,280;oa,ob=0,0
 elif axis==1:A,B=x,z;dA,dB=510,380;oa,ob=-255,0
 else:A,B=x,y;dA,dB=510,280;oa,ob=-255,0
 if role=='glaze':
  if n[1]>.30:return (.011+.587*(x+255)/510,.025+.95*z/380)
  return (.610+.075*(A-oa)/dA,.025+.95*(B-ob)/dB)
 if role=='lowerglaze':return (.61+.075*(A-oa)/dA,.025+.95*(B-ob)/dB)
 if role=='underside':return (.691+.079*(A-oa)/dA,.025+.95*(B-ob)/dB)
 if role=='throat':return (.775+.025*(A-oa)/dA,.025+.95*(B-ob)/dB)
 if role=='metal':
  if 'waste' in part or 'strainer' in part:
   uu=(x-DC[0]+26)/52 if axis!=0 else (z-DC[1]+26)/52
   vv=(z-DC[1]+26)/52 if axis==1 else (y-55)/12
   return (.914+.038*uu,.026+.948*vv)
  uu=(x-38)/50. if axis!=0 else (z-18)/131.
  vv=(z-18)/131. if axis==1 else (y-176)/94.
  return (.809+.092*uu,.026+.948*vv)
 if role=='seal':return (.958+.017*(A-oa)/dA,.025+.95*(B-ob)/dB)
 return (.981+.013*(A-oa)/dA,.025+.95*(B-ob)/dB)
def write_tier(near):
 parts=fixture(96 if near else 32,near);vs=[];ts=[];ns=[];ti={};ni={};gr=[];data={}
 def add(m,seq,v):
  v=tuple(float(x) for x in np.round(v,7))
  if v not in m:m[v]=len(seq)+1;seq.append(v)
  return m[v]
 for p in parts:
  v=p.v;f=p.f;offset=len(vs)+1;vs+=v.tolist();cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);norm=np.linalg.norm(cross,axis=1);assert norm.min()>.00001,(p.name,norm.min())
  fn=cross/norm[:,None];around=defaultdict(list)
  for j,face in enumerate(f):
   for k,i in enumerate(face):
    a=unit(v[face[k-1]]-v[i]);c=unit(v[face[(k+1)%3]]-v[i]);around[i].append((j,math.acos(float(np.clip(a@c,-1,1)))))
  ff=[]
  for j,face in enumerate(f):
   fv=[]
   for i in face:
    n=unit(sum(fn[q]*w for q,w in around[i] if fn[q]@fn[j]>.82))
    if np.max(abs(fn[j]))>.99999995:n=fn[j]
    fv.append([i+offset,add(ti,ts,coords(v[i],fn[j],p.roles[j],p.name)),add(ni,ns,n)])
   ff.append(fv)
  gr.append((p.name,ff));data[p.name]={'triangles':len(f),'bounds_mm':[v.min(0).round(4).tolist(),v.max(0).round(4).tolist()]}
 k='Near' if near else 'Far';path=OUT/('SM_Fen_Washbasin_'+k+'.obj')
 with path.open('w',newline='\n')as fp:
  fp.write('# Fen civic washbasin · directly editable native input, metres Y up\no FenWashbasin_'+k+'\n')
  for vec in np.array(vs)*.001:fp.write('v %.8f %.8f %.8f\n'%tuple(vec))
  for t in ts:fp.write('vt %.7f %.7f\n'%t)
  for n in ns:fp.write('vn %.7f %.7f %.7f\n'%n)
  for name,faces in gr:
   fp.write('# part '+name+'\n')
   for ff in faces:fp.write('f '+' '.join('%d/%d/%d'%tuple(c)for c in ff)+'\n')
 return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'file':path.name,'bytes':path.stat().st_size,'tris':sum(d['triangles']for d in data.values()),'parts':data,'bounds_mm':[np.min(vs,0).round(5).tolist(),np.max(vs,0).round(5).tolist()]}
if __name__=='__main__':
 rr={a:write_tier(flag)for a,flag in [('Near',True),('Far',False)]};(R/'proof/geometry.json').write_text(json.dumps(rr,indent=2)+'\n');print({k:(v['tris'],v['bytes'],len(v['parts']),v['bounds_mm'])for k,v in rr.items()})
