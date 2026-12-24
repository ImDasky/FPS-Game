"""Original Fenside 47 wall mailbox, ornamental urban map dressing. Metric source in millimetres.
The independent static parts are formed faces, reveals and an empty mail throat, never a lock design."""
from pathlib import Path
from collections import defaultdict
import numpy as np,math,json,hashlib
root=Path(__file__).resolve().parents[1]; dest=root/'project/Map001/Props/B-MAILBOX-001/meshes'
def rounded(w,h,r,div,cx=0,cy=0):
 if abs(w-2*r)<1e-8 and abs(h-2*r)<1e-8:
  phase=np.arange(4*(div+1))*2*math.pi/(4*(div+1));return np.column_stack([cx+r*np.cos(phase),cy+r*np.sin(phase)])
 out=[]
 for ox,oy,first in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
  for q in range(div+1):
   a=math.radians(first+q*90/div);out.append([cx+ox+r*math.cos(a),cy+oy+r*math.sin(a)])
 return np.array(out)
def fillet(p,amount,n):
 p=np.array(p,float);a=np.broadcast_to(np.asarray(amount),len(p));ret=[]
 for i,pt in enumerate(p):
  v=p[i-1]-pt;w=p[(i+1)%len(p)]-pt
  d=min(a[i],np.linalg.norm(v)*.36,np.linalg.norm(w)*.36)
  s=pt+d*v/np.linalg.norm(v);e=pt+d*w/np.linalg.norm(w)
  for t in np.linspace(0,1,n+1):ret.append(s*(1-t)**2+pt*(2*t*(1-t))+e*t*t)
 return np.asarray(ret)
def polytri(p):
 p=np.array(p,float);ids=list(range(len(p)));out=[]
 cross=lambda a,b:float(a[0]*b[1]-a[1]*b[0])
 area=sum(cross(a,b) for a,b in zip(p,np.roll(p,-1,axis=0)))
 if area<0:ids.reverse()
 while len(ids)>3:
  for ii,i in enumerate(ids):
   j=ids[ii-1];k=ids[(ii+1)%len(ids)];a,b,c=p[j],p[i],p[k]
   if cross(b-a,c-b)<1e-9:continue
   if any(cross(b-a,p[t]-a)>-1e-8 and cross(c-b,p[t]-b)>-1e-8 and cross(a-c,p[t]-c)>-1e-8 for t in ids if t not in (j,i,k)):continue
   out.append((j,i,k));ids.pop(ii);break
  else:raise ValueError('bad cap contour')
 out.append(tuple(ids));return out
class Solid:
 def __init__(self,name,role):self.name=name;self.role=role;self.v=[];self.f=[]
 def line(self,p):i=len(self.v);self.v.extend(p);return list(range(i,i+len(p)))
 def bridge(self,a,b,flip=False):
  for i in range(len(a)):
   j=(i+1)%len(a);f=[(a[i],a[j],b[j]),(a[i],b[j],b[i])];self.f.extend([x[::-1] for x in f] if flip else f)
 def cap(self,inds,pts,rev=False):
  for f in polytri(pts):
   t=tuple(inds[i] for i in f);self.f.append(t[::-1] if rev else t)
 def end(self):
  v=np.asarray(self.v,float);f=np.asarray(self.f,int)
  vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
  if vol<0:f=f[:,::-1];vol*=-1
  assert vol>.05,(self.name,vol);self.v=v;self.f=f;return self
