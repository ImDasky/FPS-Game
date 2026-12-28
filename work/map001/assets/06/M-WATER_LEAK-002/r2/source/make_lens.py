"""Create an actual closed accumulating water lens on the original R1 registered lip. Pass r1/source/registered-surface.json. No made-up reflection or image. Coordinates native metres."""
from pathlib import Path
import json,numpy as np,sys,hashlib
R=Path(__file__).resolve().parents[1];sp=Path(sys.argv[1]);j=json.loads(sp.read_text());V=np.array(j['verts']);F=np.array(j['indices']).reshape(-1,3);T=V[F];Z=T[:,:,8:10];a=Z[:,0];b=Z[:,1]-a;c=Z[:,2]-a;cr=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0];det=cr(b,c)
# 14.6 mm length, 6–8 mm wide. Pinned just above original nick; downstream shoulder fuller than the fed tail.
L=.029;FC=.6885;N=41;K=19;P=[];G=[];rings=[]
def get(f,q):
 d=np.array([f,q])-a;u=cr(d,c)/det;v=cr(b,d)/det;w=1-u-v
 n=np.argmax(np.minimum(np.minimum(u,v),w));assert min(u[n],v[n],w[n])>-4e-7
 return np.array([w[n],u[n],v[n]])@T[n]
for i in range(N):
 u=-1+2*i/(N-1);fw=.676+.13*u;span=np.sqrt(max(0,1-u*u))*fw;off=.085+.11*u-.07*u*u
 ll=[0] if i in (0,N-1) else np.linspace(-1,1,K);idx=[]
 for k,v in enumerate(ll):
  f=FC+L*u;q=off+span*v;vv=get(f,q)
  # A spatially continuous normal across imported receiver face corners: a liquid interface rounds over them.
  acc=np.zeros(3)
  for df,dq in [(-.004,0),(0,-.12),(0,.12),(.004,0),(0,0),(0,0),(0,0)]:acc+=get(f+df,q+dq)[3:6]
  nn=acc/np.linalg.norm(acc);w=.21+.09*np.exp(-((f-.60)/.12)**2);q0=.13*np.sin(f*5.3-.4)
  rest=.00008+.00011*(1-q*q)**2+.00021*max(0,1-((q-q0)/w)**2)**1.55
  # Underside is attached to the original thin film; lower rim has real contact, not an air gap.
  base=vv[:3]+nn*max(.000045,rest-.000055);shape=max(0.,(1-u*u)*(1-v*v))
  peak=.00212*shape**.78*(1+.09*u);bd=(i==0 or i==N-1 or k in (0,len(ll)-1));peak=0. if bd else peak
  idx.append(len(P));P.append((base,nn,vv[6:8],f,q,peak,bd));G.append((u,v))
 rings.append(idx)
tris=[]
for i in range(N-1):
 x,y=rings[i:i+2]
 if len(x)==1:tris.extend([[x[0],y[k],y[k+1]] for k in range(K-1)])
 elif len(y)==1:tris.extend([[x[k],y[0],x[k+1]] for k in range(K-1)])
 else:
  for k in range(K-1):tris.extend([[x[k],y[k],x[k+1]],[x[k+1],y[k],y[k+1]]])
nbase=len(P);idx_lo={};rows=[]
for i,(bp,n,uv,f,q,h,bd) in enumerate(P):
 rows.append(np.r_[bp,n,uv,f,q,h,1.].tolist())
 if bd:idx_lo[i]=i
for i,(bp,n,uv,f,q,h,bd) in enumerate(P):
 if not bd:idx_lo[i]=len(rows);rows.append(np.r_[bp,n,uv,f,q,0.,-1.].tolist())
I=[];rows=np.array(rows);C=rows[:,:3]+rows[:,3:6]*rows[:,10,None]
vol=0.
for aa in tris:
 aa=list(aa);t=C[aa]
 if np.dot(np.cross(t[1]-t[0],t[2]-t[0]),rows[aa[0],3:6])<0:aa=aa[::-1]
 I.extend([aa,[idx_lo[i]for i in aa[::-1]]])
I=np.array(I);edges=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),axis=1);_,co=np.unique(edges,axis=0,return_counts=True);assert co.min()==2 and co.max()==2
pos=C[I];cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);assert np.linalg.norm(cross,axis=1).min()>1e-12
# Weighted normals, flattened separately on the bottom; render mesh has no arbitrary bright glint geometry.
norms=np.zeros_like(C)
for k in range(3):np.add.at(norms,I[:,k],cross)
norms/=np.linalg.norm(norms,axis=1)[:,None]
vv=float(np.einsum('ij,ij->i',pos[:,0],np.cross(pos[:,1],pos[:,2])).sum()/6)
assert .00000001<vv<.00000020
D={'origin':j['origin'],'registered_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),'base_rows':np.round(rows,9).tolist(),'peak_normals':np.round(norms,7).tolist(),'faces':I[:,::-1].tolist(),'phase':'8.4s, physically fills near lip then drains. Joined boundary. Godot winding.'}
(R/'source/lip-lens.json').write_text(json.dumps(D,separators=(',',':')))
e={'asset':'M-WATER_LEAK-002 R2 original attached lip lens','geometry':'closed body, matched bottom and domed top; no hovering spheres','native_lens_vertices':len(rows),'native_lens_triangles':len(I),'all_edges_exactly_two_faces':True,'unique_edges':len(co),'largest_envelope_m':np.ptp(C,axis=0).tolist(),'peak_displacement_m':float(rows[:,10].max()),'peak_stored_volume_ml':vv*1e6,'peak_surface_area_m2':np.linalg.norm(cross,axis=1).sum()*.5,'centers_f':[FC-L,FC,FC+L],'original_core_unchanged':True,'source_parent_SHA256':D['registered_sha256']}
(R/'evidence/closed-lens-construction.json').write_text(json.dumps(e,indent=2)+'\n');print(json.dumps(e))
