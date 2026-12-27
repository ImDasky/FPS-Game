"""COMBER. Original, smooth, tumbled fragments of fictional beverage containers, inert game dressing.
Author in metres, +Y up, XY/UV not used as a substitute for glass volume. Generates two actual native mesh tiers.
Profiles below are decorative art sections, not real product drawings or instructions for making broken objects.
"""
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np,math,json
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1];out=P/'production/meshes';out.mkdir(parents=True,exist_ok=True);(P/'proof').mkdir(exist_ok=True)
# radius,height,section wall thickness at longitudinal stations, in mm; centered curved path for each fragment, not a planar shard.
parts=[
dict(n='AmberHeel',finish='Amber',profile=[[18,0,4.0],[22,0.1,4.5],[26,0.7,4.6],[30.2,2.4,4.1],[31.85,4.7,3.5],[32.7,8.5,2.8],[32.9,14.8,2.35]],span=1.29,x=-49,z=-16,rot=[81,-20,-8],skew=.095,notch=[.32,.69,.15],phase=.8,bevel=.72,grid=[27,19]),
dict(n='SeafoamFinish',finish='Seafoam',profile=[[10.7,0,1.65],[10.9,2.7,1.7],[11.5,4.5,1.85],[11.9,5.1,2.25],[13.3,5.9,3.15],[13.7,6.9,3.6],[13.55,8.1,3.45],[12.4,8.8,2.4],[11.3,9.25,1.82]],span=1.30,x=10,z=-41,rot=[-98,28,8],skew=-.12,notch=[-.38,.27,.11],phase=1.5,bevel=.52,grid=[27,27]),
dict(n='OliveShoulder',finish='Olive',profile=[[31.1,0,2.05],[30.5,3.4,2],[29.4,6.6,2.2],[27.7,10,2.3],[25.4,13.2,2.45],[23.1,15.5,2.4],[20.7,18.2,2.35]],span=.77,x=38,z=8,rot=[97,31,9],skew=.23,notch=[-.47,.63,.11],phase=4.3,bevel=.61,grid=[23,15]),
dict(n='FlintPanel',finish='Flint',profile=[[35.15,0,1.9],[35.21,3.1,1.97],[35.16,6.2,2.02],[35.09,9,1.92],[35.10,12,1.98]],span=.65,x=-23,z=23,rot=[-86,-22,11],skew=-.18,notch=[.21,.72,.14],phase=5.8,bevel=.49,grid=[20,13]),
dict(n='HoneyFoot',finish='Amber',profile=[[24.3,0,3.7],[26.1,.18,4.15],[28.2,.55,4.13],[29.8,1.55,3.8],[30.5,3.85,3.15]],span=.48,x=39,z=-27,rot=[110,-23,-3],skew=.23,notch=[-.17,.50,.105],phase=3.2,bevel=.58,grid=[17,13]),
]
def unit(v):return v/max(np.linalg.norm(v),1e-15)
class Form:
 def __init__(self,k):
  self.k=k;pr=np.array(k['profile']);self.prof=PchipInterpolator(np.linspace(-1,1,len(pr)),pr);self.der=self.prof.derivative();self.Rot=Rotation.from_euler('xyz',k['rot'],degrees=True).as_matrix()
 def calc(self,u,v):
  k=self.k;f=k['phase'];center,width,depth=k['notch']
  # Rounded asymmetrical outlines with one local interruption, avoiding fractal noise or equal triangular pieces.
  U=u*np.sqrt(max(.30,1-(.34+.09*math.sin(f+u))*v*v))+.16*k['skew']*math.sin(v*math.pi)+k['skew']*v
  V=v*np.sqrt(max(.32,1-(.22+.095*math.cos(f+v))*u*u))+.13*u*(1-.35*v*v)+.055*math.sin(math.pi*(u+.22))*(1-v*v)
  lower=max(0.,-v);V+=depth*math.exp(-((u-center)/width)**4)*lower**2
  # A single shallow missing bite along each main remnant interrupts the even, candy-like silhouette of R3. No spiky or functional edges.
  if k['n']=='OliveShoulder':
   U-=max(0,u)**3.5*float(np.interp(v,[-1,-.79,-.56,-.36,-.12,.10,.38,.61,1],[.008,.032,.173,.214,.092,.035,.018,.008,0]))
   V+=max(0,-v)**3*.12*max(0,1-((u-.42)/.34)**2)
  if k['n']=='AmberHeel':
   U+=max(0,-u)**3.8*float(np.interp(v,[-1,-.63,-.35,-.10,.15,.34,.62,1],[0,.025,.119,.062,.025,.009,0,0]))
  if k['n']=='SeafoamFinish': # Preserve an actual swept piece of the original bottle annular lip over its centre.
   t=(v+1)*.5;top=.998-.18*abs(u-.02)**1.62-.026*max(0.,u);bottom=-.89+.12*u+depth*math.exp(-((u-center)/width)**4)
   V=bottom+(top-bottom)*t+.026*math.sin(math.pi*t)*u
  rr,h,tt=self.prof(V);dr,dh,_=self.der(V);a=k['span']*U
  # Broad, barely perceptible original optical-vessel mould waviness, not speckled normals.
  rr+=.045*math.sin(2.8*a+f)*math.cos(2.0*V-.5*f)
  # A vessel's near-straight neck bore does not repeat the reverse curvature of its outside rolled finish.
  # R2's symmetric offset pinched through itself at that lip; R3's inner and outer radial curves are monotone in height.
  if k['n']=='SeafoamFinish':
   bore=9.55+.11*V+.045*math.cos(1.8*a);outer=rr+.70*tt;tt=outer-bore;rr=.5*(bore+outer);normal=np.array([math.sin(a),0.,math.cos(a)])
  else:normal=unit(np.array([math.sin(a)*dh,-dr,math.cos(a)*dh]))
  # True crescent-shaped optical losses in two selected irregular break lands only. The opposite sides of both pieces and all three other bodies remain undisturbed.
  if k['n']=='OliveShoulder':
   uedge=max(0,min(1,(u-.48)/.52))
   scallop=.85*uedge**1.4*math.exp(-((v+.40+.22*(u-.72))/.22)**2)+.37*uedge**1.4*math.exp(-((v+.01-.13*(u-.72))/.125)**2)
   tt-=scallop;rr-=.42*scallop
  if k['n']=='AmberHeel':
   ledge=max(0,min(1,(-u-.30)/.70))
   scallop=.72*ledge**1.6*math.exp(-((v+.26-.23*(u+.7))/.22)**2)+.29*ledge**1.5*math.exp(-((v-.03)/.14)**2)
   tt-=scallop;rr-=.33*scallop
  c=np.array([rr*math.sin(a),h,(rr*math.cos(a)-k['profile'][len(k['profile'])//2][0])])*.001;return c,normal,.0005*tt
 def sample(self,near):
  nu,nv=self.k['grid'];nu=nu if near else max(7,nu//3);nv=nv if near else max(6,nv//3)
  div=(8 if near else 4) if self.k['n'] in ['OliveShoulder','AmberHeel'] else (6 if near else 3);vtx=[];faces=[];faceuv=[];uv={}
  def add(p):idx=len(vtx);vtx.append(p);return idx
  def tri(a,b,c,U):faces.append((a,b,c));faceuv.append(U)
  def quad(a,b,c,d,A,B,C,D):tri(a,b,c,[A,B,C]);tri(a,c,d,[A,C,D])
  grids=[{},{}];meta={}
  for j,y in enumerate(np.linspace(-1,1,nv+1)):
   for i,x in enumerate(np.linspace(-1,1,nu+1)):
    pos,no,half=self.calc(x,y);meta[(i,j)]=(x,y,pos,no,half)
    for side,sgn in [(0,1),(1,-1)]:grids[side][i,j]=add(pos+sgn*half*no)
  def pal(i,j):return (.025+.948*i/nu,.055+.675*j/nv)
  for j in range(nv):
   for i in range(nu):
    ids=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
    for side,g in enumerate(grids):
     order=ids if not side else list(reversed(ids));quad(*[g[a]for a in order],*[pal(*a) for a in order])
  loop=[(i,0) for i in range(nu)]+[(nu,j)for j in range(nv)]+[(i,nv)for i in range(nu,0,-1)]+[(0,j)for j in range(nv,0,-1)];npnt=len(loop);prev=[grids[0][k]for k in loop]
  for h in range(1,div+1):
   q=h/div*math.pi;ring=[]
   for idx,key in enumerate(loop):
    if h==div:ring.append(grids[1][key]);continue
    i,j=key;x,y,pos,nrm,half=meta[key];U=unit(self.calc(x+.0002,y)[0]-self.calc(x-.0002,y)[0]);V=unit(self.calc(x,y+.0002)[0]-self.calc(x,y-.0002)[0]);outward=unit(U*((i==nu)-(i==0))+V*((j==nv)-(j==0)));outward=unit(outward-np.dot(outward,nrm)*nrm)
    # The rounded, translucent cut edge is part of the mesh, with asymmetric fillet radius along its contour.
    bead=self.k['bevel']*.001*(.90+.12*math.sin(idx/npnt*math.pi*4+self.k['phase']))
    # Partial freshened fracture is a short planar land with softened arrises, not a uniformly elliptical bullnose.
    chip=0.
    if self.k['n']=='OliveShoulder':chip=max(0,x)**4*max(0,1-((y+.28)/.83)**4)
    if self.k['n']=='AmberHeel':chip=max(0,-x)**4*max(0,1-((y+.15)/.61)**4)
    lip=bead*((1-chip)*math.sin(q)+chip*.33*min(1,math.sin(q)/.44))
    ring.append(add(pos+nrm*half*math.cos(q)+outward*lip))
   for i in range(npnt):
    n=(i+1)%npnt;s=.025+.948*i/npnt;t=.025+.948*(i+1)/npnt;y0=.795+.175*(h-1)/div;y1=.795+.175*h/div;quad(prev[n],prev[i],ring[i],ring[n],(t,y0),(s,y0),(s,y1),(t,y1))
   prev=ring
  vs=np.array(vtx)@self.Rot.T;vs[:,0]+=self.k['x']/1000;vs[:,2]+=self.k['z']/1000
  return vs,faces,faceuv

def metrics(vs,faces,uvs):
 f=np.asarray(faces);a,b,c=vs[f[:,0]],vs[f[:,1]],vs[f[:,2]];cross=np.cross(b-a,c-a);A=np.linalg.norm(cross,axis=1);no=np.zeros_like(vs)
 for k in range(3):np.add.at(no,f[:,k],cross)
 no/=np.maximum(np.linalg.norm(no,axis=1)[:,None],1e-14)
 edge=Counter(tuple(sorted((i,j)))for a,b,c in f for i,j in [(a,b),(b,c),(c,a)]);direct=Counter((i,j)for a,b,c in f for i,j in [(a,b),(b,c),(c,a)]);U=np.asarray(uvs);du,dv=U[:,1]-U[:,0],U[:,2]-U[:,0];area=np.abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0]);vol=np.einsum('ij,ij->',a,np.cross(b,c))/6
 st={'triangles':len(f),'vertices':len(vs),'volume_cm3':round(float(vol*1e6),6),'open_or_nonmanifold':sum(n!=2 for n in edge.values()),'wrong_orientation_edges':sum(n!=1 or direct[j,i]!=1 for (i,j),n in direct.items()),'degenerate_faces':int(np.sum(A<1e-12)),'degenerate_uv':int(np.sum(area<1e-10)),'bounds_m':[vs.min(0).tolist(),vs.max(0).tolist()],'floor_contacts_0p15mm':int(np.sum(vs[:,1]<.00015))}
 assert st['open_or_nonmanifold']==0 and st['wrong_orientation_edges']==0 and st['degenerate_faces']==0 and st['degenerate_uv']==0 and vol>0,st
 return st,no

def write_obj(path,vs,faces,uvs,ns):
 # Native Godot imports this exact mesh; edge atlas charts have independent UV corners but normals deliberately join the rolled cap.
 idx={};uvlist=[]
 for tri in uvs:
  for p in tri:
   p=tuple(round(a,9) for a in p)
   if p not in idx:idx[p]=len(uvlist)+1;uvlist.append(p)
 with path.open('w')as o:
  o.write('# COMBER | original, inert rounded town glass | metres Y up\n')
  for q in vs:o.write('v %.8f %.8f %.8f\n'%tuple(q))
  for q in uvlist:o.write('vt %.9f %.9f\n'%q)
  for q in ns:o.write('vn %.8f %.8f %.8f\n'%tuple(q))
  o.write('s 1\n')
  for f,t in zip(faces,uvs):
   o.write('f '+' '.join(f'{i+1}/{idx[tuple(round(a,9)for a in s)]}/{i+1}'for i,s in zip(f,t))+'\n')
def build():
 from support import seat,center_mass
 stats={};offsets={};poses={};support={}
 for tier in ['Near','Far']:
  stats[tier]={}
  for k in parts:
   ob=Form(k);vs,faces,uvs=ob.sample(tier=='Near')
   if tier=='Near':
    rot,center,diag=seat(vs,faces);poses[k['n']]=(rot,center);support[k['n']]=diag
   rot,center=poses[k['n']];vs=(vs-center)@rot.T+center
   rest=float(np.min(vs[:,1]));vs[:,1]-=rest;st,normals=metrics(vs,faces,uvs);write_obj(out/(tier+'_'+k['n']+'.obj'),vs,faces,uvs,normals);st['author_Y_seat_offset_m']=rest;st['glass_family']=k['finish'];stats[tier][k['n']]=st
 (P/'proof/support-geometry.json').write_text(json.dumps(support,indent=2)+'\n');(P/'proof/form-metrics.json').write_text(json.dumps(stats,indent=2)+'\n');print({k:sum(x['triangles']for x in v.values())for k,v in stats.items()})
if __name__=='__main__':build()
