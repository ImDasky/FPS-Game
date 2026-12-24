"""Original Rook canteen mug. Closed continuous stoneware shell/loop, authored in mm; no downloaded inputs."""
from __future__ import annotations
import math,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'project/Map001/Props/C-PLATE_CUP_BOTTLE-001'
TAU=2*math.pi
# radius, height around one closed section (underside, exterior, rolled lip, hollow inner bowl).
RAW=[
 (0,3.0),(16,3.0),(21.0,2.8),(24.1,1.9),(25.4,.45),(26.2,0),(28.5,0),(29.6,.55),(30.45,1.55),(30.95,2.70),
 (31.8,4.7),(33,8),(34.1,12),(34.8,15),(35.45,18),(36.05,22),(36.55,26),(36.86,29),(37.15,32),(37.9,41),(38.68,51),
 (39.35,60),(39.62,63),(39.88,67),(40.04,71),(40.13,74),(40.2,77),(40.53,80),(40.84,82.2),(41.00,83.45),
 (40.87,84.50),(40.27,85.40),(39.4,85.92),(38.55,86.05),(37.45,85.9),(36.66,85.30),(36.16,84.25),(35.99,82.9),
 (35.65,77),(35.46,69),(34.85,57),(34.20,46),(33.1,32),(32.0,22),(31.0,16),(29.7,12.9),(27.6,10.6),(24.3,9.0),(19.6,8.1),(13.2,7.7),(0,7.55)]