def make(level):
 n=6 if level=='Near' else 2;bf=3 if level=='Near' else 1;parts=[]
 def profiles(name,role,loops,close=False):
  # z-weighted stack of congruent rounded rectangles, no cap over an open throat.
  s=Solid(name,role);rows=[];pl=[]
  for cx,cy,w,h,r,z in loops:
   xy=rounded(w,h,r,n,cx,cy);pl.append(xy);rows.append(s.line([(*x,z) for x in xy]))
  for a,b in zip(rows,rows[1:]):s.bridge(a,b)
  if close:s.bridge(rows[-1],rows[0])
  else:s.cap(rows[0],pl[0],True);s.cap(rows[-1],pl[-1])
  parts.append(s.end())
 def plate(name,role,cx,cy,w,h,r,z0,z1,b=.9):
  profiles(name,role,[(cx,cy,w-2*b,h-2*b,max(.2,r-b),z0),(cx,cy,w,h,r,z0+b),(cx,cy,w,h,r,z1-b),(cx,cy,w-2*b,h-2*b,max(.2,r-b),z1)])
 def across(name,role,xa,xb,section,rounding):
  yz=fillet(section,rounding,bf);s=Solid(name,role)
  if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(yz,np.roll(yz,-1,axis=0)))<0:yz=yz[::-1]
  a=s.line([(xa,y,z) for y,z in yz]);b=s.line([(xb,y,z) for y,z in yz])
  # yz caps have +X winding. bridge and caps must orient as a single manifold.
  s.bridge(a,b);s.cap(a,yz,True);s.cap(b,yz,False)
  parts.append(s.end())
 def barrel(name,role,xa,xb,y,z,r):
  s=Solid(name,role);rings=[];sub=24 if level=='Near' else 10
  for x,rad in [(xa,r-.8),(xa+.48,r-.18),(xa+1,r),(xb-1,r),(xb-.48,r-.18),(xb,r-.8)]:
   rings.append(s.line([(x,y+rad*math.cos(2*math.pi*i/sub),z+rad*math.sin(2*math.pi*i/sub)) for i in range(sub)]))
  for a,b in zip(rings,rings[1:]):s.bridge(a,b)
  yz=np.array([(math.cos(2*math.pi*i/sub),math.sin(2*math.pi*i/sub)) for i in range(sub)])
  s.cap(rings[0],yz,True);s.cap(rings[-1],yz);parts.append(s.end())
 # Four small padded wall seats are the only pieces reaching the z=0 wall plane.
 for x in [-143,143]:
  for y in [59,310]:plate(f'back_seat_{x}_{y}','gasket',x,y,24,38,4,0,7.3,.6)
 plate('folded_back_pan','liner',0,183,352.2,346,8,4.8,10.1,1.3)
 cheek=[(14,7),(14,106),(23,124),(329,124),(345,107),(361,14),(359,6),(24,4.5)]
 for x0,x1,side in [(-179,-174.6,'left'),(174.6,179,'right')]:across('turned_side_cheek_'+side,'shell',x0,x1,cheek,[3,3,3,3,4,3,2,3])
 across('lower_closed_tray','shell',-174.9,174.9,[(14,7),(14,111),(19,121),(23,120),(24,116),(19,109),(19,8)],1.1)
 # Real shallow-pitched folded rain lid, with doubled front rolled drip edge.
 across('rainhood_folded_drip','shell',-188,188,[(355.5,6.0),(365.1,6.0),(367.5,9.2),(344.4,146.7),(342.5,151.5),(334.1,151.5),(331.8,148.9),(332.7,145.3),(334.6,145.4),(335.8,148.3),(340.3,148.3),(364.0,9.3),(355.5,9.3)],[.7,2,1.5,1.0,1.3,1.3,1.,.5,.4,.6,.65,.6,.5])
 # Subdued weatherseal only behind the access leaf; it does not fill the above aperture.
 plate('door_setback_seal','gasket',0,145,348,247,7,108.5,112.9,1.2)
 # Pressed door: perimeter reveals, stiffened raised rim and a subtly dished centre; not a box.
 profiles('pressed_access_leaf','face',[(0,145,341,238,7,111),(0,145,343.8,241,8,113),(0,145,343.8,241,8,120.5),(0,145,342.6,239.8,7.6,122.2),(0,145,338.9,236.0,6.7,123.2),(0,145,330.5,227.6,8.0,123.3),(0,145,326.8,223.9,8.6,122.4),(0,145,323.6,220.7,8.8,120.5),(0,145,320.2,217.3,8.8,119.6)])
 # One solid return ring with actual missing centre and radiused aperture lip. Rear ring
 # meets surrounding frame; recessed funnel continues open onward, rather than backing with paint.
 profiles('delivery_portal_return','face',[(0,302,343.4,70.0,8,115),(0,302,343.4,70.0,8,121),(0,302,341.8,68.4,7.5,123),(0,302,338.5,65.2,6.9,123.6),(0,300,281,34.6,4.7,123.6),(0,300,277.5,32.0,4.2,125.0),(0,300,273.8,29.2,3.6,124.9),(0,300,271.3,26.5,3.1,123.1),(0,300,270.4,25.5,3.0,119),(0,300,270.4,25.5,3.0,115)],True)
 profiles('recessed_letter_throat','liner',[(0,300,271.8,26.8,3.3,115.7),(0,291,264,24,3.0,90),(0,291,260.4,20.4,2.6,90),(0,300,268.2,23.2,2.8,115.7)],True)
 across('throat_shadow_baffle','liner',-135,135,[(276,33),(281,29),(319,68),(316,72)],1.15)
 # Understated protruding pull from a bent ribbon; rear returns curl back into the door.
 across('folded_thumb_lip','hardware',74,119,[(185,119),(184,123),(192,133.8),(196,135),(211.8,135),(213.8,133.2),(213.8,129.5),(211.4,129.5),(211.4,131.9),(196,131.9),(188,121.5),(188,119)],1.0)
 for x in [-111,111]:
  barrel('rolled_hinge_leaf_'+str(x),'shell',x-17,x+17,31.0,124.1,4.5)
  barrel('hinge_end_'+str(x),'hardware',x+17.1,x+20.1,31,124.1,3.25)
  plate('hinge_backing_'+str(x),'shell',x,28.1,33,12.5,2.1,116.0,124.1,1.0)
 # Two shallow, round public-facing rivet heads. No lock, insides, keys or moving mechanism.
 for x in [-154,154]:
  sz=4.4;profiles('set_rivet_'+str(x),'hardware',[(x,302,2*sz,2*sz,sz,123.35),(x,302,2*sz,2*sz,sz,124.15),(x,302,7.15,7.15,3.575,125.25),(x,302,5,5,2.5,125.55)])
 return parts
