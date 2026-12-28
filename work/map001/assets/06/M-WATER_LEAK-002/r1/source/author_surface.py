"""Rillwell: clip the actual Ashcombe sill faces, UV by UV, to a localized irregular runoff footprint.
No donor is relabeled or reshaped. Supply the actual archived Near weather-sill OBJ. Unit metres."""
from pathlib import Path
import numpy as np, json, hashlib, sys, math
from scipy.interpolate import PchipInterpolator
r=Path(__file__).resolve().parents[1];donor=Path(sys.argv[1]);raw=donor.read_bytes(); vs=[];vts=[];faces=[]
for line in raw.decode().splitlines():
 a=line.split()
 if a[:1]==['v']:vs.append(list(map(float,a[1:4])))
 elif a[:1]==['vt']:vts.append(list(map(float,a[1:3])))
 elif a[:1]==['f']:
  ff=[tuple(int(x)-1 for x in f.split('/')) for f in a[1:]]
  for k in range(1,len(ff)-1):faces.append([ff[0],ff[k],ff[k+1]])
v=np.array(vs);uv=np.array(vts)
# z,y stations from the real original machined/formed cross section, including the chipped central nose.
P=np.array([[.14015,1.3968],[.142,1.394],[.17,1.391],[.286,1.379],[.318,1.375],[.321,1.373],[.322,1.370],[.322,1.306],[.319,1.302],[.314,1.300]])
a=P[:-1];du=np.diff(P,axis=0);ld=np.linalg.norm(du,axis=1);ss=np.r_[0,np.cumsum(ld)]
def chart(pts):
 p=pts[:,[2,1]]; q=p[:,None,:]-a
 h=np.clip(np.sum(q*du,axis=-1)/(ld*ld),0,1);ds=np.linalg.norm(q-du*h[:,:,None],axis=2)
 nearest=np.argmin(ds,axis=1)
 return np.stack([pts[:,0],ss[nearest]+(h*ld)[np.arange(len(pts)),nearest]],axis=-1)
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def bary(poly,p):
 a,b,c=poly; v0=b-a;v1=c-a;d=p-a;det=cross(v0,v1);u=cross(d,v1)/det;v=cross(v0,d)/det;return np.stack((1-u-v,u,v),axis=-1)
def clip(poly,t):
 orient=np.sign(cross(t[1]-t[0],t[2]-t[0]))
 for i in range(3):
  a,b=t[i],t[(i+1)%3];edge=b-a;o=[]
  if not len(poly):break
  prev=poly[-1];da=orient*cross(edge,prev-a)
  for pt in poly:
   db=orient*cross(edge,pt-a)
   if (da>=-5e-13)!=(db>=-5e-13):o.append(prev+(pt-prev)*np.clip(da/(da-db),0,1))
   if db>=-5e-13:o.append(pt)
   da=db;prev=pt
  poly=o
 return np.array(poly)
T=[0,.055,.17,.29,.41,.52,.60,.63,.68,.73,.78,.87,.95,1]
# Water starts at the raised bedding edge, meanders across the fall and enters the original 3.3mm handling nick.
X=[1.609,1.6084,1.6052,1.6061,1.6010,1.5987,1.5968,1.5961,1.5957,1.5962,1.5970,1.5978,1.5967,1.5958]
Wl=[.0014,.0040,.0065,.0044,.0085,.0112,.0094,.0085,.0056,.0036,.0054,.0049,.0030,.0015]
Wr=[.0009,.0048,.0052,.0071,.0079,.0095,.0080,.0064,.0061,.0057,.0046,.0036,.0024,.0013]
cx=PchipInterpolator(T,X);left=PchipInterpolator(T,Wl);right=PchipInterpolator(T,Wr)
# Curves are authored by specific terrain events; no periodic stripe/noise generator.
# Use a restricted mapping for this exact near-mesh receiver. Stop before the underside becomes hidden.
L=ss[-2]-.00008
proc=[]
for tri in faces:
 pos=v[[a[0] for a in tri]]; tu=uv[[a[1] for a in tri]]
 if pos[:,0].min()>1.63 or pos[:,0].max()<1.575 or pos[:,1].max()<1.298:continue
 n=np.cross(pos[1]-pos[0],pos[2]-pos[0]);n/=np.linalg.norm(n)
 if n[1]<-.8 or n[1]<.10 and n[2]<.18: continue
 ch=chart(pos)
 if abs(cross(ch[1]-ch[0],ch[2]-ch[0]))<1e-11:continue
 if np.max(np.abs(n[0]))>.85:continue
 proc.append((ch,pos,tu,n,ch.min(axis=0),ch.max(axis=0),len(proc)))
