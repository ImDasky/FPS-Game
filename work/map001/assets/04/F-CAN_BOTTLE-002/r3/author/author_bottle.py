"""Original fictional washhouse refill prop. First/native editable representation is
human-readable Wavefront OBJ in metres. Y-up, -Z forward. Single external opaque PBR.
No commercial image, scan or trademark. All dimensions are for a virtual dressing prop.
"""
from pathlib import Path
import numpy as np,math,collections,json,hashlib,sys,random
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1];P=D/'production';MSH=P/'meshes';TEX=P/'textures';pi=math.pi
# longitudinal mm, vertical radius, lateral radius, lateral centre, vertical centre
profile=np.array([[-97,16.8,34.6,0,0],[-96,18.6,36.2,0,0],[-93.8,20.2,39.5,0,0],[-90,21.0,41,0,0],[-80,21.8,42.3,0,.05],[-48,22.8,43.1,.2,.10],[0,22.7,42.5,-.20,.4],[38,22.1,40.7,-1,.70],[49,21.5,38.5,-2,.90],[58,19.3,35.0,-4.4,1.1],[67,15.8,28.8,-7.3,1.35],[75,12.1,19.1,-10.8,1.6],[80,10.0,11.9,-13.7,1.70],[83,9.45,9.9,-14.5,1.75],[87,9.45,9.65,-14.6,1.75]],float)
def spow(v,e):return math.copysign(abs(v)**e,v) if abs(v)>1e-12 else 0.
def ga(x,a,s):return math.exp(-((x-a)/s)**2)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Monotone, limited-tangent radius/offset profiles produce an actual smooth shoulder
# between the unchanged section stations; no operator changes the heel or the paper.
xxp=profile[:,0];dpr=np.diff(profile[:,1:],axis=0)/np.diff(xxp)[:,None]
tpr=np.zeros_like(profile[:,1:]);tpr[0]=dpr[0];tpr[-1]=dpr[-1]
for i in range(1,len(xxp)-1):
 h0,h1=xxp[i]-xxp[i-1],xxp[i+1]-xxp[i];w1=2*h1+h0;w2=h1+2*h0
 for c1 in range(4):
  d0,d1=dpr[i-1,c1],dpr[i,c1]
  tpr[i,c1]=(w1+w2)/(w1/d0+w2/d1) if d0*d1>0 else 0.
def profile_at(x):
 linear=np.array([np.interp(x,xxp,profile[:,k]) for k in range(1,5)])
 if not 40<x<83:return linear
 i=int(np.clip(np.searchsorted(xxp,x)-1,0,len(xxp)-2));step=xxp[i+1]-xxp[i];t=(x-xxp[i])/step
 sm=(2*t*t*t-3*t*t+1)*profile[i,1:]+(t*t*t-2*t*t+t)*step*tpr[i]+(-2*t*t*t+3*t*t)*profile[i+1,1:]+(t*t*t-t*t)*step*tpr[i+1]
 q=smooth((x-40)/6)*smooth((83-x)/2);return linear*(1-q)+sm*q
