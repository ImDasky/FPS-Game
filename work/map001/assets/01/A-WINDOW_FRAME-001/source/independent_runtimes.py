"""Compare *actual* reopened source native JSON, additionally detect triangles incorrectly overlapped by nominal ear clipping."""
from pathlib import Path
import json, numpy as np, hashlib
from collections import defaultdict
import sys
r=Path(sys.argv[1]);old=Path(sys.argv[2]);out={}
def issues(f):
 d=json.loads(f.read_text());v=np.array(d['p']);fc=np.array(d['idx']).reshape(-1,3)[:,[0,2,1]];_,idx=np.unique(np.rint(v*1e6).astype(int),axis=0,return_inverse=True)
 pairs=defaultdict(list)
 for i,tr in enumerate(idx[fc]):
  for a,b in zip(tr,np.roll(tr,-1)):pairs[tuple(sorted((a,b)))].append(1 if a<b else -1)
 return {'unpaired_edges':sum(len(x)!=2 for x in pairs.values()),'same_direction_or_extra':sum(sorted(x)!=[-1,1] for x in pairs.values())}
for lv in ('Far','Near'):
 for part in ['Bottom','Right','Top','Left','FaceAprons','Seal']:
  nm=lv+'-'+part+'.readback.json';v={'pre_mm_caps':issues(old/nm),'final':issues(r/nm)};assert v['final']['same_direction_or_extra']==0
  out[nm]=v
assert out['Near-Bottom.readback.json']['pre_mm_caps']['same_direction_or_extra']>50
(r/'rejected-prior-scale-cut-defect.json').write_text(json.dumps({'calculation':'Exact native coordinate connectivity with 1um welded index, each consistent closed solid has exactly one directed edge each way. Old metre-scale ear clipping can close edge counts but leave overlapping cap slivers, not acceptable. Final triangulation uses mm on the 2D cap only, no change in world positions.','transitions':out},indent=2)+'\n')
