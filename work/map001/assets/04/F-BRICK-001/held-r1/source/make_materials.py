"""Pinned CC0 exterior inputs and original interior/mortar maps for F-BRICK-001."""
import hashlib,io,json,sys,zipfile
from pathlib import Path
import numpy as np
from PIL import Image

S=Path(__file__).resolve().parent
OUT=S/"textures";OUT.mkdir(exist_ok=True)
archive=Path(sys.argv[1])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=="e782057e2b779e6a128bc0a8c49a72a4362d9eeb140ee578f53a992d91f99b9f"
roles={"Color":"scan_color","NormalGL":"scan_normal","Roughness":"scan_rough","Displacement":"scan_height16"}
raw_proof={}
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for role,target in roles.items():
        name=f"Bricks085_2K-PNG_{role}.png"
        b=z.read(name)
        (OUT/(target+".png")).write_bytes(b)
        raw_proof[role]={"vendor_name":name,"sha256":hashlib.sha256(b).hexdigest()}
height=np.asarray(Image.open(OUT/"scan_height16.png"),dtype=np.float32)
col=np.asarray(Image.open(OUT/"scan_color.png"),dtype=np.int16)
assert height.shape==(1024,2048)
# Rectangle edges are pixel-space mappings into the intact atlas. No editing, repaint or printed joints.
boxes={"front":[484,379,616,415],"back":[1404,668,1536,702],
       "top":[1505,811,1628,846],"bottom":[790,518,894,550],"heel":[154,590,233,624]}
grid={}
for face,(x0,y0,x1,y1) in boxes.items():
    im=col[y0:y1,x0:x1]
    red_over_blue=(im[:,:,0]-im[:,:,2]>30).mean()
    assert red_over_blue>.90,(face,red_over_blue)
    patch=height[y0:y1,x0:x1]
    q1,q2=np.quantile(patch,[.08,.92])
    assert q2>q1
    points=np.clip((patch-q1)/(q2-q1)-.5,-.5,.5)
    # Geometry sampling grid, never a claim about vendor-measured displacement depth.
    sy=np.round(np.linspace(0,y1-y0-1,16)).astype(int);sx=np.round(np.linspace(0,x1-x0-1,32)).astype(int)
    grid[face]={"pixels":[x0,y0,x1,y1],"warm_pixel_fraction":round(float(red_over_blue),5),
                "local_height_normalized":np.round(points[np.ix_(sy,sx)],5).tolist()}
(S/"scan_isolation.json").write_text(json.dumps({
    "artist_credit":"ambientCG Bricks085, CC0 1.0","official_source":"https://ambientcg.com/view?id=Bricks085",
    "official_license":"https://docs.ambientcg.com/license/",
    "technique":"Supplier surface photogrammetry of an exterior wall, applied via UV-isolated intact face regions only.",
    "source_width":2048,"source_height":1024,"nominal_supplier_tile_m":[2.4,1.2],
    "vendor_bytes":raw_proof,"isolated_regions":grid},indent=2)+"\n")
N=512
v,u=np.mgrid[:N,:N].astype(np.float32)/N
r=np.random.default_rng(984)
def n(s,k):
    q=np.zeros_like(u)
    for i in range(k):
        a,b=r.integers(-s,s+1,2)
        if a==b==0:b=1
        q+=np.cos(2*np.pi*(a*u+b*v)+r.uniform(-np.pi,np.pi))
    return q/np.sqrt(.5*k)
def img(name,array):
    Image.fromarray(np.clip(np.rint(array*255),0,255).astype(np.uint8)).save(OUT/(name+".png"),compress_level=6)
def norm(label,h,s):
    x=(np.roll(h,1,1)-np.roll(h,-1,1))*s
    y=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    q=np.stack((x,y,np.ones_like(h)),2);q/=np.linalg.norm(q,axis=2,keepdims=True)
    img(label,(q+1)*.5)
cloud=n(12,19); grain=n(113,28)*.72+n(201,31)*.28
pore=np.clip((n(80,28)-.59)*.49,0,1)**1.85
mica=np.clip((n(38,26)-.79)*.38,0,1)**2
cut_var=.024*cloud+.015*grain-.127*pore+.041*mica
img("cut_color",np.array((.578,.329,.225))+cut_var[:,:,None]*[1.,.81,.70])
img("cut_rough",.84+.047*cloud+.039*pore-.022*mica)
norm("cut_normal",grain*.29-pore*.67+.18*mica,.71)
bed_var=.018*cloud+.016*grain-.119*pore+.068*mica
img("mortar_color",np.array((.527,.491,.406))+bed_var[:,:,None]*[1.,.94,.86])
img("mortar_rough",.89+.033*cloud+.021*pore)
norm("mortar_normal",grain*.25-pore*.54+.16*mica,.64)