FAR_KEEP=[0,2,4,5,6,8,10,12,13,15,17,19,21,23,25,27,29,31,33,35,37,39,41,43,45,47,49,50]
def mk(lod):
 N,h=(64,2) if lod=='Near' else (32,1)
 # Preserve the lower and upper mounting-hole endpoints even on the second LOD.
 raw=RAW if lod=='Near' else [RAW[i] for i in FAR_KEEP]
 rows=len(raw); jfirst=lambda y:next(j for j,(r,yy) in enumerate(raw) if yy==y)
 L=(jfirst(15),jfirst(29)); H=(jfirst(60),jfirst(74))
 topidx=max(range(rows),key=lambda j:raw[j][1])
 V=[];F=[];UV=[];pool={}
 def pos(x):
  key=tuple(float(round(a,7)) for a in x)
  if key not in pool:pool[key]=len(V);V.append(np.asarray(key))
  return pool[key]
 def uv(u,v):return (float(u),float(v))
 def tri(inds,uvs):
  if len(set(inds))<3:return
  F.append(tuple(inds)); UV.append(tuple(uvs))
 def point(j,i):
  r,y=raw[j];t=TAU*(i%N)/N;ang=(t+math.pi) % TAU-math.pi
  # A sub-millimetre elliptical slip-cast body and a slightly imperfect lip, not a noisy surface.
  rr=r*(1+.0027*math.cos(2*t+.35))
  edge=min(1,max(0,(y-77)/8))
  yy=y+.10*edge*math.sin(t-.48)
  # Round the mouth of each cast handle root in the body lattice rather than intersecting a tube with a solid mug.
  if abs(ang)<=TAU*h/N+1e-8:
   fac=(abs(ang)/(TAU*h/N))**2
   if j in [H[0],L[0]]:yy+=1.65*fac
   elif j in [H[1],L[1]]:yy-=1.65*fac
  return pos((rr*math.cos(t),yy,rr*math.sin(t)))
 def bodyuv(j,i,jspan):
  vi=point(j,i);p=V[vi]; y=float(p[1])
  if jspan<jfirst(4.7): return uv(.944+.044*p[0]/34,.50+.32*p[2]/34)
  if jspan<topidx:return uv(.02+.58*i/N,.05+.90*y/86.05)
  return uv(.62+.16*i/N,.05+.90*y/86.05)
 for j in range(rows-1):
  for i in range(N):
   if (L[0]<=j<L[1] or H[0]<=j<H[1]) and (i<h or i>=N-h):continue
   a,b,c,d=point(j,i),point(j+1,i),point(j+1,i+1),point(j,i+1)
   q=[bodyuv(j,i,j),bodyuv(j+1,i,j),bodyuv(j+1,i+1,j),bodyuv(j,i+1,j)]
   tri([a,b,c],q[:3]);tri([a,c,d],[q[0],q[2],q[3]])
 def cut(bounds,sy):
  lo,hi=bounds
  ring={point(j,i) for j in range(lo,hi+1) for i in range(-h,h+1) if j in bounds or i in (-h,h)}
  yy=(raw[lo][1]+raw[hi][1])/2.;halfY=(raw[hi][1]-raw[lo][1])/2.
  radius=raw[(lo+hi)//2][0]*math.sin(TAU*h/N)
  def ang(v):
   p=V[v]; t=math.atan2(p[2]/radius,sy*(p[1]-yy)/halfY)%TAU
   return 0. if abs(t-TAU)<1e-8 else t
  ret=sorted(ring,key=ang);return ret, np.array([ang(v) for v in ret])
 upper,angles=cut(H,1); lower,anglesL=cut(L,-1)
 assert len(lower)==len(upper)
 # Closed tube path, merged into both body holes (no intersecting closed shells).
 points=[[(44.65,67.4),(49.0,68.6),(57.4,70.4),(63.0,63.6)],[(63.0,63.6),(73.2,50.3),(62.6,37.0),(53.0,30.1)],[(53,30.1),(48.1,26.6),(42.8,22.8),(39.2,21.8)]]
 cuts=[9,14,8] if lod=='Near' else [4,7,4]
 generated=[]
 for seg,(ctrl,count) in enumerate(zip(points,cuts)):
  P=np.array(ctrl,float)
  for k in range(count+1):
   if seg and k==0:continue
   t=k/count;u=1-t;s=(seg+t)/3
   center=u**3*P[0]+3*u*u*t*P[1]+3*u*t*t*P[2]+t**3*P[3]
   tangent=3*(u*u*(P[1]-P[0])+2*u*t*(P[2]-P[1])+t*t*(P[3]-P[2]));tangent/=np.linalg.norm(tangent)
   normal=np.array([-tangent[1],tangent[0]])
   # More clay at roots; flattened oval section broadens toward the thumb.
   root=math.exp(-(s/.16)**2)+.82*math.exp(-((1-s)/.16)**2)
   hr=4.95+1.25*root+1.02*math.exp(-((s-.25)/.2)**2);zr=5.30+1.25*root
   A=angles*(1-s)+anglesL*s
   ring=[]
   for a in A:
    xy=center+normal*(hr*math.cos(a));ring.append(pos((xy[0],xy[1],zr*math.sin(a))))
   generated.append(ring)
 fupper=[pos((V[a]*.56+V[b]*.44)) for a,b in zip(upper,generated[0])]
 flower=[pos((V[a]*.56+V[b]*.44)) for a,b in zip(lower,generated[-1])]
 loops=[upper,fupper]+generated+[flower,lower];count=len(upper)
 for s in range(len(loops)-1):
  for k in range(count):
   a,b=loops[s][k],loops[s][(k+1)%count];c,d=loops[s+1][(k+1)%count],loops[s+1][k]
   q=[uv(.80+.085*k/count,.04+.92*s/(len(loops)-1)),uv(.80+.085*(k+1)/count,.04+.92*s/(len(loops)-1)),uv(.80+.085*(k+1)/count,.04+.92*(s+1)/(len(loops)-1)),uv(.80+.085*k/count,.04+.92*(s+1)/(len(loops)-1))]
   tri([a,b,c],q[:3]);tri([a,c,d],[q[0],q[2],q[3]])
 # Canonical align face winding across shell/loop, without guessing the opposite endpoint orientation.
 from collections import defaultdict,deque
 edges=defaultdict(list)
 for fi,f in enumerate(F):
  for k in range(3):
   a,b=f[k],f[(k+1)%3];edges[min(a,b),max(a,b)].append((fi,a<b))
 assert all(len(s)==2 for s in edges.values()), {k:len(v) for k,v in edges.items() if len(v)!=2}
 parity={0:False};q=deque([0])
 while q:
  fi=q.popleft();f=F[fi]
  for k in range(3):
   a,b=f[k],f[(k+1)%3];own=a<b;pair=edges[min(a,b),max(a,b)];nf,ng=pair[0] if pair[0][0]!=fi else pair[1]
   flip=parity[fi]^(own==ng)
   if nf in parity:assert parity[nf]==flip
   else:parity[nf]=flip;q.append(nf)
 assert len(parity)==len(F)
 for i,v in parity.items():
  if v:F[i]=F[i][::-1];UV[i]=UV[i][::-1]
 v=np.array(V);f=np.array(F);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:
  F=[x[::-1] for x in F];UV=[x[::-1] for x in UV];f=np.array(F);vol=-vol
 nr=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);norm=np.linalg.norm(nr,axis=1)
 assert np.min(norm)>.0001
 vn=np.zeros_like(v)
 # Corner-angle normals keep irregular valence at the fused handle bounds smooth.
 for fi,face in enumerate(F):
  on=nr[fi]/norm[fi]
  for k,i in enumerate(face):
   a=v[face[(k-1)%3]]-v[i];b=v[face[(k+1)%3]]-v[i]
   angle=math.acos(max(-1,min(1,float(a@b/(np.linalg.norm(a)*np.linalg.norm(b))))));vn[i]+=on*angle
 vn/=np.maximum(np.linalg.norm(vn,axis=1)[:,None],1e-12)
 uvpool={};uvs=[]
 for fn in UV:
  for u in fn:
   k=(round(u[0],7),round(u[1],7))
   if k not in uvpool:uvpool[k]=len(uvs)+1;uvs.append(k)
 out=OUT/'meshes'/('SM_RookMug_'+lod+'.obj')
 with out.open('w',newline='\n') as o:
  o.write('# Original metric native-import Wavefront surface; +Y up, foot seat Y=0.\no RookMug_'+lod+'\n')
  for x,y,z in v*.001:o.write(f'v {x:.8f} {y:.8f} {z:.8f}\n')
  for u,w in uvs:o.write(f'vt {u:.7f} {w:.7f}\n')
  for x,y,z in vn:o.write(f'vn {x:.7f} {y:.7f} {z:.7f}\n')
  for face,uvrow in zip(F,UV):
   o.write('f '+' '.join(f'{i+1}/{uvpool[(round(u[0],7),round(u[1],7))]}/{i+1}' for i,u in zip(face,uvrow))+'\n')
 # Nominal liquid cavity to fill line 3mm below rim, without the handle or ceramic body.
 inner=sorted([(y,r) for r,y in RAW[33:]],key=lambda p:p[0])
 cap=0
 for (y0,r0),(y1,r1) in zip(inner,inner[1:]):
  h=min(y1,83.05)-y0
  if h<=0:continue
  r_end=r0+(r1-r0)*h/(y1-y0)
  cap+=math.pi*h/3*(r0*r0+r0*r_end+r_end*r_end)
 return {'mesh':out.name,'tris':len(F),'vertices':len(v),'edges':len(edges),'closed_edge_incidence_2':True,'connected_shell_faces':len(parity),'euler_characteristic':len(v)-len(edges)+len(F),'signed_ceramic_solid_volume_cm3':round(vol/1000.,3),'envelope_mm':np.ptp(v,axis=0).round(4).tolist(),'pivot_y_min_mm':float(v[:,1].min()),'approx_cavity_ml_3mm_below_lip':round(cap/1000,1),'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
def maps():
 W,H=1024,512
 Y,X=np.mgrid[0:H,0:W];U=(X+.5)/W;Ve=1-(Y+.5)/H
 theta=(U-.02)/.58*TAU; ymm=(Ve-.05)/.9*86.05
 body=U<.61;handle=(U>=.79)&(U<=.90);inside=(U>=.61)&(U<.79);foot=U>.90
 rgb=np.zeros((H,W,3),float);rough=np.zeros((H,W),float)
 # Original celadon exterior; a small controlled glaze-coordinate pooling at the kick and shoulder.
 pool=.54*np.exp(-((ymm-6.5)/2.3)**2)+.18*np.exp(-((ymm-79.)/2.)**2)
 for i,(g,k) in enumerate(zip([66.,105.,99.],[8,7,5])):
  rgb[:,:,i]=g;rgb[:,:,i]-=body*pool*k;rgb[:,:,i]=np.where(inside,[216.,209.,189.][i],rgb[:,:,i]);rgb[:,:,i]=np.where(foot,[170.,139.,108.][i],rgb[:,:,i])
 rough[:]=77;rough[inside]=69;rough[foot]=202
 # Two slipped bands, following the wheel turn, not fabricated high-frequency grime.
 ystripe=ymm-.26*np.sin(theta+.52)-.09*np.sin(2*theta-.6)
 away=abs(np.arctan2(np.sin(theta),np.cos(theta)))
 lower_stop=np.clip((away-.31)/.045,0,1);lower_stop=lower_stop*lower_stop*(3-2*lower_stop)
 ink=(np.clip((2.25-abs(ystripe-77.20))/.22,0,1)*.98+np.clip((.48*lower_stop-abs(ystripe-70.8))/.18,0,1)*.91*lower_stop)*body
 # Deposits are confined to the actual handle-root menisci. No baked shadow or random perimeter wear.
 arc_local=40*np.arctan2(np.sin(theta),np.cos(theta))
 meniscus=np.zeros((H,W))
 for centre in [22.,67.]:
  ell=np.sqrt((arc_local/7.9)**2+((ymm-centre)/7.2)**2)
  meniscus+=np.exp(-((ell-1.035)/.20)**2)*body
 rough-=meniscus*7.
 for i in range(3):rgb[:,:,i]-=meniscus*[4.0,5.0,3.0][i]
 # Reserved transfer blank around the handle. Forward emblem: three hand-drawn reed piers.
 # Original underglaze transfer. Integrate actual pixel coverage of a metric stroke;
 # nearest-pixel integer lines produce a staircase at 8mm mark scale.
 logo=np.zeros((H,W),dtype=float)
 yy,xx=np.where((abs((U-.02)/.58-.75)<.03)&(ymm>39)&(ymm<52));acc=np.zeros(len(xx))
 segs=[((-5.3,45),(-1.3,49.2)),((-1.3,49.2),(3.2,45)),((-5.3,41.9),(-1.3,46.1)),((-1.3,46.1),(3.2,41.9)),((4.1,49.2),(4.1,41.9))]
 for dy in (np.arange(16)+.5)/16:
  for dx in (np.arange(16)+.5)/16:
   px=(((xx+dx)/W-.02)/.58-.75)*249;py=((1-(yy+dy)/H)-.05)/.9*86.05
   dist=np.full(len(xx),np.inf)
   for (ax,ay),(bx,by) in segs:
    vx,vy=bx-ax,by-ay;t=np.clip(((px-ax)*vx+(py-ay)*vy)/(vx*vx+vy*vy),0,1)
    dist=np.minimum(dist,np.hypot(px-ax-t*vx,py-ay-t*vy))
   acc+=(dist<=.470)
 logo[yy,xx]=acc/256.*(220./255.);ink=np.maximum(ink,logo)
 for i,c in enumerate([197.,201.,173.]):rgb[:,:,i]=rgb[:,:,i]*(1-ink)+c*ink
 rough=rough*(1-ink)+72*ink
 # Three confined dimples from aeration near the lower firing shoulder, each under 0.75mm.
 height=np.zeros((H,W),float)
 for theta0,y0,rx,ry,depth in [(4.05,15.7,.42,.33,.041),(4.10,16.8,.28,.23,.029),(4.14,14.8,.35,.32,.032)]:
  dx=(theta-theta0)*40
  g=np.exp(-(dx/rx)**2-((ymm-y0)/ry)**2)*body
  height-=depth*g;rough+=g*11
  for i in range(3):rgb[:,:,i]-=g*7
 # Two bounded concentric wipe arcs on the dry foot from bearing surface contact, not noise over everything.
 footx=(U-.944)/.044*34;footz=(Ve-.5)/.32*34;radius=np.hypot(footx,footz);arc=np.arctan2(footz,footx)
 burn=(np.exp(-((radius-27.3)/.42)**2)+.4*np.exp(-((radius-25.96)/.24)**2))*(.60+.4*np.cos(arc+.4))*foot
 rough-=burn*57
 for i in range(3):rgb[:,:,i]-=burn*13
 # Exposed fired-clay foot only: a narrow dry seating ring encloses a shallow turned
 # ballast underbody. Curved tool passes stop, skip and restart; five localized iron-
 # bearing inclusions erupt through this unglazed cut face. No fake occlusion or
 # repeating texture noise, no new exterior damage and no change to either actual mesh.
 clayheight=np.zeros_like(height);slip=np.zeros_like(height)
 def gauss_arc(theta0,extent):return np.exp(-(np.arctan2(np.sin(arc-theta0),np.cos(arc-theta0))/extent)**4)
 for rr,theta0,ext,depth,width in [(11.9,-1.05,1.45,.052,.48),(15.3,.19,1.50,.065,.40),(19.55,1.65,2.54,.085,.46),(21.98,-.88,1.41,.081,.54),(24.20,1.10,1.35,.062,.43),(28.85,-1.50,2.12,.058,.49),(30.70,.65,2.15,.052,.50)]:
  d=(radius-rr-.16*np.sin(arc-theta0)) / width;profile=np.exp(-d*d)*gauss_arc(theta0,ext)*foot
  clayheight-=depth*profile;slip+=profile
 rough+=slip*7;rub=burn*foot
 for i in range(3):rgb[:,:,i]-=slip*(3.9,4.7,5.5)[i]
 # Underfoot is real ceramic body, not a flat painted stripe; granules are named
 # and spatially isolated, with one broad subdued tonal band around the exposed heel.
 oxides=np.zeros_like(height)
 for cx,cz,rx,rz in [(-14.,10.4,.77,.35),(19.8,8.2,.49,.39),(-9.5,-21.4,.50,.29),(22.8,-17.3,.44,.32),(4.0,28.3,.56,.36),(-27.5,6.2,.40,.31),(26.8,13.1,.51,.28),(26.5,14.1,.27,.22)]:
  gr=np.exp(-((footx-cx)/rx)**2-((footz-cz)/rz)**2)*foot;oxides+=gr;clayheight+=gr*.041
 underband=np.exp(-((radius-29.6)/1.25)**2)*(.75+.25*np.cos(arc-.55))*foot
 rough+=oxides*12-underband*7
 for i in range(3):rgb[:,:,i]-=oxides*(31.,30.,23.)[i]+underband*(6.,9.,10.)[i]
 # The underfoot uses its own planar UV footprint (+X,+Z), so its signed gradient
 # must use the correct physical texel pitches rather than the body's cylindrical arc.
 gy,gx=np.gradient(height,86.05/(.9*H),249/(.58*W))
 fy,fx=np.gradient(clayheight,34/(.32*H),34/(.044*W));gx=np.where(foot,fx,gx);gy=np.where(foot,fy,gy)
 norm=np.stack([-gx,gy,np.ones_like(gx)],2);norm/=np.linalg.norm(norm,axis=2)[:,:,None]
 for n,a in [('BaseColor',np.clip(np.rint(rgb),0,255).astype('uint8')),('Roughness',np.clip(np.rint(rough),0,255).astype('uint8')),('NormalGL',np.clip(np.rint((norm+1)*127.5),0,255).astype('uint8'))]:
  Image.fromarray(a).save(OUT/'textures'/('RookMug_'+n+'.png'),optimize=True)
if __name__=='__main__':
 for d in ['meshes','textures']:(OUT/d).mkdir(parents=True,exist_ok=True)
 out=[mk(q) for q in ('Near','Far')];maps()
 p=HERE.parent/'proof'/'source-built.json';p.parent.mkdir(exist_ok=True);p.write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))
