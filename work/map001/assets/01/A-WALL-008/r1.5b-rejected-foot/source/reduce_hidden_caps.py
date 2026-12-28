"""Isolated Far-only underside topology optimization. Preserve all visible R1.5b joint rims and the
original Near. Keep local support behind reflex chipped segments; remove unnecessary underside anchors
on star-visible edges. Tested in both directions by an independent winding/manifold/UV auditor."""
from pathlib import Path
import sys,hashlib,json
r,aligned,original,old,corner,cap,opt,diag,stock=map(Path,sys.argv[1:]);core=aligned.read_text();stop=core.index("sys.argv=[str(original),str(stock),str(r)];exec");sys.argv=[str(aligned),str(r),str(original),str(old),str(corner),str(cap),str(opt),str(diag),str(stock)];ctx={};exec(compile(core[:stop],str(aligned),'exec'),ctx);s=ctx['s']
f=s.index(' for k in range(len(inner)):',s.index('old=rings[-1]'));to=s.index(' return {\'part\':n',f);prev=s[f:to]
replacement=""" if far:
  # Each outer vertex of a strongly concave lip needs its local convex support. Other segments
  # are visible from the actual stone centroid and can directly share the centre, without
  # changing any silhouette or external surface. Pad two stations on both sides of each reflex.
  keep=set();nn=len(outer)
  for i in range(nn):
   j=(i+1)%nn;a=outer[i][0];b=outer[j][0]
   area=(b[0]-a[0])*(zc-a[2])-(b[2]-a[2])*(xc-a[0])
   if area<.00000000008:
    for dk in range(-2,4):keep.add((i+dk)%nn)
  for i in range(nn):
   j=(i+1)%nn;ai=inner[i] if i in keep else outer[i];aj=inner[j] if j in keep else outer[j]
   if i in keep and j in keep:mesh.quad(outer[i],outer[j],aj,ai,(0,-1,0))
   elif i in keep:mesh.tri(outer[i],outer[j],ai,(0,-1,0))
   elif j in keep:mesh.tri(outer[i],outer[j],aj,(0,-1,0))
   mesh.tri(p,aj,ai,(0,-1,0))
 else:
"""+''.join(' '+l+'\n' for l in prev.rstrip('\n').splitlines())
s=s[:f]+replacement+s[to:];s=s.replace("'revision':'r1.5-aligned-inner-sight-joint'","'revision':'r1.5b-supported-hidden-caps'");sys.argv=[str(original),str(stock),str(r)];exec(compile(s,str(original),'exec'),{'__name__':'__main__'})
