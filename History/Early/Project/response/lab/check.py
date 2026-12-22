"""Verify production-study controls on actual packed file bytes. No approvals or GPU assertions."""
import numpy as np,json,sys
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]))
from response import bridge
from response.signals import channels,mip,mean2,lin,srgb,check
from quality import digest
def sample(f):
    folder=P/'inputs'/f
    meta=bridge.read(folder/'report.json')
    for k,d in meta['digests'].items():check(digest(folder/k)==d,'Study drift '+k)
    m=bridge.unpack(dict(base_png=folder/'color2.png',normal_png=folder/'normal1.png',pack_png=folder/'pack3.png'))
    channels(m)
    def read(k):
        with Image.open(folder/(k+'.png')) as im:return np.asarray(im)[::-1]
    pack=read('pack3');dry=read('pack1');events=read('events');areas=read('regions')
    check(np.array_equal(pack[...,1:],dry[...,1:]),'Film rewrites base response')
    check(not dry[...,0].any() and np.array_equal(pack[...,0],events[...,2]) and np.any(pack[...,0]),'Coat binding')
    wet=read('color2');service=read('color1')
    check((wet<=service).all() and (wet<service).any(),'Pore demonstration inconsistent')
    if f=='metal':
        check(np.array_equal(areas[...,2],pack[...,2]),'Wrong conductive core')
        # Test only intact paint with no oxide, erosion or fractional coverage.
        paint=(areas[...,0]==255)&(events[...,0]==0)&(areas[...,1]==0)&(areas[...,2]==0)
        check(np.all(events[...,1][paint]<=1),'Sealed core absorbs water')
    else:check(not pack[...,2].any(),'Metallic ceramic')
    seq={}
    for side in 'LR':
        for i in [1,2,3]:
            seq[side+str(i)+'-'+str(i+1)]=bridge.frame_change(P/'plates'/(f+'-'+side+str(i)+'.png'),P/'plates'/(f+'-'+side+str(i+1)+'.png'))
    for i in range(1,5):
        seq['reverse'+str(i)]=bridge.frame_change(P/'plates'/(f+'-L'+str(i)+'.png'),P/'plates'/(f+'-R'+str(i)+'.png'))
    levels=[]
    for level in range(1,5):
        m=mip(m);channels(m)
        levels.append(dict(level=level,grid=list(m['roughness'].shape),mean_film=float(m['film'].mean()),mean_metal=float(m['metallic'].mean()),normal_loss=float((1-np.linalg.norm(m['moment'],axis=2)).mean()),mean_roughness_proxy=float(m['roughness'].mean())))
    return dict(material=f,coverage=meta['coverage'],dry_to_damp_linear_rgb_mean_drop=meta['wet_change_linear'],paired_plates=seq,levels=levels)
if __name__=='__main__':
    print(json.dumps(dict(scope='Original procedural studies. Code-value frame differences are diagnostics only. No response measurement or engine run.',brick=sample('brick'),metal=sample('metal')),indent=2))
