"""Exact official fired-clay pixel crops plus a separately authored pressed-bed texture."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from PIL import Image

S=Path(__file__).resolve().parent
ROOT=S.parent
r2=ROOT.parent/"F-BRICK-001-R2"
OUT=S/"textures";OUT.mkdir(exist_ok=True)
registration=json.loads((r2/"proof/atlas_registration.json").read_text())
assert registration["pass"]
channels={}
for role,key in (("Color","color"),("NormalGL","normal"),("Roughness","rough")):
    p=r2/"source/textures"/registration["exact_inputs"][role]["filename"]
    assert hashlib.sha256(p.read_bytes()).hexdigest()==registration["exact_inputs"][role]["sha256"]
    channels[key]=Image.open(p)
    assert channels[key].size==(4096,2048)
rect={tag:v["official_4K_px"] for tag,v in registration["regions"].items()}
orig=rect["front"]
color=np.asarray(channels["color"],dtype=np.int16)
warm=(color[:,:,0]-color[:,:,2]>34)&(color[:,:,0]-color[:,:,1]>16)&(color[:,:,1]-color[:,:,2]>7)
Y,X=np.mgrid[16:2048-144:6,16:4096-328:6]
wid,hei=304,118
sat=np.pad(np.cumsum(np.cumsum(warm.astype(np.int32),axis=0),axis=1),((1,0),(1,0)))
def square(y,x,h,w):
    return sat[y+h,x+w]-sat[y,x+w]-sat[y+h,x]+sat[y,x]
guard=8
single_window_max=float((square(Y-guard,X-guard,hei+2*guard,wid+2*guard)/
        ((hei+2*guard)*(wid+2*guard))).max())
assert single_window_max<.97,"Re-evaluate feasible full face crops before ever spanning mortar."
target=np.median(color[orig[1]:orig[3],orig[0]:orig[2]].reshape(-1,3),axis=0)
def choose(height,avoid=None,aim=target):
    cover=square(Y-guard,X-guard,height+2*guard,wid+2*guard)/((height+2*guard)*(wid+2*guard))
    yy,xx=np.where(cover>.982)
    found=[]
    for j,i in zip(yy,xx):
        y,x=int(Y[j,i]),int(X[j,i])
        if avoid and abs(x-avoid[0])<344 and abs(y-avoid[1])<145:continue
        if abs(x-orig[0])<305 and abs(y-orig[1])<110:continue
        p=color[y:y+height:6,x:x+wid:6].astype(np.float32)
        med=np.median(p.reshape(-1,3),axis=0)
        similarity=float(np.linalg.norm(med-aim))
        if similarity>26:continue
        vertical=np.abs(np.diff(p.mean(axis=2),axis=0)).mean()
        horizontal=np.abs(np.diff(p.mean(axis=2),axis=1)).mean()
        score=similarity+.55*abs(vertical-horizontal)+(1.-cover[j,i])*58
        found.append((score,x,y,float(cover[j,i]),tuple(float(z) for z in med)))
    assert found,"No safe guarded clay-only patch for a metric blend."
    _,x,y,c,avg=min(found)
    return [x,y,x+wid,y+height],c,avg
# No full height guarded clay window: layer two different valid clay strips
# at one physical pixel rate, with a feathered overlap and no spatial resample.
h1,h2=96,76
overlap=h1+h2-hei
start=h1-overlap
a,ca,avga=choose(h1)
b,cb,avgb=choose(h2,avoid=a,aim=np.median(np.stack([target,np.array(avga)]),axis=0))
places={"front":(12,12),"back":(12,165),"heel":(301,165),"bottom":(12,284)}
atlas_dims=(512,384)
regions={}
for tag,(ax,ay) in places.items():
    if tag!="front":
        x0,y0,x1,y1=rect[tag]
        w,h=x1-x0,y1-y0
        assert ax+w+guard<=atlas_dims[0] and ay+h+guard<=atlas_dims[1]
        regions[tag]={"official_4K_px":rect[tag],"atlas_px":[ax,ay,ax+w,ay+h],
                  "guard_px":guard,
                  "nominal_source_patch_m":[2.4*w/4096,1.2*h/2048]}
    else:
        regions[tag]={"official_4K_clay_only_rectangles":[a,b],"atlas_px":[ax,ay,ax+wid,ay+hei],
            "source_guard_warm_fraction":[ca,cb],"source_median_rgb":[avga,avgb],"unresampled_feather_overlap_px":overlap,
            "nominal_source_patch_m":[2.4*wid/4096,1.2*hei/2048],"guard_px":guard}
def guarded(im,xyxy):
    x0,y0,x1,y1=xyxy
    assert x0>=guard and y0>=guard and x1+guard<=4096 and y1+guard<=2048
    return im.crop((x0-guard,y0-guard,x1+guard,y1+guard))
for key,im in channels.items():
    mode="L" if key=="rough" else "RGB"
    canvas=Image.new(mode,atlas_dims,218 if key=="rough" else (128,128,255) if key=="normal" else (135,92,72))
    for tag,(ax,ay) in places.items():
        if tag!="front":
            piece=guarded(im,rect[tag])
        else:
            first=np.asarray(guarded(im,a),dtype=np.float32)
            second=np.asarray(guarded(im,b),dtype=np.float32)
            rows=[]
            for y in range(-guard,hei+guard):
                if y<=start:
                    row=first[y+guard]
                elif y>=h1:
                    row=second[y-start+guard]
                else:
                    t=(y-start)/overlap
                    t=t*t*(3-2*t)
                    row=first[y+guard]*(1.-t)+second[y-start+guard]*t
                    if key=="normal":
                        norm=(row/127.5-1.)
                        norm/=np.linalg.norm(norm,axis=1,keepdims=True)
                        row=(norm+1.)*127.5
                rows.append(row)
            piece=Image.fromarray(np.clip(np.rint(rows),0,255).astype(np.uint8))
        canvas.paste(piece,(ax-guard,ay-guard))
    path=OUT/("fired_atlas_"+key+".png")
    canvas.save(path,compress_level=7)
    audit=Image.open(path)
    for tag,audit_r in regions.items():
        if tag!="front":
            assert im.crop(tuple(audit_r["official_4K_px"])).tobytes()==audit.crop(tuple(audit_r["atlas_px"])).tobytes()
        audit_r.setdefault("channel_pixel_sha256",{})[key]=hashlib.sha256(audit.crop(tuple(audit_r["atlas_px"])).tobytes()).hexdigest()
receipt={"pass":True,"source_r2_registration_sha256":hashlib.sha256((r2/"proof/atlas_registration.json").read_bytes()).hexdigest(),
 "source_published_coverage_m":[2.4,1.2],"source_pixels_per_m":[4096/2.4,2048/1.2],
 "packed_atlas_px":atlas_dims,"single_full_height_warm_clay_max_fraction":single_window_max,
 "existing_front_median_rgb":target.tolist(),"front_actual_nominal_region":regions["front"]["nominal_source_patch_m"],
 "regions":regions,"method":"Standard backside/heel/bottom are exact guarded vendor pixels. Metric front uses two distinct guarded clay-only photographic strips at native pixel spacing with only small local compositing and unit normal normalization in their overlap. No resampling, stretching, painted joints, or fake upscale.",
 "license_url":"https://docs.ambientcg.com/license/","official_source_url":"https://ambientcg.com/view?id=Bricks085"}
(ROOT/"proof"/"atlas_crops.json").write_text(json.dumps(receipt,indent=2)+"\n")
print("R3 metric front guarded clay strips and compact atlas:",regions["front"],"single full height warm ceiling",round(single_window_max,3))

# Original crown only: millimetre-scale proposed press-bed visual material, not a scan.
N=512
v,u=np.mgrid[:N,:N].astype(np.float32)/N
x=.190*u;y=.128*v
rng=np.random.default_rng(4251)
def n(a,b,m):
    out=np.zeros_like(x)
    for _ in range(m):
        z,w=rng.uniform(-a,a),rng.uniform(-b,b)
        out+=np.cos(2*np.pi*(x*z+y*w)+rng.uniform(-math.pi,math.pi))
    return out/np.sqrt(m/2)
cloud=n(24,36,12)*.48+n(46,57,11)*.36
sand=n(380,430,31)*.7+n(610,750,34)*.3
pore=np.clip((n(245,320,27)-.85)*.49,0,1)**2
dry=n(59,47,12)
pressed=np.zeros_like(x)
for xc,yc,l,w,g in (
    (.049,.017,.018,.0016,.65),(.106,.025,.031,.0008,.45),
    (.145,.042,.016,.0011,.81),(.056,.053,.027,.0007,.75),
    (.126,.061,.024,.0014,.63),(.084,.080,.036,.0009,.63),
    (.140,.091,.021,.0011,.74),(.037,.107,.014,.0012,.71),
    (.112,.109,.026,.0007,.59),(.074,.124,.016,.0010,.48),
):
    line=(y-yc)-.018*(x-xc)-.0007*np.sin((x-xc)*43.)
    scratch=np.exp(-((x-xc)/l)**4-(line/w)**2)
    pressed+=g*scratch
dust=np.clip((dry*.22+cloud*.12-.09),0,.43)
brick=np.array((.548,.347,.261))
s=cloud*.021+sand*.012 - .058*pore+.051*dust - .018*pressed
base=brick+s[:,:,None]*[1.,.86,.71]
rough=.88+.043*cloud+.047*pore+.018*pressed
H=.20*sand-.42*pore-.31*pressed+.09*cloud
n_x=(np.roll(H,1,1)-np.roll(H,-1,1))*.47
n_y=(np.roll(H,-1,0)-np.roll(H,1,0))*.47
normal=np.stack((n_x,n_y,np.ones_like(n_x)),axis=2)
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
for name,arr in (("press_bed_color",base),("press_bed_rough",rough),("press_bed_normal",normal*.5+.5)):
    Image.fromarray(np.clip(np.rint(arr*255),0,255).astype(np.uint8)).save(OUT/(name+".png"),compress_level=7)
