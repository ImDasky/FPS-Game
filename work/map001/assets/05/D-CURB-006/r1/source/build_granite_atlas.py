"""Single runtime atlas. 13 different contiguous pieces of 2 m-wide original Granite Tile 04. Do not map grout lines onto the granite itself."""
from pathlib import Path
import numpy as np, hashlib,json,subprocess,tempfile,itertools
from scipy.ndimage import gaussian_filter,shift
from PIL import Image,ImageDraw
r=Path(__file__).resolve().parents[1];p=r/'source/inputs';o=r/'production/maps';o.mkdir(exist_ok=True);e=r/'evidence';rec=json.load(open(e/'source-map-intake.json'))['roles']
for z in rec.values():assert hashlib.sha256((p/z['file']).read_bytes()).hexdigest()==z['sha256']
read=lambda k:np.array(Image.open(p/rec[k]['file']).convert('RGB'))
al=read('Diffuse');norm=read('nor_gl');arm=read('arm');rawh=p/rec['Displacement']['file']
with tempfile.TemporaryDirectory()as d:
 dst=Path(d)/'native.tif';subprocess.run(['gdal_translate','-q','-of','GTiff','-b','1',str(rawh),str(dst)],check=True);height=np.array(Image.open(dst))
assert height.shape==(2048,2048) and height.dtype in [np.uint8,np.uint16]
gray=al@np.array([.2126,.7152,.0722],np.float32);xprof=np.median(gray[22:-22],axis=0);yprof=np.median(gray[:,22:-22],axis=1)
def darkline(profile,expected):
 lo=max(0,expected-33);hi=min(2048,expected+34);return int(lo+np.argmin(gaussian_filter(profile,1.2)[lo:hi]))
xs=[darkline(xprof,round(u*2048))for u in [.10,.30,.50,.70,.90]];ys=[0]+[darkline(yprof,round(u*2048))for u in [.2,.4,.6,.8]]+[2048]
W,H=384,350;tiles=[]
for j in range(5):
 for i in range(4):
  cx=(xs[i]+xs[i+1])//2;cy=(ys[j]+ys[j+1])//2;box=[cx-W//2,cy-H//2,cx+W//2,cy+H//2];sl=np.s_[box[1]:box[3],box[0]:box[2]]
  guard=min(box[0]-xs[i],xs[i+1]-box[2],box[1]-ys[j],ys[j+1]-box[3]);assert guard>=7,(i,j,guard)
  tiles.append({'tile':len(tiles),'original_index':[i,j],'box':box,'guard_px_against_median_detected_joint':guard,'sl':sl})
features=[]
for t in tiles:
 s=t['sl'];arr=[gray[s],height[s],arm[s][:,:,0],arm[s][:,:,1],norm[s][:,:,1]];features.append([gaussian_filter(a.astype('float32'),2.0)[::5,::5]for a in arr])
def score(A,B):
 best=-1.;where=None
 for tr in [0,1,2,3,4,5,6,7]:
  vals=[]
  for a,b in zip(A,B):
   aa=a[8:62,10:64];bb=b[8:62,10:64]
   if tr&4:bb=bb[:,::-1]
   bb=np.rot90(bb,tr&3)
   row=[]
   for d1,d2 in [(0,0),(-1,0),(1,0),(0,-1),(0,1)]:
    v=aa[2:52,2:52].flatten().astype('float64');q=bb[2+d1:52+d1,2+d2:52+d2].flatten().astype('float64');v-=v.mean();q-=q.mean();row.append(float(v@q/(np.linalg.norm(v)*np.linalg.norm(q)+1e-10)))
   vals.append(row)
  med=np.median(vals,axis=0);ix=int(np.argmax(med))
  if med[ix]>best:best=med[ix];where=[tr,ix]
 return float(best),where
pairs={};allpairs=[]
for i,j in itertools.combinations(range(20),2):
 sc,how=score(features[i],features[j]);pairs[i,j]=sc;allpairs.append({'a':i,'b':j,'score':sc,'alignment':how})
pos=[0]
while len(pos)<13:
 c=[n for n in range(20) if n not in pos];pick=min(c,key=lambda n: (max(pairs[tuple(sorted((n,t)))]for t in pos),sum(pairs[tuple(sorted((n,t)))]for t in pos),n));pos.append(pick)
w=3*W;h=5*H;at={'Color':np.zeros((h,w,3),np.uint8),'NormalGL':np.full((h,w,3),(128,128,255),np.uint8),'ORM':np.zeros((h,w,3),np.uint8),'HeightSource':np.zeros((h,w),height.dtype)}
infos=[];original_blue_range=[int(arm[:,:,2].min()),int(arm[:,:,2].max())]
for slot,n in enumerate(pos):
 t=tiles[n];s=t['sl'];dx=slot%3*W;dy=slot//3*H;to=np.s_[dy:dy+H,dx:dx+W];at['Color'][to]=al[s];at['NormalGL'][to]=norm[s];at['ORM'][to]=arm[s];at['ORM'][to][:,:,2]=0;at['HeightSource'][to]=height[s]
 info={k:v for k,v in t.items()if k!='sl'};info['slot']=slot;info['atlas_origin_px']=[dx,dy];infos.append(info)
for k,z in at.items():
 f=o/(k+'.png');Image.fromarray(z).save(f,compress_level=7);assert np.array_equal(np.array(Image.open(f)),z)
# Intentionally chosen duplicate positive checks the real detector.
dup,how=score(features[pos[0]],features[pos[0]]);worst=max(pairs[tuple(sorted((i,j)))]for i,j in itertools.combinations(pos,2));assert dup>.999 and worst<.82,(worst,dup)
im=Image.fromarray(al);im.thumbnail((450,450));dr=ImageDraw.Draw(im);sc=im.width/2048
for t in infos:
 b=[int(x*sc)for x in t['box']];dr.rectangle(b,outline='#fbaf4d',width=1);dr.text((b[0]+2,b[1]+1),str(t['slot']+1),fill='#ffeabb')
im.save(e/'actual-granite-face-regions.jpg',quality=92)
d={'source':'Granite Tile 04, real photographic PBR, Amal Kumar CC0 Poly Haven. 2m / 2048 pixels, 1024px/m; one registered native source patch per stone. 13 physical stones on ONE curb asset, not 13 inventory counts. Three source RGB/PBR outputs use decoded 8-bit data; editable registered original height retains source precision.','real_input_digests':rec,'selected':infos,'pixel_metric_per_m':1024,'tile_px':[W,H],'atlas_dimensions':[w,h],'localized_crop':'Median dirt/seam profile checked and full actual annotated face regions retained. Joint contours elsewhere are never projected into the intended visible samples. 2 padded/unaddressed atlas cells held out, not substitute assets.','observed_vertical_joint_x':xs,'observed_horizontal_joint_y':ys,'original_metal_blue_pbr_range':original_blue_range,'source_height_precision_bits':height.itemsize*8,'multi_tile_screen':{'distinct_candidates':20,'scored_pairs':len(pairs),'exact_positive':dup,'worst_selected_pair_median':worst,'method':'54x54 downsampled, 50x50 scored 5 registered channel centers, 8 orientations, five near translations, not every possible subpatch. No whole-source nonrepeat claim.'},'runtime':{f.name:[f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest()]for f in o.glob('*.png')}};(e/'registered-original-granite-atlas.json').write_text(json.dumps(d,indent=2)+'\n');print('physical source cells',xs,ys,'picked',pos,'min guard',min(t['guard_px_against_median_detected_joint']for t in infos),'precision',height.itemsize*8,'repeat worst',worst,'positive',dup)
