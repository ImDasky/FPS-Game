"""Original procedural color/roughness/normal maps backing real concrete geometry."""
from pathlib import Path
import numpy as np
from PIL import Image

output=Path(__file__).resolve().parent/"textures"
output.mkdir(exist_ok=True)
size=1024
v,u=np.mgrid[:size,:size].astype(np.float32)/size
rng=np.random.default_rng(42193)

def n(scale,count):
    out=np.zeros_like(u)
    for _ in range(count):
        x,y=rng.integers(-scale,scale+1,2)
        if x==0 and y==0: x=1
        out+=np.cos(2*np.pi*(u*x+v*y)+rng.uniform(-np.pi,np.pi))
    return out/np.sqrt(count*.5)
def image(file,array):
    Image.fromarray(np.clip(np.rint(array*255.),0,255).astype(np.uint8)).save(output/(file+".png"),compress_level=7)
def norm(file,height,amp):
    nn=np.stack((-(np.roll(height,-1,1)-np.roll(height,1,1))*amp,
                (np.roll(height,-1,0)-np.roll(height,1,0))*amp,np.ones_like(height)),axis=2)
    nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    image(file,(nn+1)*.5)
cloud=n(7,15)*.61+n(19,20)*.39
calcium=np.clip((n(31,22)-.31)*.49,0,1)**2
sand=n(158,34)*.65+n(231,33)*.35
pore=np.clip((n(113,28)-.77)*.49,0,1)**1.8
grit=np.clip((n(71,29)-.57)*.5,0,1)**1.8
tooling=np.sin((v*26+.23*n(12,17))*2*np.pi)*.013
weather=np.clip(cloud*.28+n(12,17)*.13-.10,0,.54)
for name,color,variation in (
  ("cast",(.52,.500,.453), .030*cloud+.018*calcium+.016*sand-.12*pore-.056*weather+tooling),
  ("cut",(.575,.555,.499), .024*cloud+.061*calcium+.018*sand-.142*pore+.055*grit),
  ("quartz",(.69,.669,.601), .021*cloud+.043*calcium+.015*sand-.048*pore),
  ("basalt",(.324,.321,.308), .023*cloud+.051*calcium+.016*sand-.036*pore),
  ("ochre",(.541,.482,.376), .026*cloud+.027*calcium+.011*sand-.036*pore),
):
    image(name+"_base",np.array(color)+variation[:,:,None]*[1.,.94,.91])
image("cast_rough",.78 + .037*cloud+.05*pore-.024*calcium)
image("fracture_rough",.85+.042*cloud+.046*pore-.032*grit)
image("mineral_rough",.72+.077*calcium+.033*cloud-.044*pore)
norm("cast_normal",.26*sand-.70*pore+.13*grit+tooling, .78)
norm("fracture_normal",.30*sand-.66*pore+.33*grit, .98)
norm("mineral_normal",.19*sand-.38*pore+.28*calcium, .58)
