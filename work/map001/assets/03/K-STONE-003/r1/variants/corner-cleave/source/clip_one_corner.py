"""Localized two-facet masonry fracture, built by cutting (not coloring) the true A-Long corner of the accepted-scope R1.1 construction. Leaves B, remaining stones, requested exact textures and all back mounting unchanged."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,math,sys,numpy as np
r=Path(__file__).resolve().parents[1];prev=r.parent/'clean-course';E=r/'evidence';P=r/'production/A'
# Metric z caps at a single upper-right corner; alternatives are two nonparallel real cleavage faces. Never applied to the second stone, or its rear base.
planes=[dict(name='substantial split face',constant=15.0,x=.145,y=.206),dict(name='turning lower facet',constant=16.0,x=.208,y=.111)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read_obj(p):
 vs=[];vt=[];vn=[];faces=[]
 for line in p.open():
  k,*vals=line.split()
  if k=='v':vs.append([float(t)*1000 for t in vals])
  if k=='vt':vt.append(list(map(float,vals)))
  if k=='vn':vn.append(list(map(float,vals)))
  if k=='f':
   inds=[[int(x)-1 for x in ix.split('/')] for ix in vals];faces.append([tuple(aa)for aa in inds])
 return np.array(vs),np.array(vt),np.array(vn),faces
def area2(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def ears(loop,V):
 pts=np.asarray([V[i][:2]for i in loop]);area=float(np.sum(pts[:,0]*np.roll(pts[:,1],-1)-pts[:,1]*np.roll(pts[:,0],-1))/2);assert area>1.e-8,area
 ids=list(range(len(loop)));out=[]
 while len(ids)>3:
  options=[]
  for sl,i in enumerate(ids):
   a,b,c=ids[sl-1],i,ids[(sl+1)%len(ids)];pa,pb,pc=pts[[a,b,c]];cross=area2(pa,pb,pc)
   if cross<1.e-9:continue
   others=pts[[j for j in ids if j not in (a,b,c)]]
   if len(others):
    # Closed containment protects collinear boundary points so cap does not create T junctions.
    def sign(A,B,Q):return (B[0]-A[0])*(Q[:,1]-A[1])-(B[1]-A[1])*(Q[:,0]-A[0])
    if np.any((sign(pa,pb,others)>=-1.e-9)&(sign(pb,pc,others)>=-1.e-9)&(sign(pc,pa,others)>=-1.e-9)):continue
   sides=np.linalg.norm(np.array([pb-pa,pc-pb,pa-pc]),axis=1);options.append((cross/max(np.sum(sides*sides),1.e-14),sl,(a,b,c)))
  if not options:raise ValueError(('No valid ear',len(ids),area))
  _,sl,ix=max(options);out.append(tuple(loop[k]for k in ix));ids.pop(sl)
 assert area2(*pts[ids])>1.e-8;out.append(tuple(loop[k]for k in ids));return out
def norms(v):
 n=np.linalg.norm(v);return v/n if n>1.e-14 else np.array([0,0,1.])
def clip(v0,t0,n0,faces,plane):
 V=v0.tolist();T=t0.tolist();N=n0.tolist();edges={};fnew=[];values=plane['constant']+(511-v0[:,0])*plane['x']+(237-v0[:,1])*plane['y']-v0[:,2]
 values[v0[:,0]>512]=1000;nn=len(faces);touched=0;removed=0
 def intersect(a,b,va,vb):
  ai,ti,ni=a;bi,tj,nj=b;h=float(va/(va-vb));key=tuple(sorted((ai,bi)))
  if key not in edges:edges[key]=len(V);V.append((v0[ai]+h*(v0[bi]-v0[ai])).tolist())
  u=t0[ti]+h*(t0[tj]-t0[ti]);n=norms(n0[ni]+h*(n0[nj]-n0[ni]));T.append(u.tolist());N.append(n.tolist());return (edges[key],len(T)-1,len(N)-1)
 for f in faces:
  q=[values[c[0]]for c in f]
  if min(q)>=0:fnew.append(f);continue
  touched+=1
  if max(q)<0:removed+=1;continue
  g=[]
  for i,a in enumerate(f):
   b=f[(i+1)%3];va=q[i];vb=q[(i+1)%3]
   if va>=0:g.append(a)
   if (va>=0)!=(vb>=0):g.append(intersect(a,b,va,vb))
  for i in range(1,len(g)-1):fnew.append([g[0],g[i],g[i+1]])
 # Match the *directed* exposed boundaries, including those touching old faceted sloped returns.
 cnt=Counter();direct={}
 for f in fnew:
  for i in range(3):
   a=f[i][0];b=f[(i+1)%3][0];key=tuple(sorted((a,b)));cnt[key]+=1;direct[key]=(a,b)
 links={b:a for key,(a,b)in direct.items() if cnt[key]==1};assert links and len(links)==len(set(links.values()))
 loops=[]
 while links:
  st=min(links);x=st;L=[x]
  while True:
   x=links.pop(x)
   if x==st:break
   assert x not in L;L.append(x)
  loops.append(L)
 normal=norms(np.array([plane['x'],plane['y'],1.]));N.append(normal.tolist());ni=len(N)-1;uv={}
 for L in loops:
  for idx in L:
   u,v,w=V[idx];T.append([u/800,v/240]);uv[idx]=len(T)-1
  for tri in ears(L,V):fnew.append([(idx,uv[idx],ni)for idx in tri])
 return np.array(V),np.array(T),np.array(N),fnew,{'source_touched_triangles':touched,'completely_removed_triangles':removed,'source_unchanged_triangles':nn-touched,'cap_boundary_loops':[len(L)for L in loops],'cap_triangles':sum(len(L)-2 for L in loops),'actual_outward_cap_normal':normal.tolist()}
def measure(v,faces):
 f=np.array([[q[0]for q in tri]for tri in faces],int);t=v[f];unit=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(unit,axis=1)*.5;vol=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6
 cnt=Counter();directed=Counter()
 for a,b,c in f:
  for e in [(a,b),(b,c),(c,a)]:cnt[tuple(sorted(e))]+=1;directed[e]+=1
 assert all(n==2 and directed[k]==directed[(k[1],k[0])]==1 for k,n in cnt.items());assert area.min()>1.e-8,(float(area.min()),float(vol));return vol,min(area),f
def output(tier):
 name=f'SM_URB_Oriel_DraftedStone_{tier}.obj';old=prev/'production/A'/name;vs,uv,no,faces=read_obj(old);volume,_,ff=measure(vs,faces);orig_f=faces.copy();v0,u0,n0=vs,uv,no;steps=[]
 for plane in planes:vs,uv,no,faces,res=clip(vs,uv,no,faces,plane);steps.append(res)
 newvol,least,vi=measure(vs,faces);assert newvol<volume
 # Discard no-longer-referenced attributes only; unchanged source retains ALL nonlocal positions, UVs, normals and triangulation (not nearest-surface reconstruction).
 q=np.array(faces);attrib=[vs,uv,no];remap=[]
 for i,a in enumerate(attrib):
  keys,inv=np.unique(q[:,:,i].ravel(),return_inverse=True);remap.append(inv.reshape(vi.shape)+1);attrib[i]=a[keys]
 vp,ut,nt=attrib;final=np.stack(remap,axis=-1).reshape(-1,9);dst=P/name
 with dst.open('w')as fout:
  fout.write('# Oriel original A-Long single directional cleft, two real planes. All units metre, +Y up/+Z out. No new asset count.\no Oriel_Corner_'+tier+'\ns on\n')
  np.savetxt(fout,vp*.001,'v %.9f %.9f %.9f');np.savetxt(fout,ut,'vt %.9f %.9f');np.savetxt(fout,nt,'vn %.8f %.8f %.8f');np.savetxt(fout,final,'f %d/%d/%d %d/%d/%d %d/%d/%d')
 # Inverse-map the original triangle identities to prove that all faces outside the box, all members of shorter stone and all mounting back faces survive unaltered.
 before={tuple(tuple(k)for k in f)for f in orig_f};after={tuple(tuple(k)for k in f)for f in faces}
 diff=before-after;changed_vertex_ids=np.unique([k[0]for f in diff for k in f]);aff=v0[changed_vertex_ids];assert aff.min(0)[0]>378 and aff.min(0)[1]>119 and aff.max(0)[0]<=511.01
 protected=[str(i)for i,f in enumerate(orig_f)if max(v0[k[0],2]for k in f)<.01];assert all(tuple(tuple(k)for k in orig_f[int(i)])in after for i in protected)
 return {'tier':tier,'input':old.name,'input_sha':sha(old),'output':dst.name,'output_sha':sha(dst),'triangles_before_after':[len(orig_f),len(faces)],'volume_removed_mm3':float(volume-newvol),'minimum_triangle_area_mm2':float(least),'all_edges_paired_directed':True,'original_triangles_untouched':len(before&after),'total_original_triangles':len(before),'touched_original_triangle_bounds_mm':[aff.min(0).tolist(),aff.max(0).tolist()],'all_mounting_back_faces_unchanged_count':len(protected),'facets':steps}
check={k:output(k)for k in ['Near','Far','Distant']};D={'asset':'K-STONE-003 Oriel, same-slot R1.2 A-only local physical corner','basis':'Two intersecting subtractive real fracture planes, positive +Z cap normals, .8m A remains two disjoint solids. B and finished PBR are referenced without duplication. No black artificial crack pigment. Existing joint dimensions/structural receiver preserved.','planes':planes,'outputs':check};(E/'one-true-chip.json').write_text(json.dumps(D,indent=2)+'\n');print([(k,v['triangles_before_after'],v['volume_removed_mm3'])for k,v in check.items()])
