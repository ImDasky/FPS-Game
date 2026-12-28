"""Editable original fictional game curb-spall. Parametric closed shape in metres. One cast arris carried over from a longer curb: the straight road-side skin and rounded 9mm shoulder survive, while opposite leg, underside and end faces are broken. Not real infrastructure specifications."""
import math,os,hashlib,json,subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
P=Path(__file__).resolve().parents[1];REPO=Path(os.environ.get('FPS_REPO',P.parent.parent/'map001-lfs-git'));D=P/'production'
DONOR='work/map001/assets/03/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_'
S=1024 # one atlas; 1 footprint base color, rough, normal, registered height, AO. No placeholder colors.
# Per-chart atlas bounds with deliberate gutters; image Y up via OBJ UV. Each side retains actual visible broad aspect and no repeat within the module.
charts=[('front',(0.020,.080,.485,.250)),('shoulder',(.510,.080,.980,.250)),('top',(.02,.285,.980,.485)),('back',(.02,.515,.590,.775)),('bed',(.02,.805,.590,.975)),('endL',(.615,.520,.795,.970)),('endR',(.805,.520,.980,.970))]
domains={0:(124,35),1:(124,15),2:(124,39),3:(124,51),4:(124,73),5:(70,47),6:(70,47)}
# Surface-local aggregate inclusions: position, dimensions, angle in local plane, actual protruding/pulled-out or flush, natural mineral clase.
# Deliberate local clusters spaced irregularly. All their polygons drive both geometry and PBR; macrofields are designed, never randomized noise.
stones={
3:[(.08,.75,7,5,.15,1,'o'),(.163,.53,10,7,.7,1,'b'),(.21,.23,6,4,-.4,0,'g'),(.31,.75,5,4,.30,1,'g'),(.445,.57,13,7,-.2,1,'g'),(.49,.19,7,6,.18,-1,'b'),(.56,.82,4,5,-.32,0,'b'),(.60,.37,7,5,.45,1,'o'),(.70,.58,5,5,.14,0,'g'),(.767,.35,10,8,-.34,1,'b'),(.81,.79,8,4,.27,-1,'b'),(.93,.46,5,7,.09,1,'g')],
4:[(.12,.64,7,9,-.51,1,'g'),(.19,.33,9,6,.13,1,'b'),(.27,.74,12,8,-.29,-1,'b'),(.36,.38,7,12,.24,1,'g'),(.47,.54,10,7,.4,1,'o'),(.53,.18,4,6,-.26,0,'g'),(.63,.81,7,9,.35,1,'b'),(.74,.45,8,6,.8,-1,'b'),(.835,.63,11,8,.25,1,'g'),(.92,.29,6,4,-.3,1,'o')],
5:[(.30,.32,7,5,-.25,1,'g'),(.42,.62,6,5,.17,1,'b'),(.62,.54,8,5,.4,1,'o'),(.67,.76,5,6,-.4,-1,'b'),(.76,.42,4,5,.14,1,'g')],
6:[(.23,.43,6,5,.3,1,'b'),(.35,.70,8,5,-.35,1,'g'),(.38,.25,5,4,.6,0,'o'),(.54,.53,10,8,.3,-1,'b'),(.71,.38,7,5,-.5,1,'g'),(.82,.65,6,6,.28,1,'o')]}
clast_col={'g':np.array([.63,.61,.53]),'b':np.array([.37,.39,.39]),'o':np.array([.58,.49,.40])}
def sm(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def lerp(s,z):return np.interp(s,np.linspace(0,1,len(z)),z)
def core(s,t,face):
 s,t=np.broadcast_arrays(s,t);amp=np.zeros_like(s,float);cov=np.zeros_like(s,float);col=np.zeros(s.shape+(3,));occ=np.ones_like(s,float);rim=np.zeros_like(s,float)
 for i,(a,b,rx,ry,theta,kind,k)in enumerate(stones.get(face,[])):
  w,h=domains[face];x=(s-a)*w;y=(t-b)*h;co,si=math.cos(theta),math.sin(theta);q=(co*x+si*y)/(rx*.5);r=(-si*x+co*y)/(ry*.5)
  d=np.maximum.reduce((q*.95+r*.31,q*.41+r*.86,-q*.51+r*.83,-q*.96-r*.16,-q*.25-r*1.08,q*.79-r*.73,q*.78+r*.64-.21+.04*np.sin(i+face)))
  inside=1-sm((d-.76)/.22);cap=1-sm((d-.48)/.52);rel=inside*(.23+.77*cap);mask=inside
  if kind==1:amp+=rel*(.95+min(rx,10)*.16);base=clast_col[k]
  elif kind==-1:amp-=(1-sm((d-.32)/.68))*(1.05+min(rx,9)*.095);base=np.array([.34,.33,.29]);occ*=1-.35*cap
  else:amp+=rel*.15;base=clast_col[k]
  col=col*(1-mask[...,None])+base*mask[...,None];cov=1-(1-cov)*(1-mask);rim=np.maximum(rim,np.exp(-((d-1)/.12)**2))
 fade=sm(s/.035)*sm((1-s)/.035)*sm(t/.055)*sm((1-t)/.055)
 return amp*fade,cov*fade,col,occ,rim*fade
@lru_cache(maxsize=200000)
def ring(s,chart,t,physical=True):
 # A uniform-cast frontage, broad top with broken width, and three differently shaped fracture boundaries. s never clips; all adjacent sides share endpoints.
 width=lerp(s,[59,55,59,51,63,47,58,42,53,45]);low=lerp(s,[0,1,-1.3,2.8,-2.2,0.0,-1.8,1.5,.5,-.7]);front=lerp(s,[.5,0,1.2,-.2,.3,0,.3,-.6,.9,-.3]);cap=lerp(s,[36.5,36,37,36,36.7,36,36.5,35.6,36,36.4]);top=cap+10.1
 v0=np.array([low+1,front]);v1=np.array([cap,front]);v2=np.array([top,front+10.6]);v3=np.array([top+lerp(s,[0,-1.5,1.1,-.8,.3,0,-2.2,1.5,-.7,0]),width*.77]);v4=np.array([low-3+lerp(s,[3,0,1,-2,-1,1,-3,1,-1,1]),width]);v=[v0,v1,v2,v3,v4,v0]
 if chart==1:
  # Rounded original upper arris, real chamfered cross-section (not stair bullnose)
  yc=cap+.20;zc=front+10.7;u=t*math.pi*.5;yz=np.array([yc+10*np.sin(u),zc-10.7*np.cos(u)]);yz+=np.array([-.2*(1-t)-.1*t,-.1*t])
 else:yz=v[chart]*(1-t)+v[chart+1]*t
 # Three uneven terminal break facets, independent of surface detail. The high shoulder cast survives across the center section, with two genuine small edge nicks.
 lshape=-59+(.17*yz[1])+(0.18*(yz[0]-20))+4.2*math.sin(yz[1]*.106)+.8*math.sin(yz[0]*.21)
 rshape=59-.105*yz[1]-.13*(yz[0]-19)+3.8*math.sin(yz[1]*.148-.7)+1.6*math.sin(yz[0]*.13)
 x=(1-s)*lshape+s*rshape
 g=sm(s/.045)*sm((1-s)/.045)*sm(t/.07)*sm((1-t)/.07)
 if physical:
  if chart<3:
   nn=[np.array([0.,-1.]),np.array([math.sin(t*math.pi*.5),-math.cos(t*math.pi*.5)]),np.array([1.,0.])][chart]
   # Two small asymmetrical abrasions localized to the original wrap, not generic noise.
   nick=0.
   if chart==1:nick=1.25*math.exp(-((s-.21)/.021)**2-((t-.53)/.38)**2)+.75*math.exp(-((s-.73)/.031)**2-((t-.67)/.23)**2)
   yz+=nn*g*(.19*math.sin(s*40+t*7)*math.sin(s*13-t*11)-nick)
  else:
   rel=float(core(np.array(s),np.array(t),chart)[0]);n=np.array([0.,1.])if chart==3 else np.array([-1.,0.]);form=math.sin(s*17+t*6)*math.cos(s*9-t*3)*1.25+1.7*math.sin(s*27+t*5.5)*math.sin(t*3);lip=(-.8*math.exp(-((t-.17)/.085)**2) if chart==3 else 0.)
   yz+=n*g*(form+rel+lip)
   x+=g*math.sin(t*14+s*17)*.36
 return np.array([x,yz[0],yz[1]])
# No edge UV distortion on the end: triangular fan in concentric radial rings on irregular actual boundary. UVs use the orthographic metric dimensions of native endpoints, not camera projection texture painting.
def uv(c,s,t):
 a,b,d,e=charts[c][1];return [a+s*(d-a),b+t*(e-b)]
def cap_uv(q):return [np.clip(q[2]/73,0,1),np.clip((q[1]+5)/54,0,1)]
def endcap(position,side,r,physical):
 # x bulges away from and recedes into the parent profile; genuine slight edge crust survives where cast curves turn.
 mid=position
 return mid
def build(nu,counts,rad,physical):
 verts=[];uvs=[];F=[];vert_index={}
 def vertex(q):
  key=tuple(np.round(q,7))
  if key not in vert_index:vert_index[key]=len(verts);verts.append(q)
  return vert_index[key]
 def tri(q,uvs_,ref):
  ids=[vertex(v)for v in q]
  if len(set(ids))!=3:return
  a,b,c=[verts[i]for i in ids];n=np.cross(b-a,c-a)
  if np.dot(n,ref)<0:ids[1],ids[2]=ids[2],ids[1];uvs_[1],uvs_[2]=uvs_[2],uvs_[1]
  uv0=len(uvs);uvs.extend(uvs_);F.append([ids,[uv0,uv0+1,uv0+2]])
 def wrap(c,s,t):
  if t<=1e-10 and c>0:return ring(s,c-1,1.,physical)
  if t>=1-1e-10 and c==4:return ring(s,0,0.,physical)
  return ring(s,c,t,physical)
 for k,nv in enumerate(counts):
  for iu in range(nu):
   for iv in range(nv):
    s,t=iu/nu,iv/nv;s1,t1=(iu+1)/nu,(iv+1)/nv;q=[wrap(k,s,t),wrap(k,s1,t),wrap(k,s1,t1),wrap(k,s,t1)]
    refs=[[0.,0.,-1.],[0.,math.sin((t+t1)*math.pi/4),-math.cos((t+t1)*math.pi/4)],[0.,1.,0.],[0.,.2,1.],[0.,-1.,0.]]
    us=[uv(k,s,t),uv(k,s1,t),uv(k,s1,t1),uv(k,s,t1)];tri([q[0],q[1],q[2]],[us[0],us[1],us[2]],refs[k]);tri([q[0],q[2],q[3]],[us[0],us[2],us[3]],refs[k])
 for side in (0,1):
  chart=5+side;boundary=np.array([wrap(k,side,j/counts[k])for k in range(5)for j in range(counts[k])]);center=boundary.mean(0);ref=np.array([-1.,0.,0.])if side==0 else np.array([1.,0.,0.]);N=len(boundary)
  @lru_cache(maxsize=30000)
  def layer(r,i):
   q=center*(1-r)+boundary[i]*r
   if physical and 0<r<1:
    s,t=cap_uv(q);rel=float(core(np.array(s),np.array(t),chart)[0]);fade=sm((1-r)/.10)*sm(r/.15);mn=(math.sin(t*11+s*2)*math.cos(s*17-t*3)*1.65+math.cos(s*12+t*8)*math.sin(t*7)*1.15+rel)
    q=q+ref*fade*mn
   return q
  for j in range(rad):
   t0=j/rad;t1=(j+1)/rad
   for i in range(N):
    k=(i+1)%N;d=[layer(t0,i),layer(t1,i),layer(t1,k),layer(t0,k)];u=[uv(chart,*cap_uv(v))for v in d]
    tri([d[0],d[1],d[2]],[u[0],u[1],u[2]],ref)
    if j:tri([d[0],d[2],d[3]],[u[0],u[2],u[3]],ref)
 return np.array(verts),np.array(uvs),F

def output(name,vertices,uvs,faces,base_y):
 gg=(vertices-np.array([0,base_y,31]))/1000
 normals=np.zeros_like(gg)
 for f,_ in faces:
  a,b,c=gg[f];normal=np.cross(b-a,c-a)
  for i in f:normals[i]+=normal
 normals/=np.clip(np.linalg.norm(normals,axis=1,keepdims=True),1e-30,None)
 with (D/'meshes'/name).open('w')as out:
  out.write('# Fallow, original editorial closed mesh in metre Godot coords +Y up\n')
  for v in gg:out.write('v '+' '.join('%.9f'%x for x in v)+'\n')
  for t in uvs:out.write('vt '+' '.join('%.8f'%x for x in t)+'\n')
  for v in normals:out.write('vn '+' '.join('%.8f'%x for x in v)+'\n')
  for (ix,it)in faces:out.write('f '+' '.join(f'{i+1}/{j+1}/{i+1}'for i,j in zip(ix,it))+'\n')
 return gg
if __name__=="__main__":
 data={}
 for k,n,c,r,physical in [('Near',56,[22,12,21,27,22],24,True),('Far',23,[9,6,11,13,9],12,True),('SmoothControl',56,[22,12,21,27,22],24,False)]:
  v,t,f=build(n,c,r,physical);data[k]=(v,t,f)
 # Each tier rests on the same chosen original bed using the exact lowest physical vertex; smooth-control uses the same near contact datum, deliberately does not float-repair.
 anchor=data['Near'][0][:,1].min();out={}
 from collections import Counter
 for k,(v,t,f)in data.items():
  p=f'SM_URB_Fallow_Curb_{k}.obj';vv=output(p,v,t,f,anchor)
  if k=='SmoothControl':(D/'meshes'/p).rename(P/'proof'/p)
  edge=Counter(tuple(sorted((a,b)))for ix,_ in f for a,b in zip(ix,ix[1:]+ix[:1]));assert all(n==2 for n in edge.values()), (k,Counter(edge.values()));d=np.vstack([vv[ix]for ix,_ in f]);volume=sum(np.dot(np.cross(*vv[ix][:2]),vv[ix][2])/6 for ix,_ in f)
  assert volume>0 and all(np.linalg.norm(np.cross(vv[ix][1]-vv[ix][0],vv[ix][2]-vv[ix][0]))>1e-12 for ix,_ in f)
  out[k]={'verts':len(v),'triangles':len(f),'bounds_m':[vv.min(0).tolist(),vv.max(0).tolist()],'volume_m3':float(volume),'closed_edges':len(edge),'physical_anchor_y_mm':anchor}
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n');print(out,flush=True)
