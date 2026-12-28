"""Two deep sloping, counterprofiled stone reveals, each three plumb game-only ashlar pieces; actual
tight physical sockets between the structural return and stepped fixed glass housing. Separate dark
recessed blind carriers appear only inside the two-to-four-mm stone joints and prevent sky leaks."""
from pathlib import Path
import sys,json,hashlib,math
lib,prior,root=map(Path,sys.argv[1:]);assert hashlib.sha256((lib/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(lib));import part_io as io
io.OUT=root/'native';s=prior.read_text();ctx={'math':math};exec(s[s.index('def q(z)'):s.index('def sill(')],ctx);fillet,ears,Q,T=(ctx[n] for n in ['fillet','ears','quad','tri'])
co=[(.866,.012,.002),(.897,.012,.0015),(.901,.020,.0015),(.901,.095,.0012),(.908,.100,.0011),(.917,.112,.0017),(.918,.124,.0011),(.914,.132,.0011),(.917,.146,.0011),(.945,.200,.0025),(.946,.216,.002),(.938,.233,.0025),(.923,.247,.0009),(.908,.249,.0013),(.908,.260,.0012),(.899,.266,.0024),(.827,.266,.0026),(.817,.258,.0009),(.806,.253,.0022),(.805,.244,.0017),(.827,.203,.001),(.849,.149,.0013),(.866,.036,.0014)]
levels={'Left':[(0.,.767),(.771,1.724),(1.728,2.249)],'Right':[(0.,.732),(.736,1.663),(1.667,2.249)]}
def emit(far):
 gm=io.Mesh();bk=io.Mesh();rz=[]
 def solid(m,P,band,side,no,chamfer):
  lo,hi=band;L=hi-lo;U=[0.]
  for k,a in enumerate(P):U.append(U[-1]+math.dist(a,P[(k+1)%len(P)]))
  sign=1 if sum(p[0]*P[(i+1)%len(P)][1]-p[1]*P[(i+1)%len(P)][0] for i,p in enumerate(P))>0 else -1
  seam=.0030 if chamfer else .0009
  stations=([lo,lo+seam,hi-seam,hi] if far else [lo,lo+seam*.4,lo+seam,lo+.21*L,lo+.57*L,hi-seam,hi-seam*.4,hi]) if chamfer else [lo,hi]
  def trans(j,y):
   x,z=P[j];f=max(0,1.-min(y-lo,hi-y)/seam) if chamfer else 0.
   dx=(x-.872)*.032*f;dz=(z-.127)*.016*f
   return (x-dx if side=='Left' else 3.995-x+dx,y,z-dz)
  for u,v in zip(stations,stations[1:]):
   for k,p in enumerate(P):
    j=(k+1)%len(P);q=P[j];pts=[trans(k,u),trans(j,u),trans(j,v),trans(k,v)];nx=sign*(q[1]-p[1]);nz=-sign*(q[0]-p[0]);nx*=1 if side=='Left' else -1
    if abs(nz)>1.25*abs(nx):uv=[(.258+pt[0]/2.+.091*no,.43+pt[1]/2.+.126*no) for pt in pts]
    else:uv=[(.117+s/2.+.128*no,.24+pt[1]/2.+.126*no) for s,pt in zip([U[k],U[k+1],U[k+1],U[k]],pts)]
    Q(m,pts,uv,(nx,0,nz))
  for u,sg in [(lo,-1),(hi,1)]:
   for ix in ears(P):
    pts=[trans(j,u) for j in ix];T(m,pts,[(p[0]/2+.08*no,p[2]/2+.1*no) for p in pts],(0,sg,0))
 for side,lev in levels.items():
  for n,band in enumerate(lev):
   P=fillet(co,1 if far else 3);solid(gm,P,band,side,n,True);rz.append({'side':side,'floor_to_top_m':band,'profile_vertices':len(P)})
  # A sight-stopping dark inner bead lies behind the two open stone joints, not across the door or glass.
  P=[(.861,.083),(.903,.083),(.903,.093),(.864,.122),(.851,.163),(.840,.198),(.826,.196),(.844,.139)]
  solid(bk,P,(-.0005,2.246),side,0,False)
 out={}
 for geom,name in [(gm,'SegmentedStoneDoorReveals'),(bk,'ConcealedJambWeatherBacks')]:
  fn='SM_URB_Wicklow'+name+('_LOD1' if far else '')+'_008.obj';receipt=geom.save(fn);f=root/'native'/fn;f.write_text(f.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Map001 Wicklow Court stopped cast jamb reveal and registered weather backing, real +Y up metric source'))
  out[name]=receipt|{'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size}
 return {'files':out,'real_stone_jambs':rz,'functional_claim':'static visual assembly only'}
data={k:emit(v) for k,v in [('Near',False),('Far',True)]};(root/'checks/original-door-reveal-blocks.json').write_text(json.dumps(data,indent=2)+'\n');print([(k,[(n,p['triangles']) for n,p in v['files'].items()]) for k,v in data.items()])
