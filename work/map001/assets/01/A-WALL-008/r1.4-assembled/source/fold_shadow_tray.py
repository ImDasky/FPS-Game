"""The real three-piece face has two 4mm open joints. An independent folded dark reveal pan behind their
backs prevents daylight leaks without faking the visible stone joints or blocking the clear doorway."""
from pathlib import Path
import sys,hashlib,json,math
lib,prior,r=map(Path,sys.argv[1:]);sys.path.insert(0,str(lib));import part_io as io
io.OUT=r/'native';src=prior.read_text();ctx={'math':math};exec(src[src.index('def q(z)'):src.index('def sill(')],ctx);Q,T,ears=ctx['quad'],ctx['tri'],ctx['ears']
# Bounded at both ends by the true plaster throat; bottom does not intrude into the existing 2.20m clear passage.
S=[(.006,2.237),(.005,2.239),(.005,2.411),(.008,2.415),(.055,2.415),(.055,2.413),(.009,2.413),(.007,2.410),(.007,2.241),(.009,2.239),(.063,2.239),(.063,2.237)]
out={}
for far in [False,True]:
 pts=S if not far else [S[i] for i in [0,1,2,3,4,5,6,7,8,9,10,11]];m=io.Mesh();sg=1 if sum(p[0]*pts[(i+1)%len(pts)][1]-p[1]*pts[(i+1)%len(pts)][0] for i,p in enumerate(pts))>0 else -1;U=[0.]
 for i,p in enumerate(pts):U.append(U[-1]+math.dist(p,pts[(i+1)%len(pts)]))
 for i,p in enumerate(pts):
  j=(i+1)%len(pts);q=pts[j];v=[(.871,p[1],p[0]),(3.124,p[1],p[0]),(3.124,q[1],q[0]),(.871,q[1],q[0])];Q(m,v,[(x[0]/.8,b/.8) for x,b in zip(v,[U[i],U[i],U[i+1],U[i+1]])],(0,-sg*(q[0]-p[0]),sg*(q[1]-p[1])))
 for x,side in [(.871,-1),(3.124,1)]:
  for tri in ears(pts):
   v=[(x,pts[j][1],pts[j][0]) for j in tri];T(m,v,[(k[2]/.8,k[1]/.8) for k in v],(side,0,0))
 fn='SM_URB_WicklowFoldedOverlightBackplate'+('_LOD1' if far else '')+'_008.obj';q=r/'native'/fn;a=m.save(fn);q.write_text(q.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Wicklow Court folded dark blind receiver. Same state, no surplus distant behind-wall detail.'))
 out[fn]=a|{'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size}
(r/'checks/real-folded-light-seal.json').write_text(json.dumps(out,indent=2)+'\n')
