"""Produce a new shared kiln lot through the existing high resolution clay master."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from brick import skin
def run(dest):
    box=[0,0,2400,2400]
    cells=[]
    for j in range(24):
        for i in range(12-j%2):
            a=i*200+100*(j%2);z=j*100;key=f'b{j:02}.{i:02}'
            rng=skin.rnd(('yard',key))
            cells.append(dict(id=key,rect_mm=[a+5,z+5,a+195,z+95],tone=int(rng.choice([1,2,3,4,5,6,7,8],p=[.04,.08,.12,.24,.20,.18,.11,.03])),setback_mm=float(rng.uniform(.1,2.15))))
    params=skin.read(ROOT/'brick/preset.json')
    params.update(samples_per_mm=2,mesh_mm=2,patch_mm=box,stock_seed=3501)
    dest.mkdir(parents=True,exist_ok=False)
    skin.surface(dest,params,domain=dict(bay='YARD/LOT7',patch_mm=box,brick_faces=cells,anchors=[],wear_stop_mm=2500))
if __name__=='__main__':run(Path(sys.argv[1]))