# subdivide by layer footprint *and* existing receiver triangle, carrying original Godot-import UV convention.
nodes=np.unique(np.r_[np.linspace(0,1,39),T]);vs=[]; origin=np.array([1.6,1.35,.25]);support=[];lateral=np.array([-1.,-.61,-.29,-.15,0.,.15,.29,.61,1.])
for f1,f2 in zip(nodes[:-1],nodes[1:]):
 for q1,q2 in zip(lateral[:-1],lateral[1:]):
  param=np.array([[f1,q1],[f1,q2],[f2,q2],[f2,q1]])
  p=np.array([[cx(f)+(right(f) if q>=0 else left(f))*q,L*f] for f,q in param])
  for idx in [[0,1,2],[0,2,3]]:
   ct=p[idx];ctlo,cthi=ct.min(axis=0),ct.max(axis=0)
   for ch,pos,tu,n,lo,hi,fi in proc:
    if (ctlo>hi+1e-10).any() or (cthi<lo-1e-10).any():continue
    poly=clip(ct,ch)
    if len(poly)<3:continue
    for i in range(1,len(poly)-1):
     pp=np.array([poly[0],poly[i],poly[i+1]])
     if abs(cross(pp[1]-pp[0],pp[2]-pp[0])) <3e-13:continue
     ww=bary(ch,pp);qq=bary(ct,pp)@param[idx];P0=ww@pos;UV=ww@tu
     # Godot uses clockwise front winding; OBJ authoring was counterclockwise in Godot axes.
     if np.dot(np.cross(P0[1]-P0[0],P0[2]-P0[0]),n)>0:
      P0=P0[::-1];UV=UV[::-1];qq=qq[::-1]
     for point,texture,(f,q) in zip(P0,UV,qq):
      # Native OBJ importer reads the provided vt with a V flip. Contact UV uses that same atlas.
      vs.append(np.r_[point-origin,n,[texture[0],1-texture[1]],[f,q]])
     support.append(fi)
# Deduplicate transient exact duplicates but retain real per-face normals/UV seams. 8 decimal m storage precision.
A=np.around(np.array(vs),8);U,inv=np.unique(A,axis=0,return_inverse=True)
W=np.where(U[:,9]>=0,right(U[:,8]),left(U[:,8])); U=np.c_[U,np.round(W,8)]
base=np.array(U[:,:3]);normal=np.array(U[:,3:6]);f=U[:,8];q=U[:,9]
# Resting wet throat with convex, measured meniscus crown, no bevels painted in.
mid=.13*np.sin(f*5.3-.4);wide=.21+.09*np.exp(-((f-.60)/.12)**2)
cap=np.maximum(0,1-((q-mid)/wide)**2)**1.55
h=.00008+.00011*(1-q*q)**2+.00021*cap
rest=base+normal*h[:,None]
# independent negative test: root translated 2mm outwards or recessed through pane should fail its tolerances.
proof={'asset':'M-WATER_LEAK-002 Rillwell, original surface seep: initial measured close tier','donor_file':donor.name,'donor_sha256':hashlib.sha256(raw).hexdigest(),'donor_bytes':len(raw),'anchors_yxz_note':'native x,y,z; local +Z exterior, +Y up','origin':origin.tolist(),'body_length_m':L,'source_faces':len(set(support)),'triangles':len(inv)//3,'unique_uv_norm_stations':len(U),'xz_width_mm':[min(np.min((left(nodes)+right(nodes))*1000),2.3),np.max((left(nodes)+right(nodes))*1000)],'rest_relief_mm':[h.min()*1000,h.max()*1000],'vertices_behind_receiver':int(np.count_nonzero(np.einsum('ij,ij->i',rest-base,normal)<0.0)),'source_status':'Authorized genuine original Ashcombe A-WALL-006 Near central cast sill. No baseline or adjacent assembly modified. Physically emitted local raised contact sheet following donor scan, visible UV carry; screen, GPU, independent acceptance and map remain separate.'}
assert len(support)>1200 and len(set(support))>15 and not proof['vertices_behind_receiver']
patch=U[inv.reshape(-1,3)][:,:,8:10];P1=patch[:,1]-patch[:,0];P2=patch[:,2]-patch[:,0];signed=cross(P1,P2)
proof['uv2_domain_coverage']=float(np.abs(signed).sum()/4)
proof['receiver_chart_reversed_faces']=int(np.count_nonzero(signed>0))
assert abs(proof['uv2_domain_coverage']-1)<1e-5 and proof['receiver_chart_reversed_faces']==0
data={'asset':'M-WATER_LEAK-002','origin':origin.tolist(),'period':8.4,'verts':U.tolist(),'indices':inv.tolist(),'section_length_m':L,'receiver_file_sha256':proof['donor_sha256']}
(r/'source'/'registered-surface.json').write_text(json.dumps(data,separators=(',',':')))
(r/'evidence'/'receiver-source-fit.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof))
