"""Original closed/native editable metre-based Wavefront mesh for a small civic stair-nose fragment.
One surface, six unique UV charts, one integrated continuous fracture envelope, no deposited pebble meshes."""
from pathlib import Path
import collections,hashlib,json,math
import numpy as np
from form import form,charts
D=Path(__file__).resolve().parents[1];P=D/'production'
def unit(x):return x/max(np.linalg.norm(x),1e-16)
def ordered(n,inc=()):
 a=sorted(set(round(float(x),7) for x in [*np.linspace(0,1,n),*inc]));return a
def builder(lod,rel,filepath):
 if lod=='Near':
  U=ordered(39);V=ordered(22,[.126,.139,.151,.162,.175,.227,.247,.264,.279,.294]);W=ordered(17,[.035,.79,.84,.89,.918,.954,.982,.995])
 else:
  U=ordered(17);V=ordered(10,[.147,.166,.261,.284]);W=ordered(8,[.87,.935,.985])
 keys=[];ki={};face=[];uvfaces=[];groups=[]
 def idx(u,v,w):
  key=(round(u,7),round(v,7),round(w,7));ii=ki.get(key)
  if ii is None:ii=len(keys);ki[key]=ii;keys.append(key)
  return ii
 def tex(face,x,y):
  x0,y0,x1,y1=charts[face];return (x0+x*(x1-x0),y0+y*(y1-y0))
 def grid(f,grid1,grid2,func,rev):
  for i,(a,b) in enumerate(zip(grid1,grid1[1:])):
   for j,(c,d) in enumerate(zip(grid2,grid2[1:])):
    pp=[(a,c),(b,c),(b,d),(a,d)];ii=[idx(*func(x,y)) for x,y in pp];uv=[tex(f,x,y) for x,y in pp]
    tri=[(0,1,2),(0,2,3)] if (i+j)%2 else [(0,1,3),(1,2,3)]
    for tr in tri:
     q=tr[::-1] if rev else tr;face.append([ii[t] for t in q]);uvfaces.append([uv[t] for t in q]);groups.append(f)
 grid('top',U,V,lambda u,v:(u,v,1),True)
 grid('front',U,W,lambda u,w:(u,0,w),True)
 grid('back',U,W,lambda u,w:(u,1,w),False)
 grid('left',V,W,lambda v,w:(0,v,w),False)
 grid('right',V,W,lambda v,w:(1,v,w),True)
 # One inexpensive conforming underside, hidden when seated, center ring retains uneven contact.
 boundary=[(u,0) for u in U[:-1]]+[(1,v) for v in V[:-1]]+[(u,1) for u in U[:0:-1]]+[(0,v) for v in V[:0:-1]]
 inner=[(.5+.58*(u-.5),.5+.58*(v-.5)) for u,v in boundary];ce=idx(.5,.5,0)
 def add_f(q):face.append([idx(x,y,0) for x,y in q]);uvfaces.append([tex('bottom',x,y) for x,y in q]);groups.append('bottom')
 for i,a in enumerate(boundary):
  j=(i+1)%len(boundary);b=boundary[j];ia=inner[i];ib=inner[j]
  add_f([a,b,ib]);add_f([a,ib,ia]);add_f([ia,ib,(.5,.5)])
 params=np.array(keys);V3=form(*params.T,relief=rel)/1000.;V3[:,1]-=V3[:,1].min()
 F=np.array(face);vs=V3[F];cr=np.cross(vs[:,1]-vs[:,0],vs[:,2]-vs[:,0]);ar=np.linalg.norm(cr,axis=1);assert np.min(ar)>1e-12
 # Per-chart edge discipline: shaped bullnose connects smoothly to the machined tread;
 # natural breaks have a different surface normal at their common silhouette.
 groups_s=['formed' if g in ('top','front') else g for g in groups];N={};uvtable={};uvlist=[];ni={};nl=[];faceout=[]
 for i,f in enumerate(face):
  for v in f:
   k=(v,groups_s[i]);N[k]=N.get(k,0.)+cr[i]
 for key,a in N.items():ni[key]=len(nl)+1;nl.append(unit(a))
 for i,f in enumerate(face):
  refs=[]
  for j,v in enumerate(f):
   uv=tuple(round(float(x),7) for x in uvfaces[i][j]);k=uvtable.get(uv)
   if k is None:k=len(uvlist)+1;uvtable[uv]=k;uvlist.append(uv)
   refs.append('%d/%d/%d'%(v+1,k,ni[v,groups_s[i]]))
  faceout.append('f '+' '.join(refs))
 out=['# Original authored cast stair-nose fragment; SI metres; +Y up, -Z forward; 1:1 native OBJ.','o CivicPrecastNosing_'+lod]+['v %.8f %.8f %.8f'%tuple(x) for x in V3]+['vt %.7f %.7f'%uv for uv in uvlist]+['vn %.7f %.7f %.7f'%tuple(n) for n in nl]+['s 1']
 prev=None
 for i,r in enumerate(faceout):
  if prev!=groups[i]:out.append('# chart '+groups[i]);prev=groups[i]
  out.append(r)
 filepath.write_text('\n'.join(out)+'\n')
 edge=collections.Counter(tuple(sorted((f[k],f[(k+1)%3]))) for f in face for k in range(3));assert set(edge.values())=={2}
 return {'tier':lod,'path':filepath.relative_to(D).as_posix(),'sha256':hashlib.sha256(filepath.read_bytes()).hexdigest(),'bytes':filepath.stat().st_size,'native_mm_bbox_xyz':list(np.ptp(V3,axis=0)*1000),'vertices':len(V3),'triangles':len(F),'tris_per_chart':dict(collections.Counter(groups)),'single_closed_shell_edge_incidence':sorted(set(edge.values())),'signed_volume_cc':float(np.einsum('ij,ij->i',vs[:,0],cr).sum()/6*1e6),'min_double_area_mm2':float(np.min(ar)*1e6),'uv_count':len(uvlist),'near_contact_points_under_0p6mm':int((V3[:,1]<.0006).sum())}
if __name__=='__main__':
 r=[builder(k,True,P/'meshes'/('SM_URB_CivicPrecastNosing_002_'+k+'.obj')) for k in ('Near','Far')];r.append(builder('Near',False,D/'proof/NoCoarseRelief.obj'))
 assert all(a['signed_volume_cc']>60 for a in r)
 (D/'proof/source-meshes.json').write_text(json.dumps({'asset':'F-CONCRETE-002','native_editable':'Original SI m Wavefront and deterministic parameter source; diagnostic no-coarse-relief mesh is not a second asset','meshes':r},indent=2)+'\n');print(json.dumps(r))
