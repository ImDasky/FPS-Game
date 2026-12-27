"""D-SIDEWALK-006 / Larkspur Court. Editable game geometry: existing R4 approach and bedding,
original patched second panel, cast-in recess, removable aggregate lid with two actual blind pockets.
Requires the registered source scan and the exact R4 near/far donor GLBs. Y up, -Z down street."""
from pathlib import Path
import argparse, collections, hashlib, json, math, struct
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
root=Path(__file__).resolve().parents[1]
CX,CT=1.13,2.96
HX,HT=.3275,.3735
slotx,slott=.025,.0085
slots=[(-.208,-.248),(.208,.248)]
dpm=4096/1.8000000715
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def vv(x,t,h):return tuple(round(float(q),7) for q in (x,h,-t))
def sm(x):
 x=float(np.clip(x,0,1));return x*x*(3-2*x)
class Mesh:
 def __init__(self,name):self.name=name;self.pos={};self.v=[];self.uv=[];self.idx=[];self.tags=[];self.group=[];self.ns=[];self.flat=[]
 def tri(self,vs,group,tp,ns=None,ut=None):
  vs=tuple(tuple(round(float(k),7)for k in v)for v in vs);n=np.cross(np.subtract(vs[1],vs[0]),np.subtract(vs[2],vs[0]))
  l=np.linalg.norm(n)
  if l<1e-12:raise ValueError((group,'zero area',vs))
  keys=[]
  for k,v in enumerate(vs):
   if ut:u=ut[k]
   elif tp=='lid':u=(.5+(v[0]-CX)*dpm/1752,.5+(-v[2]-CT)*dpm/1952)
   elif tp=='lid-edge':
    if abs(n[0])>=abs(n[2]):u=(.4+(-v[2]-CT)*dpm/1752,.16+(v[1]-.090)*dpm/1952)
    else:u=(.5+(v[0]-CX)*dpm/1752,.17+(v[1]-.09)*dpm/1952)
   elif abs(n[1])>=max(abs(n[0]),abs(n[2])):u=(v[0]/1.4,-v[2]/1.4)
   elif abs(n[0])>=abs(n[2]):u=(-v[2]/1.4,v[1]/1.4)
   else:u=(v[0]/1.4,v[1]/1.4)
   u=tuple(round(float(a),7)for a in u);key=(v,u,tp,tuple(ns[k]) if ns else None,group)
   if key not in self.pos:
    self.pos[key]=len(self.v);self.v.append(v);self.uv.append(u);self.ns.append(np.zeros(3));self.flat.append(tuple(ns[k])if ns else None)
   i=self.pos[key];self.ns[i]+=n;keys.append(i)
  self.idx.append(keys);self.tags.append(group)
 def q(self,a,b,c,d,g,tp):
  self.tri((a,b,c),g,tp);self.tri((a,c,d),g,tp)
 def trace(self,list_r,g,types):
  for k,(ra,rb)in enumerate(zip(list_r,list_r[1:]+list_r[:1])):
   for i in range(len(ra)):
    j=(i+1)%len(ra);self.q(ra[i],ra[j],rb[j],rb[i],g,types[k])
 def save(self,d):
  p=d/(self.name+'.obj')
  with p.open('w')as f:
   f.write('# Editable Map001 game surface, signed metres / +Y, -Z. Do not weld section boundaries.\no '+self.name+'\n')
   for v in self.v:f.write('v %.7f %.7f %.7f\n'%v)
   for q in self.uv:f.write('vt %.7f %.7f\n'%q)
   for nd,fix in zip(self.ns,self.flat):
    n=nd/(np.linalg.norm(nd)or 1.) if fix is None else np.asarray(fix);f.write('vn %.7f %.7f %.7f\n'%tuple(n))
   tag=None
   for fs,lab in zip(self.idx,self.tags):
    if lab!=tag:tag=lab;f.write('g '+tag+'\n')
    f.write('f '+' '.join(f'{i+1}/{i+1}/{i+1}' for i in fs)+'\n')
  p0=np.array(self.v);fc=np.array(self.idx);v,ids=np.unique(p0,axis=0,return_inverse=True);faces=ids[fc];edges=np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]));ee,inv,ct=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True);orient=np.bincount(inv,weights=np.where(edges[:,0]<edges[:,1],1.,-1.));tri=p0[fc];vol=np.sum(tri[:,0]*np.cross(tri[:,1],tri[:,2]))/6
  return dict(bytes=p.stat().st_size,sha256=sha(p),triangles=len(self.idx),physical_vertices=len(v),open_edges=int(np.sum(ct==1)),overused_edges=int(np.sum(ct>2)),orientation_conflicts=int(np.sum(orient!=0)),signed_volume_m3=float(vol),bounds_m=[p0.min(0).tolist(),p0.max(0).tolist()],groups=list(dict.fromkeys(self.tags)))
