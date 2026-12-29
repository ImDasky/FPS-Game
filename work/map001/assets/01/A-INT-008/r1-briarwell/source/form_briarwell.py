"""Briarwell real modular 2x3m timber dado with physically stepped field panel and scan-derived plaster.
Photographic source maps are reused, not copied; only actual relief and small fixture here. +Y up, +Z room facing.
Usage: python form_briarwell.py <original plaster height PNG> <native output>.
"""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
P,O=map(Path,sys.argv[1:]);O.mkdir(exist_ok=True,parents=True)
HSH='a0d14e98958dd64b0432478dc36f8c65f1f8687b68734cfc6ddcd03615ad692e'
assert hashlib.sha256(P.read_bytes()).hexdigest()==HSH
H=np.asarray(Image.open(P),dtype=float)/65535
class Mesh:
 def __init__(self,n):self.n=n;self.v=[];self.f=[];self.uv=[];self.sm=[];self.parts=[]
 def part(self,name,v,f,uv,sm):
  v=np.asarray(v,float);f=np.asarray(f,int);uv=np.asarray(uv,float);p=v[f];vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];uv=uv[:,[0,2,1]];vol=-vol
  cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
  assert vol>1e-10 and np.linalg.norm(cross,axis=1).min()>1e-12,(name,vol)
  ed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);_,n=np.unique(np.sort(ed,axis=1),axis=0,return_counts=True);assert (n==2).all(),name
  assert np.array_equal(np.sort(ed[:,0].astype('i8')*len(v)+ed[:,1]),np.sort(ed[:,1].astype('i8')*len(v)+ed[:,0])),name
  q=uv[:,1]-uv[:,0];r=uv[:,2]-uv[:,0];assert np.min(abs(q[:,0]*r[:,1]-q[:,1]*r[:,0]))>1e-14,name
  o=len(self.v);self.v.extend(v.tolist());self.f.extend((f+o).tolist());self.uv.extend(uv.tolist());self.sm.extend(sm);self.parts.append(dict(name=name,triangles=len(f),vertices=len(v),volume_m3=vol,bounds_m=[v.min(0).tolist(),v.max(0).tolist()]))
 def write(self):
  p=O/('SM_URB_Briarwell'+self.n+'_008.obj');u,ix=np.unique(np.round(np.asarray(self.uv).reshape(-1,2),8),axis=0,return_inverse=True)
  with p.open('w') as f:
   f.write('# Original Map001 A-INT-008 editable closed timber and plaster geometry.\n')
   for x in self.v:f.write('v %.8f %.8f %.8f\n'%tuple(x))
   for x in u:f.write('vt %.8f %.8f\n'%tuple(x))
   last=None
   for a,b,s in zip(self.f,ix.reshape(-1,3),self.sm):
    if s!=last:f.write('s '+(str(s) if s else 'off')+'\n');last=s
    f.write('f '+' '.join(f'{x+1}/{y+1}' for x,y in zip(a,b))+'\n')
  return dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),triangles=len(self.f),vertices=len(self.v),parts=self.parts)
def uvproject(v,f,grain='y',offset=(0,0),tile=.8):
 # Wood092 scan grain runs along V; rail grain thus follows real X, stiles and fields Y.
 out=[];v=np.asarray(v);o=np.asarray(offset)
 for ids in f:
  p=v[list(ids)];n=np.cross(p[1]-p[0],p[2]-p[0]);ax=int(np.argmax(abs(n)));g=1 if grain=='y' else 0
  if ax!=g:u=next(a for a in range(3) if a not in [ax,g]);w=g
  else:u,w=[a for a in range(3) if a!=ax]
  out.append(p[:,[u,w]]/tile+o)
 return out
def polygon_tris(p):
 p=np.asarray(p);area=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
 if area<0:p=p[::-1]
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 order=list(range(len(p)));out=[]
 while len(order)>3:
  for i,b in enumerate(order):
   a,c=order[i-1],order[(i+1)%len(order)]
   if cross(p[a],p[b],p[c])<=1e-13:continue
   if any(min(cross(p[a],p[b],p[j]),cross(p[b],p[c],p[j]),cross(p[c],p[a],p[j]))>=-1e-13 for j in order if j not in [a,b,c]):continue
   out.append((a,b,c));order.pop(i);break
  else:raise RuntimeError(order)
 out.append(tuple(order));return p,out
