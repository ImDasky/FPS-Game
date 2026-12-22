"""Compare a strict lookup threshold to a fixed physical selection on one synthetic repeat."""
import numpy as np
from make import layout,HOME
import json,sys
from pathlib import Path
def screen_trial(folder):
    a=np.load(folder/'05_edge.npy')
    u,v=np.meshgrid((np.arange(256)+.5)/256,(np.arange(256)+.5)/256)
    _,margin=layout(u,v)
    anchors=(margin>0)&(margin<=12)
    rows=[]
    for _ in range(6):
        n=len(a)
        tex=a[(v*n).astype(int),(u*n).astype(int)]
        chosen=tex>.5
        rows.append(dict(width=n,mean_weight=float(a.mean()),fraction_over_half=float((a>.5).mean()),
                         fraction_equal_half=float((a==.5).mean()),reference_anchors=int(anchors.sum()),
                         mask_anchors=int(chosen.sum()),missed=int((anchors&~chosen).sum()),
                         outside=int((chosen&~anchors).sum())))
        a=a.reshape(n//2,2,n//2,2).mean((1,3))
    return dict(conditions='Fixed grid of 256 by 256 candidate locations, one 1600 mm square test patch, nearest reads after 2 by 2 box filtering. Strict > 0.5 comparison. Analytical test uses 0 < inward margin <= 12 mm.',results=rows)
if __name__=='__main__':
    print(json.dumps(screen_trial(Path(sys.argv[1]) if len(sys.argv)>1 else HOME/'bench'),indent=2))