def glb(path):
 data=path.read_bytes();l=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+l]);off=28+l
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];ty={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']];d={'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']];return np.frombuffer(data,dtype=ty,count=a['count']*d,offset=off+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,d)
 for p in j['meshes'][0]['primitives']:
  a=p['attributes'];yield acc(a['POSITION']),acc(a['NORMAL']),acc(a['TEXCOORD_0']),acc(p['indices']).reshape(-1,3)
def existing(material,bed,host,tier):
 path=host/f'D-SIDEWALK-001-{tier}.glb';pins={'Near':'412bb670a4c22031628e0ada59b80142c8d0cfca89e2319d23be06cf88eb6e66','Far':'b910a0ce5a396cbe7cde9d10caa74a661e115c63825852fb8f23ca10a838ab75'};assert sha(path)==pins[tier],path;counts=[]
 for k,(vs,nm,uv,fc)in enumerate(glb(path)):
  picked=fc[(vs[fc][:,:,2]>-2.0).all(axis=1)]if k==0 else fc
  for fs in picked:
   m=material if k==0 else bed;m.tri(tuple(vs[fs]),'Preserved_R4_FirstPanel'if k==0 else'Preserved_R4_ThreeBeddingStrips','retained',tuple(tuple(n)for n in nm[fs]),tuple((u,1-v)for u,v in uv[fs]))
  counts.append(len(picked))
 return {'source_sha256':sha(path),'preserved_original_triangles':counts}
def grid(half,n,add):
 # Mandatory real slot and corner boundaries retained exactly; divide *between* them
 # rather than overlaying rows, which otherwise leaves long submillimetre slivers.
 axes=sorted(set(round(float(v),8) for v in [-half,half,*[-half+a for a in [.003,.008,.014,.024]],*[half-a for a in [.003,.008,.014,.024]],*add]))
 vals=[axes[0]]
 for v,w in zip(axes,axes[1:]):
  ct=max(1,round((w-v)/(2*half/n)));vals.extend(np.linspace(v,w,ct+1)[1:])
 return np.round(vals,8)
def boundary(xs,ts):
 return [(x,ts[0]) for x in xs]+[(xs[-1],t)for t in ts[1:]]+[(x,ts[-1])for x in xs[-2::-1]]+[(xs[0],t)for t in ts[-2:0:-1]]
def rounded(nx,nt,hx,ht,rr):
 x=nx*hx;t=nt*ht;dx=max(0.,abs(x)-hx+rr)/rr;dt=max(0.,abs(t)-ht+rr)/rr
 if dx>0 and dt>0:
  x=math.copysign(hx-rr+rr*dx*math.sqrt(max(0.,1-dt*dt/2)),x)
  t=math.copysign(ht-rr+rr*dt*math.sqrt(max(0.,1-dx*dx/2)),t)
 return x,t
def xy(nx,nt,kind,ofs=0):
 if kind=='original':
  return 1.1+nx*(.9+ofs),3.+nt*(.9965+ofs)
 if kind=='patch':
  x,t=rounded(nx,nt,.505+ofs,.588+ofs,.017)
  # A single interrupted saw-cut: the east boundary steps aside at a former chip,
  # the opposing edge remains straight. Intentional fitted construction, not noise.
  x+=sm((nx-.70)/.25)*.021*sm((nt+.65)/.19)*(1-sm((nt+.18)/.22))
  t+=sm((nt-.60)/.36)*.009*math.exp(-((nx+.44)/.24)**2)
  return CX-.002+x,CT-.045+t
 x,t=rounded(nx,nt,HX+ofs,HT+ofs,min(.014+ofs*.24,.021));return CX+x,CT+t
def shape(b,k,off,y):
 out=[]
 for nx,nt in b:
  x,t=xy(nx,nt,k,off);h=y(x,t,nx,nt)if callable(y)else y;out.append(vv(x,t,h))
 return out
def lower_or_top(x,t,*a):
 dist=min(abs(t-2.0035),abs(3.9965-t));return .100-.0016*(1-min(1.,dist/.008))
def height(x,t):
 sx=(.5+(x-CX)*dpm/1752)*1752-.5;sy=(.5-(t-CT)*dpm/1952)*1952-.5
 i,j=int(math.floor(sx)),int(math.floor(sy));a,b=sx-i,sy-j
 return (H[j,i]*(1.-a)*(1.-b)+H[j+1,i]*(1.-a)*b+H[j,i+1]*a*(1.-b)+H[j+1,i+1]*a*b)
def build(tier,host):
 global H
 H=gaussian_filter(ORIGINAL_H,3.7 if tier=="Near" else 12.5,mode="nearest")
 nx,nt=(91,105) if tier=='Near' else(25,27)
 xs=grid(HX,nx,[v for a,b in slots for v in [a-slotx,a+slotx]])
 ts=grid(HT,nt,[v for a,b in slots for v in [b-slott,b+slott]])
 base=boundary(xs,ts);lid_b=[(x/HX,t/HT)for x,t in base]
 # A real pavement fragment cannot afford the lid's fine grid on each straight metal edge.
 # Separate sparse profiles retain corner radii, saw offsets and fixed terminal geometry.
 ax=np.unique(np.r_[np.linspace(-1,1,9 if tier=='Near'else 5),[-.992,-.976,-.953,-.72,-.44,-.22,.72,.953,.976,.992]])
 at=np.unique(np.r_[np.linspace(-1,1,11 if tier=='Near'else 5),[-.993,-.975,-.955,-.65,-.55,-.46,-.18,-.07,.04,.955,.975,.993]])
 b=boundary(ax,at)
 ms={s:Mesh(s+'-'+tier) for s in ['CastField','SeatedJoints','OldPatch','GalvanizedRim','RemovableAggregate','LidSockets']}
 keep=existing(ms['CastField'],ms['SeatedJoints'],host,tier)
 # Outside heritage panel abuts the real R4 first panel/bedding with canon half-joints.
 oa=shape(b,'original',0,-.030);ob=shape(b,'original',0,lower_or_top)
 oc=shape(b,'original',-.009,.100);pa=shape(b,'patch',.005,.0997);pb=shape(b,'patch',.0032,.0977);pc=shape(b,'patch',.0032,-.030)
 ms['CastField'].trace([oa,ob,oc,pa,pb,pc],'R4SecondPanel_ActualRepairCut',['exterior','top','top','beveled-cut','cut','bottom'])
 # The subtle saw joint is properly bedded, never a dark hole to the sky.
 ms['SeatedJoints'].trace([shape(b,'patch',.00315,-.027),shape(b,'patch',.00315,.0952),shape(b,'patch',-.001,.0952),shape(b,'patch',-.001,-.027)],'Bedded_SawJoint',['outer','bed','inner','bottom'])
 po=shape(b,'patch',-.0011,.049);pt=shape(b,'patch',-.0011,.0984);pbt=shape(b,'patch',-.0045,.09918)
 fi=shape(b,'lid',.01020,.09895);fr=shape(b,'lid',.00910,.0979);fb=shape(b,'lid',.00910,.049)
 ms['OldPatch'].trace([po,pt,pbt,fi,fr,fb],'Bonded_Repair_Annulus',['outer','bevel','top','bevel','inner','bottom'])
 # Narrow zinc rim wraps a genuinely stepped under-seat, not a material stripe.
 R=ms['GalvanizedRim']
 R.trace([shape(b,'lid',.00895,.054),shape(b,'lid',.00895,.0982),shape(b,'lid',.00760,.09932),shape(b,'lid',.00320,.09932),shape(b,'lid',.00205,.09815),shape(b,'lid',.00205,.07160),shape(b,'lid',-.009,.07160),shape(b,'lid',-.009,.067),shape(b,'lid',.0068,.067),shape(b,'lid',.0068,.054)],'Rebated_CastIn_Rim',['outside','outerbevel','flat-top','innerbevel','return','seat','lowerreturn','underlip','flange','bottom'])
 # Sleeve floor is visible only in a sectional/de-lidded check. Static, not usable infrastructure.
 bed=ms['SeatedJoints'];hs=shape(b,'lid',.014,.052)
 for i in range(len(hs)):
  j=(i+1)%len(hs);u,v=hs[i],hs[j];a=vv(u[0],-u[2],.048);c=vv(v[0],-v[2],.048)
  bed.tri((u,v,vv(CX,CT,.052)),'Recess_Base','top');bed.q(a,c,v,u,'Recess_Base','edge');bed.tri((c,a,vv(CX,CT,.048)),'Recess_Base','bottom')
 lid=ms['RemovableAggregate'];slots_set={};zgrid={};ww=[];rect=[]
 for j,t in enumerate(ts):
  for i,x in enumerate(xs):
   w,k=xy(x/HX,t/HT,'lid')
   feather=sm(min(HX-abs(x),HT-abs(t))/.013)
   dz=float(np.clip((height(w,k)-29759)/13400,-1.,1.))*.0023*feather
   top=.0983-.00155*(1-sm(min(HX-abs(x),HT-abs(t))/.005))+dz
   zgrid[i,j]=vv(w,k,top);ww.append(dz)
 def cellslot(i,j):
  xc=(xs[i]+xs[i+1])/2;tc=(ts[j]+ts[j+1])/2
  return any(abs(xc-a)<slotx and abs(tc-bb)<slott for a,bb in slots)
 def at(i,j,low):
  p=zgrid[i,j];return vv(p[0],-p[2],.0852)if low else p
 for j in range(len(ts)-1):
  for i in range(len(xs)-1):
   low=cellslot(i,j);ii=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];v=[at(*q,low)for q in ii]
   lid.q(*v,'Precast_Lid_WithTwoBlindLiftingSlots','slotfloor'if low else'lid')
   if low:rect.append([i,j])
   if low:
    for k,(di,dj)in enumerate([(0,-1),(1,0),(0,1),(-1,0)]):
     if not cellslot(i+di,j+dj):
      a,bb=ii[k],ii[(k+1)%4];lid.q(at(*bb,low),at(*a,low),at(*a,False),at(*bb,False),'Precast_Lid_WithTwoBlindLiftingSlots','lid-edge')
 top=[zgrid[int(np.argmin(np.abs(xs-x))),int(np.argmin(np.abs(ts-t)))]for x,t in base]
 h1=shape(lid_b,'lid',0,.0947);h2=shape(lid_b,'lid',-.0007,.072);h3=shape(lid_b,'lid',-.0014,.0716)
 for k,(fromr,tor)in enumerate(zip([top,h1,h2],[h1,h2,h3])):
  for i in range(len(top)):
   j=(i+1)%len(top);lid.q(fromr[j],fromr[i],tor[i],tor[j],'Precast_Lid_WithTwoBlindLiftingSlots','lid-edge')
 for i in range(len(h3)):
  j=(i+1)%len(h3);lid.tri((h3[j],h3[i],vv(CX,CT,.0716)),'Precast_Lid_WithTwoBlindLiftingSlots','lid')
 # The two removable handhold liners are visible components of the *lid*, never of the fixed rim.
 # Rounded-rectangle zinc returns and dark real pockets; the upper lip remains physically recessed
 # below the neighboring gravel even at the lowest scanned spot. Native de-lidded QA hides both.
 ls=ms['LidSockets'];ba=boundary(np.array([-1.,-.974,-.92,-.70,0,.70,.92,.974,1.]),np.array([-1.,-.95,-.78,-.52,0,.52,.78,.95,1.]))
 if tier=='Far':ba=boundary(np.array([-1.,-.91,0,.91,1.]),np.array([-1.,-.74,0,.74,1.]))
 for kk,(xp,tp0)in enumerate(slots):
  def ring(hx,ht,rr,yy):
   ar=[]
   for nu,nv in ba:
    a,c=rounded(nu,nv,hx,ht,rr);ar.append(vv(CX+xp+a,CT+tp0+c,yy))
   return ar
  klo=ring(.02472,.00824,.0031,.08530)
  kup=ring(.02472,.00824,.0031,.09510)
  kturn=ring(.0240,.00749,.0029,.09562)
  kin=ring(.0209,.00490,.0020,.09562)
  kfall=ring(.02045,.00447,.0020,.09495)
  kbot=ring(.02045,.00447,.0020,.08704)
  # Staggered spans avoid coincident surfaces or modeled fake black slots.
  g='BlindPocketLiner_%02d'%(kk+1)
  for ri,(one,two) in enumerate(zip([klo,kup,kturn,kin,kfall],[kup,kturn,kin,kfall,kbot])):
   for i in range(len(one)):
    j=(i+1)%len(one);ls.q(one[i],one[j],two[j],two[i],g,'roundedlip'+str(ri))
  for i in range(len(kbot)):
   j=(i+1)%len(kbot);ls.tri((kbot[i],kbot[j],vv(CX+xp,CT+tp0,.08704)),g,'deepfloor');ls.tri((klo[j],klo[i],vv(CX+xp,CT+tp0,.08530)),g,'bottom')
 logs={name:obj.save(out) for name,obj in ms.items()}
 return {'source':keep,'geometry':logs,'untextured_geometric_relief_mm':[float(np.min(ww)*1000),float(np.max(ww)*1000)],'two_recessed_slots_cells':len(rect),'sample_count':len(zgrid)}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--street',type=Path,required=True,help='Original hash-verified D-SIDEWALK-001 R4 near/far GLBs');ap.add_argument('--out',type=Path,default=root/'production');args=ap.parse_args();out=args.out;out.mkdir(exist_ok=True)
 ORIGINAL_H=np.asarray(Image.open(root/'production/maps/aggregate-height.png'),dtype=np.float64)
 assert sha(root/'production/maps/aggregate-height.png')=='b18889ae270cd378e0b06794a7beaf21d98ddd47b215acd1c053fe3894ef47a4'
 result={t:build(t,args.street)for t in ['Near','Far']};r={'asset':'D-SIDEWALK-006','name':'Larkspur Court R2, narrow frame and separate lifting sockets','note':'New revision of the restarted asset, not recovery of an earlier unpublished build. Two source-modeled removable sleeve fittings and a narrowed perimeter respond to independent R1 evidence; no donor texture is changed. Fixed 1.8 x 4 m, Y-up/-Z travel. Visible lids use authentic source-height geometry, source-map roles, two physically recessed slots and folded/beveled frame. Separate ideal gameplay proxy; purely environmental game assets.','tiers':result}
 (root/'evidence/geometry.json').write_text(json.dumps(r,indent=2)+'\n')
 for tier,k in result.items():
  print(tier,[(key,f['triangles'],f['open_edges'],f['overused_edges'],f['orientation_conflicts'],round(f['signed_volume_m3'],5))for key,f in k['geometry'].items()],k['untextured_geometric_relief_mm'])
 for t in result.values():
  for k in t['geometry'].values():assert k['open_edges']==k['overused_edges']==k['orientation_conflicts']==0 and k['signed_volume_m3']>0,(k['groups'],k['open_edges'],k['overused_edges'],k['orientation_conflicts'])
