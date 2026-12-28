"""Wicklow R1.3 real-time edit: the highest-density rubble of collinear contour/score stations across
the full central foot plate was not useful. Keep edge and groove stations where they belong; distribute
interior parameters evenly elsewhere. Preserve three closed, chipped solids and the complete supplier field."""
from pathlib import Path
import sys,json,hashlib
base,correct,cap,stock,dst=map(Path,sys.argv[1:]);code=cap.read_text();stop="sys.argv=[str(base),str(stock),str(dst)];exec(compile(s,str(base),'exec'),{'__name__':'__main__'})"
assert code.count(stop)==1
sys.argv=[str(cap),str(base),str(correct),str(stock),str(dst)];ctx={};exec(compile(code[:code.index(stop)],str(cap),'exec'),ctx);s=ctx['s'];old=s
s=s.replace('step=.052 if far else .0135','step=.095 if far else .054')
s=s.replace('seg=4 if far else 8','seg=3 if far else 5').replace('3 if far else 7','2 if far else 4').replace('2 if far else 4)) for k in range((2 if far else 4)+1)]\n rings=[]','2 if far else 3)) for k in range((2 if far else 3)+1)]\n rings=[]')
old='for c in [.221,.236]:zz.extend(c+.00215*vv for vv in ([-1.,-.5,0.,.5,1.] if far else [-1.,-.72,-.39,0.,.39,.72,1.]))';new='for c in [.221,.236]:zz.extend(c+.00215*vv for vv in [-1.,-.27,.27,1.])'
assert old in s;s=s.replace(old,new)
s=s.replace('if t<1:q-=.00138*(.5+.5*math.cos(math.pi*t))*k','if t<1:q-=.00138*(.5+.5*math.cos(math.pi*max(0.,(t-.27)/.73)))*k')
inject=""" # Re-map interior columns away from localized nose-chip stations before they enter the
 # score field. Preserve those stations on the last 16mm of the actual front arris.
 ncols=len(U);Ueven=[j/(ncols-1) for j in range(ncols)];orig_index={round(u,10):j for j,u in enumerate(U)};orig_z={round(z,7):j for j,z in enumerate(zz)}
 zmid=list(zz)
 # At interior X, redistribute redundant plan-corner arc loops. Keep shape of the two
 # individually tooled grooves rather than spending the entire back edge in dense 0.1mm rows.
 if n=='Walk':
  pairs=[(0,next(j for j,z in enumerate(zz) if abs(z-(.221-.00215))<1e-6)),(next(j for j,z in enumerate(zz) if abs(z-(.236+.00215))<1e-6),len(zz)-1)]
 else:pairs=[(0,len(zz)-1)]
 for j0,j1 in pairs:
  for j in range(j0+1,j1):
   zmid[j]=zz[j0]+(zz[j1]-zz[j0])*(j-j0)/(j1-j0)
 def plan(u,z,off):
  i=orig_index[round(u,10)];jj=orig_z[round(z,7)];x0=l+(r-l)*u
  if n=='Walk':
   spl=ease((z-fr+.080)/.057);u=Ueven[i]*(1.-spl)+u*spl
  x0=l+(r-l)*u;zp=ease(min(x0-l,r-x0)/.12);z=z*(1.-zp)+zmid[jj]*zp
"""
assert s.count(' def plan(u,z,off):\n')==1;s=s.replace(' def plan(u,z,off):\n',inject)
# The inner footprint loop in the underside uses the same x/z alignment as the pieces above. The
# existing compact inner cap remains valid even where perimeter x trails outer chip shaping.
s=s.replace("'revision':'r1.2-concave-foot'","'revision':'r1.3-purposeful-interior'")
(dst/'checks/walkway-LOD-derivation.json').write_text(json.dumps({'source':hashlib.sha256(base.read_bytes()).hexdigest(),'localized_corner_patch':hashlib.sha256(correct.read_bytes()).hexdigest(),'closed_foot_patch':hashlib.sha256(cap.read_bytes()).hexdigest(),'change':'Densify chipped outside edge and actual scribe silhouettes only locally. The two score floors are 1.161mm wide with a rounded V-shoulder. Same separate grooves, natural stone and floor interface. Native cast controls unchanged, not waived.'},indent=2)+'\n')
sys.argv=[str(base),str(stock),str(dst)];exec(compile(s,str(base),'exec'),{'__name__':'__main__'})