def extrude(m,name,prof,lo,hi,axis,grain=None,phase=(0,0),tile=.8):
 p,tt=polygon_tris(prof);n=len(p)
 def xyz(d,a,b):return (d,a,b) if axis=='x' else (a,d,b)
 v=[xyz(d,u,w) for d in [lo,hi] for u,w in p];f=[]
 for a,b,c in tt:f.extend([(c,b,a),(a+n,b+n,c+n)])
 for i in range(n):
  j=(i+1)%n;f.extend([(i,j,n+j),(i,n+j,i+n)])
 m.part(name,v,f,uvproject(v,f,grain or axis,phase,tile),[0]*len(f))
def simplebox(m,name,x0,x1,y0,y1,z0,z1,tile=2):
 extrude(m,name,[(y0,z0),(y1,z0),(y1,z1),(y0,z1)],x0,x1,'x','y',tile=tile)
def panel(m,i,x0,x1,y0,y1,shape):
 # Actual raised panel: groove, tall beveled inset and inner field, continuous closed shell.
 # The physical front varies from 0.135 to 0.151; each panel fully backed at 0.12.
 rings=[(0,.147),(.005,.151),(.014,.151),(.018,.139),(.026,.136),(.039,.142),(.049,.145)] if shape=='Near' else [(0,.147),(.012,.151),(.025,.136),(.049,.145)]
 v=[]
 for d,z in rings+[(0,.120)]:
  v.extend([(x0+d,y0+d,z),(x1-d,y0+d,z),(x1-d,y1-d,z),(x0+d,y1-d,z)])
 f=[]
 for k in range(len(rings)-1):
  for j in range(4):a=4*k+j;b=4*k+(j+1)%4;c=b+4;d=a+4;f.extend([(a,b,c),(a,c,d)])
 a=4*(len(rings)-1);f.extend([(a,a+1,a+2),(a,a+2,a+3)])
 b=4*len(rings);f.extend([(b,b+2,b+1),(b,b+3,b+2)])
 for j in range(4):a=j;c=(j+1)%4;f.extend([(c,a,b+a),(c,b+a,b+c)])
 phase=(.071*i,.139*i)
 m.part(f'RaisedMoldedField{i+1}',v,f,uvproject(v,f,'y',phase),[0]*len(f))
def plaster(m,name,x0,x1,y0,y1,front,back,step):
 x=np.linspace(x0,x1,math.ceil((x1-x0)/step)+1);y=np.linspace(y0,y1,math.ceil((y1-y0)/step)+1)
 xx,yy=np.meshgrid(x,y);p=np.column_stack([xx.ravel(),yy.ravel()]);uv=p/2
 h=map_coordinates(H,np.vstack(((1-uv[:,1])*H.shape[0]-.5,uv[:,0]*H.shape[1]-.5)),order=1,mode='grid-wrap')
 # Source photographic plaster low relief, preserved seam exactly at x=0/2 and no extrapolated random noise.
 # 4mm range before edge envelope; rear uses mirrored outer direction.
 fade=np.clip(np.minimum(p[:,0]-x0,x1-p[:,0])/.012,0,1);fade*=fade*(3-2*fade)
 q=front+np.sign(front-back)*.004*(h-.5)*fade
 v=np.column_stack([p,q]).tolist();f=[];us=[];sm=[];n=len(x)
 for j in range(len(y)-1):
  for i in range(n-1):
   a=j*n+i;b=a+1;c=a+n+1;d=a+n
   f.extend([(a,b,c),(a,c,d)]);us.extend([uv[[a,b,c]],uv[[a,c,d]]]);sm.extend([1,1])
 ed={}
 for a,b,c in f:
  for i,j in [(a,b),(b,c),(c,a)]:
   k=tuple(sorted((i,j)))
   if k in ed:del ed[k]
   else:ed[k]=(i,j)
 rim=sorted(set(q for e in ed.values() for q in e));bk={i:len(v)+k for k,i in enumerate(rim)}
 v.extend([(p[i,0],p[i,1],back) for i in rim]);center=len(v);v.append(((x0+x1)/2,(y0+y1)/2,back))
 ex=[]
 for i,j in ed.values():ex.extend([(j,i,bk[i]),(j,bk[i],bk[j]),(bk[j],bk[i],center)])
 f+=ex;us+=uvproject(v,ex,'y',tile=2);sm+=[0]*len(ex)
 m.part(name,v,f,us,sm)
