"""Original Basin Ward frontage register. True case binding, 12 folded signatures, hollow spine and a loose sewn-in tape. All dimensions mm."""
from pathlib import Path
from collections import defaultdict
import numpy as np,math,json,hashlib
root=Path(__file__).resolve().parents[1];dest=root/'project/Map001/Props/C-BOOK_MAGAZINE-001/meshes'
def tri_poly(p):
 p=np.array(p);ids=list(range(len(p)));out=[];cross=lambda a,b:a[0]*b[1]-a[1]*b[0]
 if sum(cross(a,b) for a,b in zip(p,np.roll(p,-1,axis=0)))<0:ids.reverse()
 while len(ids)>3:
  for i,b in enumerate(ids):
   a=ids[i-1];c=ids[(i+1)%len(ids)];A,B,C=p[[a,b,c]]
   if cross(B-A,C-B)<1e-8:continue
   if any(cross(B-A,p[t]-A)>-.0000001 and cross(C-B,p[t]-B)>-.0000001 and cross(A-C,p[t]-C)>-.0000001 for t in ids if t not in [a,b,c]):continue
   out.append([a,b,c]);ids.pop(i);break
  else:raise ValueError('bad signature or binding profile')
 return out+[ids]
class Part:
 def __init__(s,name,role):s.name=name;s.role=role;s.v=[];s.f=[]
 def line(s,p):k=len(s.v);s.v.extend(p);return list(range(k,k+len(p)))
 def bridge(s,a,b):
  for i in range(len(a)):
   j=(i+1)%len(a);s.f.extend([[a[i],a[j],b[j]],[a[i],b[j],b[i]]])
 def cap(s,inds,ref,rev):
  for tri in tri_poly(ref):
   t=[inds[k] for k in tri];s.f.append(t[::-1] if rev else t)
 def done(s):
  v=np.array(s.v,float);f=np.array(s.f,int);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
  if vol<0:f=f[:,::-1];vol=-vol
  assert vol> .001,(s.name,vol)
  s.v=v;s.f=f;return s
def sheet(name,role,upper,lower,ni,nj):
 s=Part(name,role);n=ni*nj;t=s.line(upper);b=s.line(lower);up=[];boundary={}
 for i in range(ni-1):
  for j in range(nj-1):
   a=i*nj+j;c=(i+1)*nj+j+1
   up.extend([[a,a+1,c],[a,c,c-1]])
 for ff in up:
  s.f.append([t[k] for k in ff]);s.f.append([b[k] for k in ff[::-1]])
  for a,bb in zip(ff,np.roll(ff,-1)):
   if (bb,a) in boundary:del boundary[bb,a]
   else:boundary[a,bb]=1
 for a,bb in boundary:s.f+= [[t[bb],t[a],b[a]],[t[bb],b[a],b[bb]]]
 return s.done()