def basis(p,n,role):
 x,y,z=p;axis=np.argmax(abs(n));front=axis==2 and n[2]>0 and role=='face';a=(x/384+.5) if axis!=0 else z/157.;b=y/373. if axis!=1 else z/157.
 if front:return (.015+.55*a,.025+.95*b)
 if role=='hardware':return (.817+.091*a,.03+.94*b)
 if role in ['liner','gasket']:return ((.93 if role=='liner' else .967)+.028*a,.03+.94*b)
 return (.591+.18*a,.03+.94*b)
def export(level):
 parts=make(level);vrow=[];urow=[];nrow=[];batches=[];uvs={};norms={};report={}
 def idx(t,d,arr):
  k=tuple(np.round(t,7))
  if k not in d:d[k]=len(arr)+1;arr.append(k)
  return d[k]
 for part in parts:
  v=part.v;f=part.f;base=len(vrow)+1;vrow+=v.tolist();face_n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
  areas=np.linalg.norm(face_n,axis=1)
  if areas.min()<.00001:raise ValueError((part.name,'collapsed triangle',areas.min()))
  face_n=face_n/areas[:,None];adj=defaultdict(list)
  for i,ff in enumerate(f):
   for j,q in enumerate(ff):
    a=v[ff[j-1]]-v[q];b=v[ff[(j+1)%3]]-v[q];ang=math.acos(np.clip(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)),-1,1));adj[q].append((i,ang))
  faces=[]
  for i,ff in enumerate(f):
   fn=face_n[i];corn=[]
   for q in ff:
    nn=sum(face_n[k]*a for k,a in adj[q] if face_n[k]@fn>.65);nn/=np.linalg.norm(nn)
    # A broad stamped face is planar, not a Gouraud interpolation of its edge returns.
    # Keep normals flat on axis-aligned press fields; curved radii retain their own smooth shading.
    if float(max(abs(fn)))>.9999999:nn=fn
    corn.append((q+base,idx(basis(v[q],fn,part.role),uvs,urow),idx(nn,norms,nrow)))
   faces.append(corn)
  batches.append((part.name,faces));report[part.name]={'triangles':len(f),'bounds_mm':[v.min(axis=0).round(4).tolist(),v.max(axis=0).round(4).tolist()]}
 path=dest/('SM_Fenside_47_'+level+'.obj');dest.mkdir(parents=True,exist_ok=True)
 with path.open('w',newline='\n') as s:
  s.write('# Original decorative Godot receiving geometry; +Y up, +Z out, metres.\no Fenside47_'+level+'\n')
  for v in np.array(vrow)*.001:s.write('v %.8f %.8f %.8f\n'%tuple(v))
  for uv in urow:s.write('vt %.7f %.7f\n'%tuple(uv))
  for no in nrow:s.write('vn %.7f %.7f %.7f\n'%tuple(no))
  for name,faces in batches:
   s.write('# part '+name+'\n')
   for f in faces:s.write('f '+' '.join('%d/%d/%d'%t for t in f)+'\n')
 return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'triangles':sum(len(x[1]) for x in batches),'vertices':len(vrow),'parts':report,'bounds_mm':[np.min(vrow,axis=0).round(3).tolist(),np.max(vrow,axis=0).round(3).tolist()]}
if __name__=='__main__':
 e={lv:export(lv) for lv in ['Near','Far']};(root/'proof/geometry.json').write_text(json.dumps(e,indent=2)+'\n');print({k:(v['triangles'],v['bytes'],v['bounds_mm'])for k,v in e.items()})
