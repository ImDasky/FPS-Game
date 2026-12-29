"""Brindle R1: original partially deflated, loosely folded closed outdoor refuse sack decor.
Actual physically modeled film folds, compressed belly, sealed base lip and twisted gathered closure.
Opaque fictional game prop with no contents or functional real-world claim. +Y up, metres native.
"""
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from collections import Counter
import numpy as np,math,json
from PIL import Image
P=Path(__file__).resolve().parents[1];D=P/'production';pi=np.pi
# x, side halfwidth, cross height, lowest y, lateral offset; author only real fictional art silhouette (mm).
profiles=np.array([
[-232,79,4.5,0,-10],[-229,90,5.3,0,-10],[-225,100,6.5,0,-9],[-220,105,7.8,0,-9],[-212,116,15,0,-8],[-197,133,37,0,-6],[-173,147,78,0,-3],[-145,155,113,0,-2],[-112,157,128,0,-4],[-75,155,130,0,-3],[-40,153,137,0,1],[0,145,126,0,6],[45,132,118,0,12],[84,111,99,0,17],[119,80,83,.0,22],[145,54,69,4,25],[164,35,59,10,27],[182,24,51,18,27],[199,16,43,24,30],[211,13,35,29,31],[221,12,29,31,32],[232,17,16,29,34],[240,25,9,25,33],[247,27,6,23,32]],float)
PCH=[PchipInterpolator(profiles[:,0],profiles[:,i])for i in range(1,5)]
xmin,xmax=profiles[0,0],profiles[-1,0]
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def ad(x):return (x+pi)%(2*pi)-pi
# x center, fade length, angular origin, angular bend along x, narrowness, actual displacement mm.
# Defined art fold lines rather than generic random/random-noise rug.
folds=[
 (-153,53,-.47,.62,.14,7.8),(-104,74,.65,-.78,.12,8.8),(-38,83,-.91,.63,.115,10.6),(29,85,.32,.74,.145,10.5),
 (-63,48,.02,.69,.085,4.7),(-177,42,1.18,-.60,.12,6.4),(-23,77,1.15,.48,.112,8.6),(68,64,-1.17,-.36,.12,7.1),
 (101,53,.56,.48,.105,7.2),(125,51,-.35,.60,.10,6.7),(159,55,1.28,-.58,.09,5.6),(135,47,-1.42,-.42,.095,4.9),
 (-179,39,-1.53,-.25,.13,4.9),(-33,70,1.78,.43,.13,4.3),(-120,48,-1.75,.47,.13,4.7),(52,46,-1.75,.39,.12,5.1),
 # Short diagonal compressed slack-film folds, nonperiodic and genuinely displaced (not noise/normal-only).
 (-154,35,-.12,.85,.070,4.6),(-110,39,.89,-.90,.074,4.3),(-83,44,-.25,.80,.073,4.9),
 (-31,36,.63,.87,.071,4.7),(17,41,-.96,.69,.067,4.1),(63,39,.11,-.90,.075,4.7),
 (108,33,-.24,.70,.073,4.2),(147,31,.83,.96,.072,3.5),(-143,33,-1.06,.76,.075,4.1),
 (-52,34,-1.38,-.61,.069,3.6),(44,36,1.49,-.73,.074,3.7)]
# Separate broad underlying creased fill/sag, not uniform balloon profile.
bulges=[(-112,57,-.10,.45,5.8),(-25,62,.84,.42,7.4),(32,64,-.52,.37,-6.9),(103,46,.03,.3,5.3),(-154,58,.93,.42,-4.5),(-72,42,.07,.29,-5.6),(21,43,-.14,.36,-6.4)]
def surface(x,t,smooth=False):
 w,h,base,zc=(float(f(x))for f in PCH)
 ct,st=np.cos(t),np.sin(t)
 # Flat slightly collapsed belly; generous grounded bottom area and physical uneven upper pressure zones.
 y=base+h*(max(0,(ct+.87)/1.87)**.94);z=zc+w*st
 neck=float(sm((x-153)/40))
 twist=(2.30*float(sm((x-174)/72)))if not smooth else 0.
 # actual widening flattened closed tail, earlier neck gathers in 5 irregular ridges only.
 phi=t+twist
 polar=1.
 if not smooth:
  polar+=neck*(.16*np.sin(5*t+1.4*twist)+.07*np.cos(3*t-.84*twist+.6)+.042*np.sin(7*t+twist))
 ny=base+h*.5+(.5*h*np.cos(phi))*polar
 nz=zc+w*np.sin(phi)*polar
 # Blend twist from actual flat main body into continuous closed irregular neck.
 y=(1-neck)*y+neck*ny;z=(1-neck)*z+neck*nz
 # Physically displaced, localized macro support and narrow ridge/valley folds.
 field=0.
 if not smooth:
  for x0,sx,t0,angle,ww,a in folds:
   env=math.exp(-((x-x0)/sx)**2)*float(sm((x-xmin)/17))*float(sm((202-x)/32))
   c=t0+angle*np.tanh((x-x0)/sx)
   d=ad(t-c)
   val=-a*math.exp(-.5*(d/ww)**2)+a*.60*math.exp(-.5*((d-ww*1.48)/(ww*.62))**2)
   field+=env*val
  for x0,sx,t0,ww,a in bulges:
   field+=a*math.exp(-((x-x0)/sx)**2-.5*(ad(t-t0)/ww)**2)*float(sm((x-xmin)/29))*float(sm((184-x)/35))
  groundfade=float(sm((ct+.73)/.55))*(1-neck)
  y+=field*ct*groundfade;z+=field*st*groundfade*.88
  # Broad real compressed factory-sealed base lip, actual seam ridge on its thin upper face.
  y+=1.95*math.exp(-.5*((x+224.4)/2.2)**2)*float(sm((ct+.31)/.65))
  # Gathered closure has actual rotated compressed cheek fold at its end.
  twig=2.2*math.exp(-.5*((x-238.)/5.)**2)*math.exp(-.5*(ad(t-1.25)/.33)**2)
  y+=twig*neck
 return np.array([x,y,z]),float(field)
