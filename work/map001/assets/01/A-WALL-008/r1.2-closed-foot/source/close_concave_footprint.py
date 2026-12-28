"""Final source closure for Wicklow Court three weatherstones. A global bottom fan cannot triangulate
the true concave hand-nipped front arris. Split by a nearby rectangular inner loop with aligned stations
and cap the remaining convex center. Never flatten the real chips or silently disable face checks."""
from pathlib import Path
import hashlib,json,sys
base,correct,stock,dst=map(Path,sys.argv[1:]);fix=correct.read_text()
assert hashlib.sha256(base.read_bytes()).hexdigest()=='18d3be4437bf1b77d03c6a0bf202d6fed019ea73d09ceddf3a803c9551f48225';assert hashlib.sha256(correct.read_bytes()).hexdigest()=='5a3ce86be8fb52d9f75baf1928d49086374354046f5343099c9451aecf49e43d'
sys.argv=[str(correct),str(base),str(stock),str(dst)]
env={};exec(compile(fix[:fix.index('# Same retained source')],str(correct),'exec'),env);s=env['s'];start=s.index(' xc=(l+r)/2.;zc=(re+fr)/2.;uc,vc=UV(s,xc,zc);p=');end=s.index(" return {'part':n",start)
source=""" # The real street-edge defects make the outline locally concave: triangulate a short strip
 # against an inner convex boundary, never a possibly outside global fan. Match every perimeter
 # station before capping the simple interior.
 xc=(l+r)/2.;zc=(re+fr)/2.;uc,vc=UV(s,xc,zc);p=((xc,0.,zc),(uc,1-vc),(0,-1,0))
 def bottom(x,z):
  ux,vy=UV(s,x,z);return ((x,0.,z),(ux,1.-vy),(0.,-1.,0.))
 old=rings[-1];outer=[bottom(row[0][0],row[0][2]) for row in old];inner=[]
 for i,j in edges:
  x=l+(r-l)*U[i];z=zz[j]
  xx=x+.055*(1.-ease((x-l)/.142))-.055*(1.-ease((r-x)/.142))
  zz0=z+.038*(1.-ease((z-re)/.101))-.038*(1.-ease((fr-z)/.101))
  inner.append(bottom(xx,zz0))
 for k in range(len(inner)):
  j=(k+1)%len(inner);mesh.quad(outer[k],outer[j],inner[j],inner[k],(0,-1,0));mesh.tri(p,inner[k],inner[j],(0,-1,0))
"""
s=s[:start]+source+s[end:];s=s.replace("'revision':'r1.1-corner-local'","'revision':'r1.2-concave-foot'")
(dst/'checks/closure-provenance.json').write_text(json.dumps({'original_native_author':hashlib.sha256(base.read_bytes()).hexdigest(),'unchanged_localized_corner_patch':hashlib.sha256(correct.read_bytes()).hexdigest(),'issue':'The flat bottom of an actual concave chipped stone was invalidly fanned to its global center. Only change is the underside triangulation; three original walking surfaces and primary material are retained unchanged.'},indent=2)+'\n')
sys.argv=[str(base),str(stock),str(dst)];exec(compile(s,str(base),'exec'),{'__name__':'__main__'})
