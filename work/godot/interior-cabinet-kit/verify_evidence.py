"""Read matched native frames and check image/record integrity (no image editing)."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path
from statistics import mean,median
from PIL import Image

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(path,sha,shape):
    assert digest(path)==sha
    with Image.open(path) as im:
        assert im.size==shape
        return im.convert('RGB')

def clip(b,shape):
    x0,y0,x1,y1=b
    return max(0,x0),max(0,y0),min(shape[0],x1),min(shape[1],y1)

def delta(a,b,roi):
    x0,y0,x1,y1=clip(roi,a.size)
    ps=[]
    l=lambda p:sum(x*y for x,y in zip(p,(.2126,.7152,.0722)))
    for y in range(y0,y1):
        for x in range(x0,x1):
            A,B=a.getpixel((x,y)),b.getpixel((x,y))
            ps.append((max(abs(q-z) for q,z in zip(A,B)),l(B)-l(A)))
    return {'roi':[x0,y0,x1,y1],'pixels':len(ps),
            'max_channel_delta_median':round(median(x[0] for x in ps),3),
            'fraction_changing_by_gt_8_rgb8':round(sum(x[0]>8 for x in ps)/len(ps),4),
            'mean_signed_display_luma_change':round(mean(x[1] for x in ps),3)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    a=p.parse_args()
    folder=a.folder
    r=json.loads((folder/'result.json').read_text())
    assert r['stock_scene_restored_in_process'] and not r['runtime_files_touched']
    assert r['asset_library_sha256']==digest(folder/'Relay05-Center-Rear-Cabinet.blend')
    cases=list(product(('reach','reverse'),('stock','built','floating'),('finished','clay')))
    names=['-'.join(k)+'.png' for k in cases]
    assert set(r['renders'])==set(names)
    ims={k:read(folder/name,r['renders'][name]['sha256'],tuple(r['settings']['resolution']))
         for k,name in zip(cases,names)}
    view_checks = {}
    for view in ('reach','reverse'):
        pp=r['proof']['built'][view]['floor_below_shoe']['pixel_from_registered_target']
        cx,cy=map(round,pp)
        # We study the close corner, the long inset toe band, and retained control
        # appearances separately. Pixel differences support, never replace,
        # the geometric floor and component witness checks.
        heel=(cx-17,cy-13,cx+17,cy+8)
        toe=(149,cy-30,332,cy+8)
        controls=(169,51,320,270)
        out={}
        for surf in ('finished','clay'):
            A=ims[view,'stock',surf];B=ims[view,'built',surf];C=ims[view,'floating',surf]
            out[surf] = {'stock-vs-built-toe':delta(A,B,toe),'built-vs-lifted-heel':delta(B,C,heel),
                         'built-vs-lifted-retained-upper-controls':delta(B,C,controls)}
        view_checks[view]=out
    for state,gap in (('built',0),('floating',32)):
        assert len(r['proof'][state]['physical_bearing_gaps_mm'])==4
        assert all(abs(v-gap)<.001 for v in r['proof'][state]['physical_bearing_gaps_mm'].values())
    assert all(len(v['samples'])==5 for v in r['floor_samples'].values())
    assert r['proof']['built']['reach']['near_bearing_edge']['first_object'].startswith('G78 / Bearing shoe')
    assert r['proof']['floating']['reach']['near_bearing_edge']['first_object']=='05 / Signal room'
    for view in ('reach','reverse'):
        for part in ('retained_meter','grille'):
            assert r['proof']['stock'][view][part]==r['proof']['built'][view][part]==r['proof']['floating'][view][part]
    result={'run_receipt_sha256':digest(folder/'result.json'),'asset_sha256':r['asset_library_sha256'],
            'image_hashes_checked':len(ims),'target_plane':'original stock atmosphere/camera; same row/lights, no post edits',
            'view_checks':view_checks,
            'scope':'Blender native readback, pixel statistics not visibility, viewing and scene quality remain separate.'}
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
