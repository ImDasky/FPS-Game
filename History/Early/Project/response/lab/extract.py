"""Freeze numerical inputs from the original masonry generator. No color enters this bridge."""
import numpy as np
from pathlib import Path
from PIL import Image
import sys,hashlib,json
P=Path(__file__).resolve().parent
src=Path(sys.argv[1])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src/'mesh.f32')==sha(P.parents[1]/'examples/master.f32')
def field(k):
    with Image.open(src/(k+'.png')) as im:
        a=np.asarray(im)
        assert a.shape==(3601,4801)
        return a[::-1][1000:2041,2080:3681].copy()
np.savez_compressed(P/'grain.npz',micro=field('micro'),clay=field('clay-mask'))
print('Reused crop X 720..1120, Z 1450..1710 mm')