UNDENTED=False
def shape(x,theta):
 c,s=math.cos(theta),math.sin(theta);rr,bb,cz,cy=profile_at(x)
 # Shoulder smoothly changes from wide injection-blown footprint to circular finish.
 exp=.64+.36*smooth((x-52)/32);power=2/exp
 radial=(abs(c)**power+abs(s)**power)**(-1/power);rrc=c*radial;rrs=s*radial
 dy=rr*rrc;dz=bb*rrs
 # A real radiused standing heel and shallow return (not a painted outline).
 heel_bead=1.20*ga(x,-88.6,1.75)-.58*ga(x,-84.9,1.60)
 dy+=rrc*heel_bead;dz+=rrs*heel_bead
 # Two contemporary molded anti-slip recesses, running along opposed flanks. The
 # channels terminate smoothly clear of heel/shoulder; the upper paper does not cover them.
 a=abs((theta+pi)%(2*pi)-pi);flank=.98+.075*math.sin((x+37)/39);gate=smooth((x+78)/13)*smooth((48-x)/12)
 groove=gate*(-1.70*ga(a,flank,.097)+.34*ga(a,flank+.142,.075))
 dy+=rrc*groove;dz+=rrs*groove
 # One oblique true heel dent from pressure, not random roughening over the bottle.
 az=dz/max(bb,1e-9);idx=x-(-51.8+17.5*az);front=max(0,c)**1.6
 dent=front*(7.8*ga(idx,0,7.2)+3.3*ga(idx,4,15.4))*(.65+.35*ga(az,-.24,.90))
 lip=front*(1.95*ga(idx,-10,3.8)+1.20*ga(idx,13.5,4.2))*ga(az,-.12,.88)
 # Two shallow molded grip scallops on shoulder sides, fading before the label.
 recess0=1.1*ga(x,46.5,2.2)+1.0*ga(x,54.8,2)
 recess1=.70*ga(x,46.5,3.15)+.64*ga(x,54.8,2.95);w_sh=smooth((x-40)/5)
 recess=((1-w_sh)*recess0+w_sh*recess1)*abs(s)**4
 # Raised opposing die parting interfaces and local rubbed heel.
 seam=.20*ga(c,0,.087)*(1-smooth((x-74)/9));dz+=math.copysign(seam-recess,s) if s else 0
 # Front label receiver is a broad shallow inset. Don't carve the resin off the sides.
 pad=smooth((x+40)/8)*smooth((44-x)/7)*smooth((.78-abs(az))/.13)*max(0,c)**.6
 dy-=dent if not UNDENTED else 0.;dy+=(lip if not UNDENTED else 0.)-.55*pad
 # A modest bottom resting flat, rather than standing on a mathematically sharp point.
 if c<0:dy=max(dy,-.92*rr)
 return np.array([x,cy+dy,cz+dz])*.001
near_x=[-97,-96,-93.8,-91,-89.8,-88.6,-87.3,-84.9,-82,-77,-73,-69,-65,-61,-57,-53,-49,-45,-41.5,-38,-34,-30,-26,-20,-14,-8,0,8,16,24,32,39,44.5,46.5,49,52.5,54.8,57.5,61,66,71,75,78,80,82,84,87]
near_x=sorted(near_x+[47.8,50.8,56.1,59.2,62.7,64.3,67.7,69.3,72.4,73.7,76.3,77.1,79.1,81.05])
far_x=[-97,-94,-88.6,-85,-76,-66,-58,-51,-44,-38,-30,-20,-8,8,24,39,46.5,54.8,62,70,76,80,83,87]
# Shared atlas: positive UV y points toward image top. Packed zones do not overlap.
def bodyuv(x,t):return (.018+.964*(x+101)/194,.049+.328*((t+pi)/(2*pi)))
def labeluv(x,z):return (.024+.952*(x+38)/77,.597+.373*(-z+.64)/1.28)
def capuv(t,frac):return (.025+.95*(t+pi)/(2*pi),.417+.113*frac)
def unit(n):return n/max(1e-15,np.linalg.norm(n))
class Mesh:
 def __init__(self):self.V=[];self.U=[];self.faces=[];self.group=[];self.comp=[]
 def vert(self,p,comp):i=len(self.V);self.V.append(np.array(p,float));self.comp.append(comp);return i
 def face(self,ids,tex,g):
  assert len(ids)==len(tex)==3;idx=[]
  for uv in tex:idx.append(len(self.U));self.U.append(uv)
  self.faces.append((ids,idx));self.group.append(g)
 def q(self,ids,tex,g,flip=False):
  splits=[(0,1,3),(1,2,3)] if flip else [(0,1,2),(0,2,3)]
  for tt in splits:self.face([ids[i] for i in tt],[tex[i] for i in tt],g)