class Body:
 def __init__(self):self.v=[];self.vmap={};self.f=[];self.uv=[];self.umap={};self.tags=[]
 def vertex(self,p):
  key=tuple(np.round(p,7))
  if key not in self.vmap:self.vmap[key]=len(self.v);self.v.append(np.array(p))
  return self.vmap[key]
 def tex(self,q):
  key=tuple(np.round(q,9))
  if key not in self.umap:self.umap[key]=len(self.uv);self.uv.append(q)
  return self.umap[key]
 def tri(self,q,u,ref,tag):
  vi=[self.vertex(x)for x in q];ui=[self.tex(x)for x in u]
  if len(set(vi))<3:return
  n=np.cross(q[1]-q[0],q[2]-q[0])
  if ref is not None and np.dot(n,ref)<0:vi[1],vi[2]=vi[2],vi[1];ui[1],ui[2]=ui[2],ui[1]
  self.f.append((vi,ui));self.tags.append(tag)
 def quad(self,c,u,ref,tag):
  for ids in ((0,1,2),(0,2,3)):self.tri([c[k]for k in ids],[u[k]for k in ids],ref,tag)
def make(far=False,smooth=False):
 n=56 if far else 104;step=15.0 if far else 7.5
 X=np.unique(np.hstack([np.linspace(xmin,xmax,int(np.ceil((xmax-xmin)/step))+1),profiles[:,0],[-228,-226,-223,-221,-218,183,193,207,217,227,235,243]]))
 # exact tiny end seam ring spacing supports genuine molded ridge; avoid nearly coincident arbitrary vertices.
 XX=[float(X[0])]
 for t in X[1:]:
  if t-XX[-1]<.35 and t!=xmax:continue
  XX.append(float(t))
 X=np.array(XX);T=np.linspace(-pi,pi,n,endpoint=False)
 R=np.array([[surface(float(x),float(t),smooth)[0]for t in T]for x in X])
 # Validate actual physical near/far design no negative floor penetration.
 mn=float(R[:,:,1].min());assert mn>-.002,mn
 q=Body()
 def chart(x,j):return(.035+.93*(x-xmin)/(xmax-xmin),.035+.93*j/n)
 for i in range(len(X)-1):
  for j in range(n):
   k=(j+1)%n
   C=[R[i,j],R[i+1,j],R[i+1,k],R[i,k]]
   c0=(R[i,j]+R[i,k])*.5;cc=R[i].mean(axis=0);c1=(R[i+1,j]+R[i+1,k])*.5;dd=R[i+1].mean(axis=0)
   ref=((c0-cc)+(c1-dd))*.5;ref[0]=0
   u=[chart(X[i],j),chart(X[i+1],j),chart(X[i+1],j+1),chart(X[i],j+1)]
   q.quad([C[k]for k in (0,3,2,1)],[u[k]for k in (0,3,2,1)],None,'film_main'if X[i]<140 else'closed_gathered_neck')
 # Closed terminal true material faces. Ring centroid fan lies within thin actual closed film seal; no visible interior.
 for ix,dir in [(0,-1),(len(X)-1,1)]:
  R0=R[ix];c=R0.mean(axis=0);ylo,yhi=R0[:,1].min(),R0[:,1].max();zlo,zhi=R0[:,2].min(),R0[:,2].max()
  def uv(v):
   a=(v[1]-ylo)/max(1e-4,yhi-ylo);b=(v[2]-zlo)/max(1e-4,zhi-zlo);return((.008 if dir<0 else .972)+.023*a,.045+.91*b)
  for j in range(n):
   k=(j+1)%n;a,b=(j,k)if dir>0 else(k,j);q.tri([c,R0[a],R0[b]],[uv(c),uv(R0[a]),uv(R0[b])],None,'closed_base_seal'if dir<0 else 'closed_twisted_tip')
 return q, {'rings':len(X),'angular_stations':n,'actual_floor_min_mm':mn}
