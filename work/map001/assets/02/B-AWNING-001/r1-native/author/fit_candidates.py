"""Rank minimally rotated decorative source placements, not structural engineering. Feed the full prior original native receiver grid (TALLO_RAW_RECEIVER)."""
from pathlib import Path
import json,numpy as np,os
from scipy.optimize import linprog
p=Path(__file__).resolve().parents[1]/'proof';src=Path(os.getenv('TALLO_RAW_RECEIVER',str(p/'mount-grid-private.json')));raw=json.loads(src.read_text());pts=np.array([[o+x,y]for o in [-1167,-400,400,1167]for x in [-29,0,29]for y in [97,143,190,242,291,341,390,437,484]]);c=[]
for r in raw:
 if r['max_back_plate_gap_mm']>5.:continue
 Z=np.asarray(r['sample_grid_depths_mm']);M=np.c_[pts,np.ones(len(pts)),np.zeros(len(pts))];M2=np.c_[-pts,np.zeros(len(pts)),-np.ones(len(pts))];A=np.r_[M,M2];b=np.r_[Z,-Z];o=linprog([0,0,-1,1],A_ub=A,b_ub=b,bounds=[(-.0028,.0028),(-.0038,.0038),(None,None),(None,None)],method='highs');assert o.success;a,t,lo,hi=o.x;c.append({'xy_mm':r['origin_xy_mm'],'axis_local_x_to_z':a,'axis_local_y_to_z':t,'projected_min_max_depth_mm':[lo,hi],'fitted_coarse_span_mm':hi-lo,'original_rigid_coarse_mm':r['max_back_plate_gap_mm']})
c.sort(key=lambda d:d['fitted_coarse_span_mm']);(p/'mount-fit-candidates.json').write_text(json.dumps(c[:10],indent=2)+'\n')
