"""Adapt the retained 03.1 mould to a new closed side wall, independent of the opening."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
sys.path.insert(0,str(ROOT))
from brick import skin

def layout(site):
    wall=dict(bay=site['id'],patch_mm=[0,0,site['width'],site['height']],wear_stop_mm=site['width']+220,anchors=[],brick_faces=[])
    for j in range(site['height']//100):
        lot=next(l for l in reversed(site['lots']) if j>=l[0])
        for i in range(site['width']//200+j%2):
            id=f'{j:02}.{i:02}'
            a=i*200-100*(j%2);b=j*100
            rnd=skin.rnd((site['id'],site['seed'],id))
            tone=int(round(max(0,min(8,rnd.normal(4.4,1.5)))))
            wall['brick_faces'].append(dict(id=id,rect_mm=[a+5,b+5,a+195,b+95],tone=tone,
                       setback_mm=round(float(rnd.uniform(.15,2.4)),3),lot=lot[1],tint=lot[2]))
    return wall

def run(folder):
    folder.mkdir(exist_ok=False,parents=True)
    site=skin.read(P/'site.json');wall=layout(site)
    params=skin.read(ROOT/'brick/preset.json')
    params.update(patch_mm=wall['patch_mm'],samples_per_mm=2,mesh_mm=2,stock_seed=site['seed'])
    skin.save(folder/'domain.json',wall)
    skin.surface(folder,params,domain=wall)


def replacement(folder):
    dest=folder/'renew';dest.mkdir()
    site=skin.read(P/'site.json');wall=layout(site)
    wall['bay']+='.renew'
    wall['patch_mm']=[1260,660,580,380]
    params=skin.read(ROOT/'brick/preset.json')
    params.update(patch_mm=wall['patch_mm'],samples_per_mm=2,mesh_mm=2,stock_seed=site['seed']+1,wear_strength=.12,form_strength=.7,joint_seed=39)
    skin.surface(dest,params,domain=wall)

if __name__=='__main__':
    folder=Path(sys.argv[1]);run(folder);replacement(folder)