roles={}
core=Mesh('ClosedBacking');simplebox(core,'StructuralPartition',0,2,0,3,.006,.111);simplebox(core,'WoodReceiverClosedBoard',0,2,0,1.020,.111,.122);roles['Core']=core.write()
for lod,step in [('Near',.032),('Far',.09)]:
 m=Mesh('Plaster'+lod);plaster(m,'OlderUpperScan',0,2,1.012,3,.150,.108,step);plaster(m,'RearClosedScan',0,2,0,3,0,.008,step);roles['Plaster'+lod]=m.write()
 m=Mesh('Wood'+lod)
 for i in range(4):panel(m,i,i*.5+.038,(i+1)*.5-.038,.145,.905,lod)
 for i in range(5):
  l=max(0,i*.5-.038);r=min(2,i*.5+.038)
  # True bevel at both cheeks; cut halves on module ends stay full thickness at snap edge.
  pr=[(l,.12),(r,.12),(r,.146),(r-.003 if i!=4 else r,.151),(l+.003 if i!=0 else l,.151),(l,.146)]
  if i==0:pr=pr[:-1]
  if i==4:pr.pop(2)
  extrude(m,f'DadoStile{i}',pr,.145,.905,'y','y',phase=(i*.173,.31))
 for name,prof in [('BottomRail',[(.09,.120),(.145,.120),(.145,.146),(.141,.151),(.095,.151),(.09,.147)]),('TopRail',[(.905,.120),(.972,.120),(.972,.147),(.968,.151),(.910,.151),(.905,.146)])]:
  extrude(m,name,prof,0,2,'x','x',phase=(.22,.47))
 # Capped dado profile, protruding actual ogee/step and shaped returned edge, not a decal.
 cap=[(.972,.112),(1.023,.112),(1.023,.158),(1.020,.166),(1.014,.174),(1.005,.176),(.999,.171),(.994,.163),(.987,.161),(.982,.154),(.972,.148)] if lod=='Near' else [(.972,.112),(1.023,.112),(1.023,.158),(1.014,.174),(1.005,.176),(.994,.163),(.982,.154),(.972,.148)]
 extrude(m,'RealCappedDado',cap,0,2,'x','x',phase=(.12,.31))
 base=[(0,.120),(.090,.120),(.090,.155),(.085,.163),(.077,.166),(.068,.160),(.062,.154),(.008,.154),(0,.157)]
 extrude(m,'RealProfiledSkirting',base,0,2,'x','x',phase=(.48,.13))
 roles['Wood'+lod]=m.write()
# Optional physical terminal wrap is a separate scene, never used at x2 modular snap.
# The 8–12mm reveal extends beyond x2 only at dead-end. Continuous mating module leaves it uninstalled.
r=Mesh('OptionalReturnWood')
simplebox(r,'ReturnDadoClosedEnd',2,2.012,.09,.972,.012,.149,.8)
cap=[(.972,.112),(1.023,.112),(1.023,.158),(1.020,.166),(1.014,.174),(1.005,.176),(.999,.171),(.994,.163),(.987,.161),(.982,.154),(.972,.148)]
base=[(0,.120),(.090,.120),(.090,.155),(.085,.163),(.077,.166),(.068,.160),(.062,.154),(.008,.154),(0,.157)]
extrude(r,'ActualReturnedDadoCap',cap,2,2.012,'x','x',phase=(.12,.31))
extrude(r,'ActualReturnedSkirting',base,2,2.012,'x','x',phase=(.48,.13))
roles['ReturnWood']=r.write()
r=Mesh('OptionalReturnPlaster');simplebox(r,'ClosedDressedPlasterEnd',2,2.008,1.023,3,0,.150);roles['ReturnPlaster']=r.write()
report=dict(asset='A-INT-008',name='Briarwell Apartment Wainscot Partition',grid_m=[2,3,.15],front_socket_z_m=.15,rear_socket_z_m=0,cap_max_z_m=.176,base_max_z_m=.166,wood_height_m=1.023,field_steps_m=[.120,.136,.145,.151],source_height_png_sha256=HSH,materials='Original CC0 Wood092 color normal roughness and original K-PLASTER-001. No source duplication or invented photogrammetry.',optional_end_wrap_extra_x_m=.012,roles=roles)
(O/'source-dimensions.json').write_text(json.dumps(report,indent=2)+'\n');print([(k,v['triangles']) for k,v in roles.items()])