def make(lod):
 near=lod=='Near';P=[]
 xs=[-66.8,-66.3,-65.4,-63.2,-61.9,-60.75,-59.7,-58.55,-57.2,-55.6,-52.,-48.,-28.,0.,27.,55.,70.,72.8,74.0,74.6,74.85] if near else [-66.8,-65.4,-63.2,-60.75,-59.7,-58.55,-57.2,-52.,0.,55.,72.8,74.0,74.85]
 zs=[-1.,-.998,-.990,-.965,-.825,-.48,0.,.45,.82,.965,.990,.998,1.] if near else [-1.,-.991,-.958,-.46,0.,.46,.958,.991,1.]
 def halfz(x,lo,hi,zm,r):
  d=max(lo+r-x,x-hi+r,0);return zm-r+math.sqrt(max(0,r*r-d*d))
 for upper in [False,True]:
  up=[];dn=[];xo=xs[0];xe=xs[-1]
  for x in xs:
   zz=halfz(x,xo,xe,105.3,3.1)
   for s in zs:
    z=s*zz;edge=min(x-xo,xe-x,zz-abs(z));soft=.32*max(0,1-edge/.95)**2
    channel=1.24*math.exp(-((x+59.57)/1.66)**2)
    curve=.18*((x-xo)/(xe-xo))**2*(.55+.45*(z/106)**2)
    if upper:
     h=27.38+curve-channel;d=24.94+.34*curve-.28*channel
    else:
     h=2.46-.12*channel;d=.08*max(0,1-(z+78)**2/740)*((x+4)/91)**2
    up.append([x,h-soft,z]);dn.append([x,d+soft*.82,z])
  P.append(sheet(('upper' if upper else 'lower')+'_cloth_board','cover',up,dn,len(xs),len(zs)))

 # Real woven quarter-cloth strips curl over both boards. Their distinct outer seam
 # protrudes about .22 mm above the body cloth; it is not a painted color division.
 for upper in [True,False]:
  wx=[-66.74,-65.7,-63.2,-61.9,-60.75,-59.7,-58.55,-57.2,-55.6,-52.,-48.8,-48.05,-47.80] if near else [-66.74,-63.2,-60.75,-59.7,-58.55,-55.6,-49.,-47.80]
  wz=[-1.,-.988,-.92,-.48,0,.48,.92,.988,1.] if near else [-1.,-.985,0,.985,1.]
  up=[];dn=[]
  for x in wx:
   zm=halfz(x,xs[0],xs[-1],105.1,3.05)
   for ss in wz:
    z=ss*zm;dz=min(x-xs[0],xs[-1]-x,105.3-abs(z));soft=.32*max(0,1-dz/.95)**2
    gap=1.24*math.exp(-((x+59.57)/1.66)**2);curve=.18*((x-xs[0])/(xs[-1]-xs[0]))**2*(.55+.45*(z/106)**2)
    edge=min(x-wx[0],wx[-1]-x,zm-abs(z));lift=.11+.17*min(1,max(0,edge/.60));wavy=.03*math.sin(z/39.)*math.exp(-((x+47.95)/.72)**2)
    if upper:
     h=27.38+curve-gap-soft;up.append([x+wavy,h+lift,z]);dn.append([x+wavy,h-.047,z])
    else:
     h=.08*max(0,1-(z+78)**2/740)*((x+4)/91)**2+soft*.82;up.append([x+wavy,h+.045,z]);dn.append([x+wavy,max(0.,h-lift*.36),z])
  P.append(sheet(('upper' if upper else 'lower')+'_quarter_binding','wrap',up,dn,len(wx),len(wz)))
 # Actual top/bottom pastedown edge, recessed from 3mm cloth turn-ins; positive thickness.
 for tag,yl,th in [('lower',2.46,.21),('upper',24.74,.20)]:
  X=[-62.4,-61,-46,0,55,70.5,71.7];Z=[-1.,-.98,-.5,0,.52,.98,1.];up=[];dn=[]
  for x in X:
   zm=halfz(x,X[0],X[-1],102.85,2.4)
   for s in Z:
    z=s*zm;d=.055*math.sin(x/65)*math.cos(z/100);up.append([x,yl+th+d,z]);dn.append([x,yl+d,z])
  P.append(sheet(tag+'_pastedown','endpaper',up,dn,len(X),len(Z)))
 # Closed hollow-back shell built as real inner and outer arcs. Its head and tail reveal
 # the space above grouped paper folds rather than filling the spine with a cylinder.
 m=27 if near else 13;theta=np.linspace(-math.pi/2,math.pi/2,m);zsteps=[-105.3,-104.65,-103.7,-98,0,98,103.7,104.65,105.3] if near else [-105.3,-103.7,0,103.7,105.3]
 def arc(t,inside):return (-65.70-(8.85 if inside else 9.88)*math.cos(t),13.76+(12.35 if inside else 13.60)*math.sin(t))
 xy=[arc(t,False) for t in theta]+[(-63.4,27.36),(-63.4,26.12)]+[arc(t,True) for t in theta[::-1]]+[(-63.4,1.41),(-63.4,.16)]
 def ribbonprof(n,role,section,stns):
  st=Part(n,role);previous=None;first=None;ref=None
  for j,(z,arr) in enumerate(stns):
   arr=np.asarray(arr);ref=arr
   # Sweep baseline section counterclockwise as seen from +Z.
   if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(arr,np.roll(arr,-1,axis=0)))<0:arr=arr[::-1]
   cur=st.line([(*v,z) for v in arr])
   if previous is None:first=cur;st.cap(cur,arr,True)
   else:st.bridge(previous,cur)
   previous=cur
  st.cap(previous,arr,False);return st.done()
 P.append(ribbonprof('cloth_hollow_spine','spine',xy,[(z,np.array(xy)+[.17*max(0,(abs(z)-103.5)/1.8),0]) for z in zsteps]))
 # Each signature is a real closed folded section, not a drawn-on stripe stack.
 weights=np.array([1.03,.94,1.07,.97,1.02,.96,1.06,1.01,.96,1.04,.98,1.00]);weights=weights/weights.sum()*21.59
 ycur=2.79
 for i,h in enumerate(weights):
  yl=ycur+.024;yh=ycur+float(h)-.024;ycur+=h;yc=(yl+yh)/2;hh=(yh-yl)/2
  def xfore(y):return 71.2-2.20*max(0,1-((y-13.55)/10.8)**2)+.10*math.sin(i*1.43)
  def sec(zz):
   t=zz/101.;s=-65.7-1.64*max(0,1-((yc-13.6)/10.85)**2);df=.095*math.sin(2.15*t+i*.9)+.06*t
   lo=xfore(yl)+df;mid=xfore(yc)+df;hi=xfore(yh)+df;edge=.22 if abs(t)>.997 else 0
   # Only the two signatures touching the sewn marker are compressed locally.
   # Real relief grows toward the tail/marker and disappears elsewhere. We do not
   # create a uniform gap across the book or intersect a tape through paper.
   w=max(0.,min(1.,(-zz-82.)/16.))
   shoulder=[(13.,0.),(18.3,.16),(20.5,.51),(28.3,.51),(31.5,.16),(37.,0.)]
   low=[(x,yl+w*dy) for x,dy in shoulder] if i==6 else []
   high=[(x,yh-w*dy) for x,dy in shoulder[::-1]] if i==5 else []
   return np.array([(s-.78,yc),(s-.56,yl+.25*hh),(s-.13,yl+.042),(s+.55,yl)]+low+[(lo-.60-edge,yl),(lo-.14-edge,yl+.05),(lo+.03-edge,yl+.18),(mid+.06-edge,yc),(hi+.015-edge,yh-.17),(hi-.17-edge,yh-.045),(hi-.59-edge,yh)]+high+[(s+.55,yh),(s-.17,yh-.055),(s-.57,yh-.25*hh)])
  end=101.10+.125*math.sin(i*1.117+.3);zsigs=[-end,-end+.33,-80,-30,0,35,82,end-.33,end] if near else [-end,-.65*end,0,.65*end,end]
  P.append(ribbonprof('folded_signature_%02d'%(i+1),'paper',None,[(z,sec(z)) for z in zsigs]))
 # Contrast sewn-in tape exits between signatures, bends down under gravity and rests on table.
 # Tail ends in an actual dovetail, not a printed silhouette. Explicit return arch keeps it supported.
 rows=[(-96.,13.58,.0),(-100.8,13.58,0),(-105.6,12.4,.45),(-110.2,9.15,1.15),(-114.3,5.1,1.65),(-118.0,2.22,2.0),(-121.7,.72,2.15),(-125.3,.20,2.40),(-128.8,.18,2.65)] if near else [(-96.,13.58,0),(-100.8,13.58,0),(-110.2,9.15,1.15),(-118.,2.22,2.),(-125.3,.20,2.4),(-128.8,.18,2.65)]
 uu=[];dd=[];xst=[-1,-.92,-.48,0,.48,.92,1] if near else [-1,0,1]
 for a in xst:
  for k,(z,hh,d) in enumerate(rows):
   endoff=2.8*(1-abs(a)) if k==len(rows)-1 else 0;twist=math.sin(math.pi*k/(len(rows)-1))*.36*a
   x=24.0+3.35*a+d;y=hh+twist+.06*(1-a*a)
   uu.append([x,y+.125,z+endoff]);dd.append([x,max(.05,y-.125),z+endoff])
 P.append(sheet('sewn_marker_tape','ribbon',uu,dd,len(xst),len(rows)))
 # Two rounded headband cords at page block ends: short explicit tubes, no giant
 # triangle budget for microscopic cloth fibres. Alternating bright/dark warp in own atlas.
 for zi,zt in enumerate([-101.45,101.45]):
  st=Part(('tail' if zi==0 else 'head')+'_bound_cord','cord');h=15 if near else 9;sc=12 if near else 6;pr=None;ref=np.array([(math.cos(2*math.pi*q/sc),math.sin(2*math.pi*q/sc)) for q in range(sc)])
  for k,yy in enumerate(np.linspace(3.70,23.60,h)):
   xx=-66.62-2.25*(1-((yy-13.65)/10.0)**2);t=np.array([.045*(yy-13.65),1.,0]);t/=np.linalg.norm(t);norm=np.array([-t[1],t[0],0]);zz=np.array([0,0,1.])
   rr=.71 if k in (0,h-1) else .87;cur=st.line([(np.array([xx,yy,zt])+rr*(norm*a+zz*b)).tolist() for a,b in ref])
   if pr is None:st.cap(cur,ref,True)
   else:st.bridge(pr,cur)
   pr=cur
  st.cap(pr,ref,False);P.append(st.done())
 return P
