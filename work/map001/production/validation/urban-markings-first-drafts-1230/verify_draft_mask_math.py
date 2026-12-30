"""Independent numerical source-mask behavior only, not GPU or actual rendered evidence."""
import json,math,sys,hashlib
from pathlib import Path
import numpy as np
N=1250; period=2.5; step=period/N
xy=(np.arange(N)+.5)*step-1.25
x,y=np.meshgrid(xy,xy)
def rect(x,y,half_x,half_y):return np.maximum(abs(x)-half_x,abs(y)-half_y)
def signed(x,y,kind):
 if kind==0:return np.minimum(rect(x+.6,y,.16,.95),np.minimum(rect(x,y,.16,.95),rect(x-.6,y,.16,.95)))
 if kind==1:
  shaft=rect(x,y+.20,.11,.48)
  head=np.maximum(abs(x)-.42*(.65-y)/.47,np.maximum(.18-y,y-.65))
  return np.minimum(shaft,head)
 return np.full_like(x,10.0)
def smooth_mask(dist):
 t=np.clip((dist+.002)/.004,0,1)
 return 1-t*t*(3-2*t)
mask=[smooth_mask(signed(x,y,k)) for k in (0,1)]
binary=[m>=.5 for m in mask]
def components_rows(b):
 # 4-connected component count with row run unions, not image inspection.
 parent=[];previous=[]
 def find(i):
  while parent[i]!=i: parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(a,b):
  a,b=find(a),find(b)
  if a!=b:parent[b]=a
 for row in b:
  d=np.diff(np.r_[False,row,False].astype(np.int8))
  runs=list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
  current=[]
  for lo,hi in runs:
   k=len(parent);parent.append(k)
   for l,h,j in previous:
    if max(lo,l)<min(hi,h):union(k,j)
   current.append((lo,hi,k))
  previous=current
 return len({find(i) for i in range(len(parent))})
area=[float(m.sum()*step**2) for m in mask]
comps=[components_rows(b) for b in binary]
intersection=np.count_nonzero(binary[0]&binary[1]);union=np.count_nonzero(binary[0]|binary[1]);jaccard=intersection/union
def p(x,y,k):return float(smooth_mask(np.array(signed(np.array(x),np.array(y),k))))
rot=smooth_mask(signed(y,-x,1))
rot_delta=float(np.max(abs(rot-np.rot90(mask[1],k=-1))))
# Increasing source y is increasing array row. f(y,-x)[i,j] = f_original[N-1-j,i], equivalent to np.rot90(k=-1); audited 3x3 index mapping.
rot_expected=smooth_mask(signed(y,-x,1))
checks={
 "crosswalk_three_components":comps[0]==3,
 "crosswalk_expected_area_2pct":abs(area[0]-1.824)<1.824*.02,
 "arrow_single_component":comps[1]==1,
 "arrow_distinct_area":.33<=area[1]<=.43,
 "distinct_geometry_not_recolor":jaccard<.30,
 "crossing_bar_centers":all(p(a,0,0)>.999 for a in [-.6,0,.6]),
 "crossing_gap":max(p(-.3,0,0),p(.3,0,0))==0,
 "arrow_shaft_vs_head":p(.0,-.4,1)>.999 and p(.25,-.4,1)==0 and p(.25,.22,1)>.999,
 "unknown_mode_zero_negative":float(smooth_mask(signed(x,y,9)).max())==0,
 "out_of_domain_center_negative":float(smooth_mask(signed(x-10,y-10,1)).max())==0,
 "no_mask_at_fixture_border":all(max(float(m[0].max()),float(m[-1].max()),float(m[:,0].max()),float(m[:,-1].max()))==0 for m in mask),
 "rotation_preserves_area_and_rotates_footprint":abs(float(rot.sum()*step**2)-area[1])<1e-12 and float(np.max(abs(rot-mask[1])))>.99 and rot_delta<1e-12,
}
checks={k:bool(v) for k,v in checks.items()}
report={"scope":"Dense numerical evaluation of independently transcribed analytic source shader masks; no image output or native GPU claim","sample_count_per_mask":N*N,"spacing_m":step,"area_m2":area,"components":comps,"intersection_over_union":jaccard,"rotated_comparison_max":rot_delta,"checks":checks,"pass_count":sum(checks.values()),"count":len(checks)}
Path(sys.argv[1]).write_text(json.dumps(report,indent=2)+"\n")
print(report)