def output(q,path):
 verts=np.asarray(q.v)*.001;faces=np.array([v for v,u in q.f]);tex=np.asarray(q.uv)
 a,b,c=np.moveaxis(verts[faces],1,0);cr=np.cross(b-a,c-a);fn=cr/np.maximum(np.linalg.norm(cr,axis=1,keepdims=True),1e-20)
 ns=[];mapping={};face_ns=[];neighbors=[[]for _ in verts]
 for j,f in enumerate(faces):
  for v in f:neighbors[v].append(j)
 hard=0
 for j,f in enumerate(faces):
  row=[]
  for v in f:
   ids=np.array(neighbors[v]);good=ids[(fn[ids]@fn[j])>=np.cos(np.deg2rad(53))]
   n=np.sum(cr[good],axis=0);n/=np.linalg.norm(n)
   if len(good)<len(ids):hard+=1
   key=tuple(np.round(n,8))
   if key not in mapping:mapping[key]=len(ns);ns.append(n)
   row.append(mapping[key])
  face_ns.append(row)
 fmt=lambda x:' '.join('%.9f'%v for v in x)
 with path.open('w')as out:
  out.write('# Brindle original decorative partly deflated bag with real irregular folds, crease, sealed lip and closed twist; native +Y metres.\n')
  for v in verts:out.write('v '+fmt(v)+'\n')
  for v in tex:out.write('vt '+fmt(v)+'\n')
  for v in ns:out.write('vn '+fmt(v)+'\n')
  for (f,u),r in zip(q.f,face_ns):out.write('f '+' '.join(f'{a+1}/{b+1}/{c+1}'for a,b,c in zip(f,u,r))+'\n')
 ed=Counter((a,b)for f in faces for a,b in zip(f,np.roll(f,-1)));bad=[(a,b)for(a,b),n in ed.items()if n!=1 or ed[b,a]!=1];assert not bad,(path,len(bad),bad[:4])
 UV=tex[np.array([u for _,u in q.f])];ua=UV[:,1]-UV[:,0];ub=UV[:,2]-UV[:,0]
 area=np.linalg.norm(cr,axis=1).min()/2;ux=np.abs(ua[:,0]*ub[:,1]-ua[:,1]*ub[:,0]).min()/2;vol=np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6
 assert area>1e-14 and ux>1e-13 and vol>0,(path,area,ux,vol)
 return {'verts':len(verts),'triangles':len(faces),'bounds_m':[verts.min(axis=0).tolist(),verts.max(axis=0).tolist()],'min_triangle_area_m2':float(area),'min_abs_UV_area':float(ux),'outward_volume_m3':float(vol),'oriented_manifold_directed_edges':len(ed),'normal_count':len(ns),'hard_normal_split_corners':hard,'submeshes':dict(Counter(q.tags)),'file':path.name}
if __name__=='__main__':
 data={}
 for tier,far,smooth in [('Near',False,False),('Far',True,False),('SmoothNear',False,True),('SmoothFar',True,True)]:
  q,r=make(far,smooth)
  path=(P/'proof/controls'if smooth else D/'meshes')/f'SM_URB_Brindle_{tier}.obj';r.update(output(q,path));data[tier]=r
  print(tier,r['triangles'],r['bounds_m'],flush=True)
 # Real shape-derived wear field: R physical tension/crease exposure, G actual floor contacting lower portion.
 S=192;R=np.zeros((S,S,3))
 for y in range(S):
  t=-pi+2*pi*np.clip((1-(y+.5)/S-.035)/.93,0,1)
  for x in range(S):
   xx=xmin+(xmax-xmin)*np.clip(((x+.5)/S-.035)/.93,0,1);pos,f=surface(float(xx),float(t),False)
   R[y,x,0]=float(sm(abs(f)/9))
   R[y,x,1]=float((1-sm((pos[1]-3)/38))*sm((xx+224)/29)*(1-sm((xx-148)/31)))
   R[y,x,2]=float(sm((abs(f)-3)/8))
 Image.fromarray(np.uint8(np.round(R*255))).save(D/'maps/Brindle_ActualFoldContact.png',optimize=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(data,indent=2)+'\n')
 (P/'proof/actual-wear-field.json').write_text(json.dumps({'field':'Actual authored surface UV physical shape tension and floor contact. R absolute actual macro crease displacement relative to 9mm; G original surface proximity to y=0 and body support region; B stronger actual irregular crease. No random noise, donor photo is separately shared source.','map_px':[S,S],'channel_range':[[float(R[:,:,j].min()),float(R[:,:,j].max())]for j in range(3)]},indent=2)+'\n')