def build(lod):
 L=Mesh();n=48 if lod=='Near' else 24;xs=near_x if lod=='Near' else far_x;ths=[-pi+2*pi*j/n for j in range(n)]
 if lod=='Far':
  # Preserve the exact material-sheet outline from near at the 2.5 m tier switch.
  ths[n//2-3]=-5*2*pi/48;ths[n//2+3]=5*2*pi/48
 uval=lambda j:ths[j] if j<n else pi
 ring=[]; layers=[]; ring_angles=[]
 def centered(x,frac,rx=0):
  # Shallow concave base recess coordinates. Ratio scales an actual shaped ring.
  return np.array([x,0.,0.])*.001,frac
 for xx,f in [(-95.3,.28),(-95.7,.68),(-96.7,.93)]+[(x,1.) for x in xs]+[(87.05,.65),(87.06,.20)]:
  xsource=-97.0 if len(ring)<3 else min(xx,87)
  local=[]
  # Densify only the near shoulder. Before/after this band the original cage stays exact.
  angles=[-pi+2*pi*k/(2*n) for k in range(2*n)] if lod=='Near' and 49<=xx<=80 else ths
  ring_angles.append(angles)
  for k,t in enumerate(angles):
   po=shape(xsource,t);po[0]=xx*.001
   if f!=1:
    center=np.array([xx*.001,(1.75 if xx>86 else 0)*.001,(-14.6 if xx>86 else 0)*.001]);po=center+(po-center)*f
   local.append(L.vert(po,'body'))
  ring.append(local);layers.append(xx)
 # Side UV seam is on the underside, out of the readable upper label field.
 for i,(a,b) in enumerate(zip(ring,ring[1:])):
  na,nb=len(a),len(b);aa,ab=ring_angles[i],ring_angles[i+1];x0,x1=layers[i],layers[i+1]
  if na!=nb:
   # One graded 1:2 junction on either side of the shoulder, stitches every edge.
   if na*2==nb:
    for j in range(na):
     jj=(j+1)%na;k=2*j;l=(k+1)%nb;m=(k+2)%nb;u0=aa[j];u1=aa[j+1] if j+1<na else pi;um=.5*(u0+u1)
     ids=[a[j],a[jj],b[m],b[l],b[k]];uv=[bodyuv(x0,u0),bodyuv(x0,u1),bodyuv(x1,u1),bodyuv(x1,um),bodyuv(x1,u0)]
     for tri in [(0,1,3),(1,2,3),(0,3,4)]:L.face([ids[t] for t in tri],[uv[t] for t in tri],'body')
   else:
    assert na==nb*2
    for j in range(nb):
     jj=(j+1)%nb;k=2*j;l=(k+1)%na;m=(k+2)%na;u0=ab[j];u1=ab[j+1] if j+1<nb else pi;um=.5*(u0+u1)
     ids=[a[k],a[l],a[m],b[jj],b[j]];uv=[bodyuv(x0,u0),bodyuv(x0,um),bodyuv(x0,u1),bodyuv(x1,u1),bodyuv(x1,u0)]
     for tri in [(0,1,4),(1,3,4),(1,2,3)]:L.face([ids[t] for t in tri],[uv[t] for t in tri],'body')
   continue
  for j in range(na):
   k=(j+1)%na;tt=aa[j];tk=aa[j+1] if j+1<na else pi
   if i<3: y0=.020+.018*i/3;y1=.020+.018*(i+1)/3; tex=[(.02+.96*j/na,y0),(.02+.96*(j+1)/na,y0),(.02+.96*(j+1)/na,y1),(.02+.96*j/na,y1)]
   elif i>=len(ring)-3: y0=.557+.012*(i-(len(ring)-3));y1=y0+.008;tex=[(.02+.96*j/na,y0),(.02+.96*(j+1)/na,y0),(.02+.96*(j+1)/na,y1),(.02+.96*j/na,y1)]
   else:tex=[bodyuv(x0,tt),bodyuv(x0,tk),bodyuv(x1,tk),bodyuv(x1,tt)]
   L.q([a[j],a[k],b[k],b[j]],tex,'body',(i+j)%2==1)
 # Close two small concentric end cups, keeping editable radial rings for clean shading.
 for baseNodes,end,sgn,xc,yc,zc in [(ring[0],'heel',-1,-95.20,0,0),(ring[-1],'neck',1,87.07,1.75,-14.6)]:
  c=L.vert([xc*.001,yc*.001,zc*.001],'body')
  for j in range(n):
   k=(j+1)%n; ids=[c,baseNodes[k],baseNodes[j]] if sgn==-1 else [c,baseNodes[j],baseNodes[k]]
   tx=[(.51,.543),(.51+.007*math.cos(ths[k]),.543+.006*math.sin(ths[k])),(.51+.007*math.cos(ths[j]),.543+.006*math.sin(ths[j]))]
   L.face(ids,tx,'body')
 # Nonworking closed cap, lobed die grip with a rounded top rim and recessed lid.
 cn=64 if lod=='Near' else 32;ct=[-pi+2*pi*j/cn for j in range(cn)]
 cp=[(82.45,9.2,0),(82.55,10.7,0),(83.10,11.18,0),(84.1,11.23,0),(84.5,10.45,0),(85,11.25,.25),(86.0,11.36,1.0),(95.6,11.34,1),(96.4,11.26,.6),(97.1,11.10,0),(97.55,10.45,0),(97.65,9.55,0),(97.32,8.8,0),(97.21,6.15,0),(97.36,2.6,0)]
 if lod=='Far':cp=[cp[i] for i in [0,1,3,6,7,9,12,14]]
 else:cp=[cp[i] for i in [0,1,3,4,5,6,7,8,9,10,12,14]]
 cap=[]
 for i,(xx,rad,factor) in enumerate(cp):
  group=[]
  for t in ct:
   rib=.59*factor*(.5+.5*math.cos(16*t))**1.80
   group.append(L.vert(np.array([xx,1.75+(rad+rib)*math.cos(t),-14.6+(rad+rib)*math.sin(t)])*.001,'cap'))
  cap.append(group)
 for i in range(len(cp)-1):
  for j in range(cn):
   k=(j+1)%cn;t=-pi+2*pi*j/cn;t2=-pi+2*pi*(j+1)/cn
   L.q([cap[i][j],cap[i][k],cap[i+1][k],cap[i+1][j]],[capuv(t,i/(len(cp)-1)),capuv(t2,i/(len(cp)-1)),capuv(t2,(i+1)/(len(cp)-1)),capuv(t,(i+1)/(len(cp)-1))],'cap')
 for ids,xx,sign in [(cap[0],82.42,-1),(cap[-1],97.37,1)]:
  center=L.vert(np.array([xx,1.75,-14.6])*.001,'cap')
  for j in range(cn):
   k=(j+1)%cn;face=[center,ids[k],ids[j]] if sign<0 else [center,ids[j],ids[k]];L.face(face,[(.5,.476),(.5+.08*math.cos(ct[k]),.476+.038*math.sin(ct[k])),(.5+.08*math.cos(ct[j]),.476+.038*math.sin(ct[j]))],'cap')
 # The front paper occupies the same native ring grid as the face it covers.
 # Independent top/back skins preserve the .125 mm paper; only the lower right corner peels.
 labxs=[i for i,x in enumerate(xs) if -38<=x<=39]; half=5 if n==48 else 3
 labangles=list(range(n//2-half,n//2+half+1));Ltop=[];Lback=[];lUV=[]
 for ii,i in enumerate(labxs):
  xx=xs[i]
  for jj,j in enumerate(labangles):
   t=ths[j];p=shape(xx,t)
   du=shape(min(87,xx+.1),t)-shape(max(-97,xx-.1),t);dt=shape(xx,t+.001)-shape(xx,t-.001);nrm=unit(np.cross(dt,du))
   z=(2*jj/(len(labangles)-1)-1);au=(xx+38)/77
   q=max(0,1-(1-au)/.26-(z+1)/.75);peel=.00315*q*q if not UNDENTED else 0.
   # A controlled seat above the host. The actual paired winding is inspected independently.
   c=p+nrm*(.00021+peel); az=t/ths[n//2+half]*.64
   Ltop.append(L.vert(c+nrm*.0000625,'label'));Lback.append(L.vert(c-nrm*.0000625,'label'))
   lUV.append(labeluv(xx,az))
 nj=len(labangles);ni=len(labxs); idx=lambda i,j:i*nj+j
 for i in range(ni-1):
  for j in range(nj-1):
   ids=[idx(i,j),idx(i,j+1),idx(i+1,j+1),idx(i+1,j)]
   L.q([Ltop[k] for k in ids],[lUV[k] for k in ids],'label',((labxs[i]+3+labangles[j])%2==1))
   inv=ids[::-1];L.q([Lback[k] for k in inv],[(.52+(lUV[k][0]-.5)*.2,.585+(lUV[k][1]-.79)*.022) for k in inv],'label',((labxs[i]+3+labangles[j])%2!=1))
 loop=[idx(0,j) for j in range(nj)]+[idx(i,nj-1) for i in range(1,ni)]+[idx(ni-1,j) for j in range(nj-2,-1,-1)]+[idx(i,0) for i in range(ni-2,0,-1)]
 for j,a in enumerate(loop):
  b=loop[(j+1)%len(loop)];L.q([Ltop[a],Lback[a],Lback[b],Ltop[b]],[(.27,.574),(.27,.578),(.30,.578),(.30,.574)],'labelrim')
 # Rotate into a shallow natural lateral rest, then use lowest geometry as exact ground pivot.
 V=np.array(L.V); an=math.radians(5.0);cy=np.cos(an);sy=np.sin(an);yy=V[:,1].copy();zz=V[:,2].copy(); V[:,1]=cy*yy-sy*zz;V[:,2]=sy*yy+cy*zz;V[:,1]-=V[:,1].min()
 N=np.zeros_like(V);edge=collections.Counter();GC={};turn={}
 for (f,uv),g in zip(L.faces,L.group):
  cr=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]);assert np.linalg.norm(cr)>2e-13,(g,f)
  for z in f:N[z]+=cr
  for j in range(3):edge[tuple(sorted((f[j],f[(j+1)%3])))]+=1
  turn[g]=turn.get(g,0.0)+float(V[f[0]]@cr)/6
 assert set(edge.values())=={2},collections.Counter(edge.values())
 # OBJ allows one UV tuple to be shared across many corners. Weld identical UVs
 # at the stored seven decimal precision (unchanged positions/normals/triangle UVs).
 unique_uv=[];uv_ix={};uv_remap=[]
 for p in L.U:
  k=tuple(round(float(x),7) for x in p)
  if k not in uv_ix:uv_ix[k]=len(unique_uv);unique_uv.append(k)
  uv_remap.append(uv_ix[k])
 L.faces=[(f,[uv_remap[k] for k in us]) for f,us in L.faces];L.U=unique_uv
 N=[unit(v) for v in N];refs=[]
 # Split the two sides of the 0.125 mm paper rim from its skin normals. A shared
 # interpolated normal here points along the face and flips on the fine side triangles.
 for (f,uu),component in zip(L.faces,L.group):
  if component=='labelrim':
   ix=len(N);N.append(unit(np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])));refs.append([ix,ix,ix])
  else:refs.append(f)
 out=['# ORIGINAL native editable metres; Godot +Y up -Z forward. Empty inert ground dressing.','o washhouse_bottle_'+lod]+['v %.8f %.8f %.8f'%tuple(v) for v in V]+['vt %.7f %.7f'%uv for uv in L.U]+['vn %.7f %.7f %.7f'%tuple(v) for v in N]+['s 1']
 # Never split into extra Godot surfaces by OBJ groups; components are recorded using comments.
 last=''
 for (f,u),g,nref in zip(L.faces,L.group,refs):
  if g!=last:out.append('# component '+g);last=g
  out.append('f '+' '.join(f'{v+1}/{t+1}/{normind+1}' for v,t,normind in zip(f,u,nref)))
 ff=(D/'proof'/'UndentedControl.obj') if UNDENTED else MSH/f'SM_URB_WashhouseRefill_002_{lod}.obj';ff.write_text('\n'.join(out)+'\n')
 return {'tier':lod,'obj':ff.name,'sha256':hashlib.sha256(ff.read_bytes()).hexdigest(),'bytes':ff.stat().st_size,'vertices':len(V),'triangles':len(L.faces),'component_triangles':dict(collections.Counter(L.group)),'component_vertices':dict(collections.Counter(L.comp)),'closed_edges_incidence':list(sorted(set(edge.values()))),'bbox_mm':list((V.max(0)-V.min(0))*1000),'signed_volumes_mm3':{k:v*1e9 for k,v in turn.items()},'contact_vertices_below_0p4mm':int((V[:,1]<.0004).sum()),'original_clip':'all coordinates for fictional static prop only'}
if __name__=='__main__':
 rows=[build(t) for t in ['Near','Far']];UNDENTED=True;negative=build('Near');UNDENTED=False;(D/'proof/source-meshes.json').write_text(json.dumps({'asset':'F-CAN_BOTTLE-002','source':'original parameterized SI mesh; OBJ authoritative editable export','tiers':rows,'nonproduction_control':negative},indent=2)+'\n');print(rows)