def coords(v,n,role):
 x,y,z=v;axis=np.argmax(abs(n))
 if role=='cover':
  if axis==1 and n[1]>.5 and y>24.35:return (.016+.459*(x+76)/153.,.022+.95*(z+106)/212.)
  aa=(x+76)/153. if axis!=0 else (z+106)/212.;bb=(z+106)/212. if axis==1 else y/28.
  return (.488+.217*aa,.025+.95*bb)
 if role=='paper':
  if axis==1:return (.798+.012*(x+76)/153.,.05+.90*(z+106)/212.)
  aa=(z+106)/212. if axis==0 else (x+76)/153.;return (.725+.065*aa,.05+.90*y/28.)
 if role=='spine' or role=='wrap':
  if axis==2:return (.823+.064*(x+76)/29.,.025+.95*y/28.)
  aa=((x+67)/20. if role=='wrap' else (x+76)/15.) if axis==1 else y/28.;return (.823+.064*aa,.025+.95*(z+106)/212.)
 if role=='endpaper':return (.900+.025*((x+76)/153. if axis!=0 else (z+106)/212.),.04+.92*((z+106)/212. if axis==1 else y/28.))
 if role=='ribbon':return (.932+.031*((x-19.)/12. if axis!=0 else (z+131)/35),.04+.91*((z+131)/35. if axis==1 else y/28.))
 return (.971+.022*((z+103)/206. if axis!=2 else (x+76)/15.),.04+.92*y/28.)
