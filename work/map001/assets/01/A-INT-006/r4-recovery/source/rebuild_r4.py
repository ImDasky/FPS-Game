"""Original Dovebank recovery R4; NOT a byte reconstruction or renaming of the unavailable R3.
Python rebuild_r4.py EXACT_R1_FOLDER NEW_OUTPUT
All unaffected parts come from the project's 42-file verified R1 source release. Stages ONLY
four changed files: two new actual trim objects and two sills with manually defined scan UVs.
Does not overwrite R1 or claim to recreate a Blender archive."""
from pathlib import Path
import sys,math,hashlib,json
r,o=map(Path,sys.argv[1:3]);o.mkdir(parents=True,exist_ok=True)
for fn,sh in [('form_wet_bay.py','6e648d6532239d0ade304906569169244ae59717fbbba2e95f6d128388404239'),('part_io.py','2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240')]:
 assert hashlib.sha256((r/'source'/fn).read_bytes()).hexdigest()==sh
sys.path.insert(0,str(r/'source'));import form_wet_bay as wet,part_io as io
io.OUT=o
# Depth, left/right inset, lower inset, upper inset, original corner radius. These are the actual original core section stations.
datum=[(.237,-.0002,-.0002,-.0002,.010),(.2357,.0022,.0021,.0029,.009),(.2311,.0055,.006,.007,.008),(.225,.009,.010,.012,.008),(.218,.010,.010,.013,.008)]
def at(z,far):
 R=[datum[i] for i in (0,2,3,4)] if far else datum
 if z>=R[0][0]:return R[0][1:]
 for a,b in zip(R,R[1:]):
  if a[0]>=z>=b[0]:
   t=(a[0]-z)/(a[0]-b[0]);return tuple(a[i]+(b[i]-a[i])*t for i in range(1,5))
 raise ValueError(z)
# Closed formed sheet section. 4.9 mm rolled nose, real hollow hem and variable-depth jamb/head receiver.
# The back face follows the actual plaster at each Near/Far profile: a 30 micron fit tolerance, not intersecting surfaces.
rim=[(.239,.00052),(.244,.00052),(.2479,.00052),(.2495,.00081),(.25055,.00151),(.25112,.00249),(.25115,.00352),(.25079,.00461),(.25002,.00531),(.24891,.00565),(.24743,.00564),(.24637,.00510),(.24661,.00453),(.24754,.00455),(.24852,.00452),(.24922,.00427),(.24981,.00368),(.24998,.00275),(.24972,.00208),(.24915,.00173),(.2479,.00161),(.244,.00161),(.239,.00161),(.237,.00118),(.2357,.00118),(.2311,.00118),(.2295,.00118),(.229,.00098),(.2289,.00020),(.2292,.00003),(.2311,.00003),(.2357,.00003),(.23655,.00003),(.237,.00038),(.23865,.00046)]
def formed(far):
 m=io.Mesh();s=rim if not far else [rim[i] for i in (0,2,4,6,8,9,11,12,14,16,17,19,20,22,23,25,26,28,29,30,32,33,34)]
 contours=[]
 for z,d in s:
  xx,lo,up,rad=at(z,far);rr=max(.0017,rad-d)
  contours.append(io.contour(wet.L+xx+d,wet.R-xx-d,wet.B+lo+d,wet.T-up-d,rr,z,2 if far else 8))
 for a,b in zip(contours,contours[1:]+contours[:1]):wet.band(m,a,b,.32)
 return m
def traced_sill(far):
 m=wet.sill(far)
 # Use one unique photographed tile field for each sill including its rolled edge. Explicit continuous UV along the
 # cross-section eliminates false grout lines across continuous fired units. Three-mm splices remain real model joints.
 ls=[(1.274,1.7315,0,2),(1.7345,2.2655,2,1),(2.2685,2.726,4,3)]
 X=[8,417,826,1239,1648,2056];Y=[5,414,825,1235,1644,2053]
 S=[(.107,.968),(.115,.961),(.1214,.960),(.214,.960),(.222,.961),(.232,.965),(.265,.965),(.268,.966),(.2691,.968),(.2690,.9715),(.2672,.9736),(.2635,.9743),(.236,.9749),(.205,.9760),(.150,.978),(.111,.979),(.107,.977)]
 steps=[0.];v=list(m.p)
 for a,b in zip(S,S[1:]+S[:1]):steps.append(steps[-1]+math.dist(a,b))
 perf=steps[-1];m.u={};out=[]
 for f in m.f:
  p=[v[p-1] for p,u,n in f];xp=sum(pt[0] for pt in p)/3
  a,b,col,row=next(e for e in ls if e[0]-.00001<=xp<=e[1]+.00001)
  u0=X[col]+14.;uc=(X[col]+X[col+1])*.5;vc=(Y[row]+Y[row+1])*.5;k=(X[col+1]-X[col]-28.)/(b-a)
  is_end=(max(pt[0] for pt in p)-min(pt[0] for pt in p))<1e-7
  if is_end:uv=[((uc+(pt[2]-.187)*k)/2048.,1-(vc-(pt[1]-.97)*k)/2048.) for pt in p]
  else:
   ss=[steps[S.index((round(z,5),round(y,5)))] for x,y,z in p]
   if max(ss)-min(ss)>perf*.5:ss=[s+perf if s<perf*.5 else s for s in ss]
   uv=[((u0+(pt[0]-a)*k)/2048.,1-(vc+(s-perf*.5)*k)/2048.) for pt,s in zip(p,ss)]
  out.append([(row0[0],m.add(m.u,q),row0[2]) for row0,q in zip(f,uv)])
 m.f=out;return m
rows=[]
for far in [False,True]:
 for n,c in [('RolledTileEdgeTermination',formed),('ThreeFiredReturnSills',traced_sill)]:
  name='SM_URB_'+n+('_LOD1' if far else '')+'_006.obj';rows.append(c(far).save(name))
if __name__=='__main__':print(json.dumps(rows,indent=2))
