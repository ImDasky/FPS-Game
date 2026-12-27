"""A-WINDOW_FRAME-002 Souter R3: new work inspired by this project's own surviving R2 frame image, NOT recovered R2.
Single genuine monolithic precast clerestory opening, with formed stepped face, graded projecting sill, rounded
arris and full-depth back/socket. Sample the existing licensed Concrete040 16-bit actual height under its same UV.
The 2m x 300mm receiving wall is a fixture; no glazings, controls or operational building equipment implied."""
from pathlib import Path
import sys,hashlib,math,json
from PIL import Image
import numpy as np
p,nat,h,jp=map(Path,sys.argv[1:5]);nat.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256((p/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
assert hashlib.sha256(h.read_bytes()).hexdigest()=='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508'
sys.path.insert(0,str(p));import part_io as io
Z=np.asarray(Image.open(h));assert Z.dtype==np.uint16 and Z.shape==(2048,2048)
W=1.60;H=.80
# Inset of left/right, bottom and top individually; Z; true corner radius; displacement envelope weight.
P=[(.003,.003,.003,.000,.008,0),(0,0,0,.003,.008,0),(0,0,0,.294,.008,0),(-.003,-.004,-.003,.303,.0085,0),(-.007,-.008,-.006,.309,.009,0),(-.007,-.008,-.006,.317,.010,0),(-.005,-.006,-.004,.320,.010,0),(-.002,-.002,-.001,.322,.011,0),(.027,.026,.030,.322,.0125,.45),(.032,.031,.035,.321,.014,.65),(.036,.034,.038,.318,.0155,.8),(.040,.038,.042,.312,.017,1),(.061,.047,.054,.274,.018,1),(.092,.063,.077,.207,.018,1),(.123,.082,.102,.143,.014,.86),(.131,.087,.110,.129,.012,.38),(.135,.089,.113,.124,.011,.05),(.137,.090,.115,.122,.010,0),(.143,.095,.119,.122,.009,0),(.144,.096,.120,.120,.009,0),(.144,.096,.120,.010,.009,0),(.142,.094,.118,.003,.009,0),(.139,.091,.115,0,.009,0)]
def route(v,far):
 x,b,t,z,rad,_=v;x1=W-x;y1=H-t
 quarter=3 if far else 8;lg=10 if far else 52;sm=5 if far else 25
 # Exactly matching corner/straight stations for every section. No zero-length edges.
 C=[(x1-rad,b+rad,-math.pi/2),(x1-rad,y1-rad,0),(x+rad,y1-rad,math.pi/2),(x+rad,b+rad,math.pi)]
 path=[]
 for k,(cx,cy,a) in enumerate(C):
  for j in range(quarter+1):
   th=a+math.pi*.5*j/quarter;path.append([cx+rad*math.cos(th),cy+rad*math.sin(th)])
  cx2,cy2,a2=C[(k+1)%4];last=path[-1];nx=cx2+rad*math.cos(a2);ny=cy2+rad*math.sin(a2);cnt=sm if k%2==0 else lg
  for i in range(1,cnt):f=i/cnt;path.append([last[0]+f*(nx-last[0]),last[1]+f*(ny-last[1])])
 def smooth(q):q=max(0.,min(1.,q));return q*q*(3.-2.*q)
 return np.array([(xx,yy,z+.028*smooth((.143-yy)/.100)*smooth((z-.123)/.170)) for xx,yy in path])
def height(u,v):
 x=(u%1)*2048;y=((1-v)%1)*2048;i=int(x)%2048;j=int(y)%2048;a=x-int(x);b=y-int(y)
 return ((1-a)*(1-b)*Z[j,i]+a*(1-b)*Z[j,(i+1)%2048]+(1-a)*b*Z[(j+1)%2048,i]+a*b*Z[(j+1)%2048,(i+1)%2048])/65535.
def generate(far):
 if far:rr=[P[k] for k in [0,1,2,4,5,7,8,10,11,12,13,14,16,17,18,19,20,22]]
 else:
  rr=[]
  for k,v in enumerate(P):
   rr.append(v)
   if k in [8,11,12,13,14]:
    nxt=P[k+1];dist=math.dist(v[:4],nxt[:4]);n=max(1,int(math.ceil(dist/.011)))
    for j in range(1,n):rr.append(tuple((1-j/n)*a+j/n*b for a,b in zip(v,nxt)))
 raw=np.array([route(v,far) for v in rr]);K,N,_=raw.shape
 lens=np.array([np.linalg.norm(np.roll(row,-1,axis=0)-row,axis=1) for row in raw])
 sx=np.array([np.r_[0,np.cumsum(x[:-1])] for x in lens])
 # Anchored optical photo: two real 2m nominal material repeats around ~4.6m developed length (2.06–2.44m depending
 # on depth). Exactly wraps a continuous photo at the start instead of a conspicuous colour reset at one corner.
 U=.239+2*sx/lens.sum(axis=1)[:,None]
 ss=np.mean(np.linalg.norm(np.roll(raw,-1,axis=0)-raw,axis=2),axis=1);V=.412+np.r_[0,np.cumsum(ss[:-1])]/2.
 actual=raw.copy();depth=[]
 for k,q in enumerate(rr):
  if not q[-1]:continue
  for j in range(N):
   norm=np.cross(raw[k,(j+1)%N]-raw[k,(j-1)%N],raw[(k+1)%K,j]-raw[(k-1)%K,j]);norm/=np.linalg.norm(norm)
   amt=.0064*q[-1]*(height(U[k,j],V[k])-40804/65535);actual[k,j]+=norm*amt;depth.append(amt)
 m=io.Mesh()
 for k in range(K):
  l=(k+1)%K
  for j in range(N):
   g=(j+1)%N
   pts=[actual[k,j],actual[k,g],actual[l,g],actual[l,j]];uv=[(U[k,j],V[k]),(U[k,g]+(2 if g==0 else 0),V[k]),(U[l,g]+(2 if g==0 else 0),V[l]+(ss.sum()/2 if l==0 else 0)),(U[l,j],V[l]+(ss.sum()/2 if l==0 else 0))]
   for a,b,c in ((0,1,3),(1,2,3)) if (k+j)%2 else ((0,1,2),(0,2,3)):
    m.tri(pts[a],pts[b],pts[c],2,[uv[a],uv[b],uv[c]])
 return m,{'loops':K,'stations_per_loop':N,'shape_samples':len(depth),'signed_deviation_p01_p99_mm':list(np.percentile(np.array(depth)*1000,[1,99])),'physical_broad_repeat_m_extents':list(np.array([min(lens.sum(axis=1)),max(lens.sum(axis=1))])/2)}
io.OUT=nat;res=[]
for far in (False,True):
 m,r=generate(far);n='SM_URB_SouterSplayedPrecast'+('_LOD1' if far else '')+'_002.obj';obj=m.save(n);f=nat/n
 with f.open('rb') as a:a.readline();rem=a.read()
 f.write_bytes(b'# Original newly authored Souter R3 cast reveal, not an old R2 file. Y-up room +Z.\n'+rem);r.update(obj);r['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();r['bytes']=f.stat().st_size;res.append(r)
jp.write_text(json.dumps({'asset':'A-WINDOW_FRAME-002','revision':'R3 newly authored, not recovered historical R2','cast':'1.6x0.8m footprint seated in 0.30m host; genuine sloped reveals and formed sills; both LODs editable','authentic_original_16bit_2k_sha256':hashlib.sha256(h.read_bytes()).hexdigest(),'inputs':'CC0 ambientCG Concrete040; original authored casting geometry, not a scan of a particular frame.','products':res},indent=2)+'\n')
print([(a['triangles'],a['signed_deviation_p01_p99_mm']) for a in res])