def export(lod):
 P=make(lod);vs=[];ts=[];ns=[];tmap={};nmap={};g=[];items={}
 def idx(k,book,ls):
  k=tuple(np.round(k,7))
  if k not in book:book[k]=len(ls)+1;ls.append(k)
  return book[k]
 for p in P:
  v=p.v;f=p.f;b=len(vs)+1;vs+=v.tolist();cr=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);aa=np.linalg.norm(cr,axis=1);assert aa.min()>1e-6,(p.name,aa.min());fn=cr/aa[:,None];adj=defaultdict(list)
  for j,face in enumerate(f):
   for k,i in enumerate(face):
    a=v[face[k-1]]-v[i];c=v[face[(k+1)%3]]-v[i];ang=math.acos(np.clip(np.dot(a,c)/(np.linalg.norm(a)*np.linalg.norm(c)),-1,1));adj[i].append((j,ang))
  out=[]
  for j,face in enumerate(f):
   tri=[];facet=fn[j]
   for i in face:
    no=sum(fn[k]*w for k,w in adj[i] if fn[k]@facet>.77);no/=np.linalg.norm(no)
    if np.max(abs(facet))>.9999999:no=facet
    tri.append((i+b,idx(coords(v[i],facet,p.role),tmap,ts),idx(no,nmap,ns)))
   out.append(tri)
  g.append((p.name,out));items[p.name]={'triangles':len(f),'solid_bounds_mm':[v.min(0).round(4).tolist(),v.max(0).round(4).tolist()]}
 path=dest/('SM_Basin_Register_'+lod+'.obj')
 with path.open('w',newline='\n') as fp:
  fp.write('# Original source/import geometry. Metres, Godot Y up.\no BasinRegister_'+lod+'\n')
  for v in np.array(vs)*.001:fp.write('v %.8f %.8f %.8f\n'%tuple(v))
  for t in ts:fp.write('vt %.7f %.7f\n'%tuple(t))
  for n in ns:fp.write('vn %.7f %.7f %.7f\n'%tuple(n))
  for name,faces in g:
   fp.write('# part '+name+'\n')
   for face in faces:fp.write('f '+' '.join('%d/%d/%d'%q for q in face)+'\n')
 return {'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'tris':sum(len(x[1]) for x in g),'bytes':path.stat().st_size,'parts':items,'bounds_mm':[np.min(vs,axis=0).round(4).tolist(),np.max(vs,axis=0).round(4).tolist()]}
if __name__=='__main__':
 j={k:export(k) for k in ['Near','Far']};(root/'proof/geometry.json').write_text(json.dumps(j,indent=2)+'\n');print({k:(r['tris'],r['bytes'],r['bounds_mm'],len(r['parts']))for k,r in j.items()})
