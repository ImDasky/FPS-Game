"""Build A+B from four distinct physical sandstone windows. This is a new source-controlled same-slot study; it never modifies the R1 iron-brown donor finish or geometry."""
from pathlib import Path
import os,sys,json,hashlib,tempfile,subprocess,shutil,math
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates,maximum_filter
r=Path(__file__).resolve().parents[1];orig=r.parents[1];src=r/'provider/registered';digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3-2*x)
def linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def encode(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
def u8(x):return np.rint(np.clip(x,0,1)*255).astype('uint8')
# Finite physically dressed work: each longitudinal fracture reaches an original split at an independently placed point.
# x center (unit mm), y center, Gaussian section length and width, skew towards face, taper offset, depth.
treatments={'A_Long':[(124,151,61,17,.15,4.9,1.45),(396,70,37,13,-.32,4.1,1.2)],'A_Short':[(92,138,52,14,-.17,3.4,1.7)],'B_Long':[(304,96,94,18,.11,5.4,1.65),(85,160,44,15,-.23,3.8,1.23)],'B_Short':[(178,77,55,18,.25,5.3,1.7)]}
def make(letter):
 W,H=2048,614;SX,SY=800/W,240/H;P=r/'production'/letter;E=r/'evidence'/letter;P.mkdir(parents=True,exist_ok=True);E.mkdir(parents=True,exist_ok=True)
 base=np.zeros((H,W,3),np.float32);normal=np.zeros_like(base);orm=np.zeros_like(base);height=np.zeros((H,W),np.float32);marg=np.zeros_like(height);facts=[]
 for nom,a,b,start,end in [('Long',3,511,0,1316),('Short',517,797,1316,2048)]:
  lo,hi=3,237;tag=letter+'_'+nom;xx=((np.arange(start,end)+.5)*SX)[None,:];yy=(240-(np.arange(H)+.5)*SY)[:,None];x=np.clip((xx-a)/(b-a),0,1);y=np.clip((hi-yy)/(hi-lo),0,1);y,x=np.broadcast_arrays(y,x)
  def read(k):
   im=np.asarray(Image.open(src/(tag+'_'+k+'.png')),dtype=np.float32);iy=y*(im.shape[0]-1);ix=x*(im.shape[1]-1);coords=[iy,ix]
   a=(map_coordinates(im,coords,order=1,mode='nearest')if im.ndim==2 else np.stack([map_coordinates(im[...,i],coords,order=1,mode='nearest')for i in range(3)],-1));return a/(65535 if k=='Height16'else 255)
  D=linear(read('Albedo'));R=read('Rough');AO=read('AO');AO=(np.einsum('ijk,k->ij',AO,[.2126,.7152,.0722])if AO.ndim==3 else AO);N=read('NormalGL')*2-1;Z=read('Height16')
  baseline=gaussian_filter(Z,1.3);mn,mx=np.quantile(baseline[9:-9,9:-9],[.018,.982]);z0=np.clip((baseline-mn)/(mx-mn),0,1)
  xloc=xx-a;yloc=yy-lo;dh=np.minimum(yy-lo,hi-yy);dv=np.minimum(xx-a,b-xx);d=np.minimum(dh,dv)
  # A cut margin tracks the real grain. Modest sub-millimetre chipping from the actual quarry photo, not random cellular noise.
  edge=gaussian_filter(z0,3);roughdraft=2.5*(edge-.5);dw=np.minimum(dh-9.3,dv-11.4)-roughdraft
  split=smooth((dw+.6)/2.25)
  # Mineral high planes stand 2–7mm off the drafted perimeter, below the original receiver's weather sill.
  # Explicit flake term is subtractive only: extra material was lost in the split. The lip is <1.8mm and feathered over its endpoints.
  crest=21.65+5.55*z0;debit=np.zeros_like(crest)
  for cx,cy,L,half,skew,sinu,deep in treatments[tag]:
   dx=xloc-cx;t=dx/L;w=smooth((1-np.abs(t))/.32);main=cy+skew*dx+sinu*np.sin(dx/(.62*L))+(gaussian_filter(z0,4)-.5)*3.8
   dst=yloc-main;tail=smooth(1-np.abs(t))*.19+.81
   # Widest at center, tapers along real planar break. One sharp crown side, one **long** set-back side, not a symmetric stamped dent.
   widths=half*(.42+.58*np.sqrt(np.clip(1-t*t,0,1)));vv=dst/np.maximum(widths,1)
   profile=smooth((vv+.11)/.22)*smooth((1.10-vv)/1.12);debit+=w*deep*tail*profile
  fz=crest-debit;datum=20.0+.12*(edge-.5)
  # Real short straight draught strokes from a chisel, restricted to sheltered stone margin and small enough never to paint a high-contrast pattern.
  run=np.mod(xloc+.125*yy+.31*np.sin(xloc/37),5.68+.18*np.cos(xloc/81));datum-=.06*np.exp(-((run-.55)/.55)**2)*smooth((dh-2)/2)*smooth((13-dh)/4)
  z=datum*(1-split)+fz*split-.58*(1-smooth(np.maximum(d,0)/1.15))
  # No black photolichen imported. Only ambient mineral film from the actual source remains. Dressed margins are locally abrasive and slightly exposed.
  bright=maximum_filter(gaussian_filter(D,(1.15,1.15,0)),size=(7,7,1));draft=.69*D+.31*bright;col=split[...,None]*D+(1-split[...,None])*draft
  micro=z-gaussian_filter(z,2.1);gy,gx=np.gradient(micro,SY,SX);nx=.44*(N[...,0]-gaussian_filter(N[...,0],2.3))-.29*gx;ny=.44*(N[...,1]-gaussian_filter(N[...,1],2.3))+.29*gy;K=np.stack([nx*(.33+.67*split),ny*(.33+.67*split),np.ones_like(nx)],-1);K/=np.linalg.norm(K,axis=2)[...,None]
  rr=split*np.clip(.17+.78*R,.47,.93)+(1-split)*np.clip(.54+.17*(R-.5),.48,.70)
  sl=np.s_[:,start:end];base[sl]=encode(col);normal[sl]=.5+.5*K;orm[sl]=np.stack([1-(1-AO)*(.24+.71*split),rr,np.zeros_like(rr)],-1);height[sl]=z;marg[sl]=1-split
  facts.append(dict(stone=tag,supplier_height_blacked_white=[float(mn),float(mx)],scalar_height_bounds_mm=[float(z.min()),float(z.max())],subtractive_facet_peak_mm=float(debit.max()),held_r1_donor_maps_not_reused=True))
 for n,m in [('Oriel_CutStock',base),('Oriel_MicroGL',normal),('Oriel_ORM',orm),('Oriel_DraftedMargin',marg)]:Image.fromarray(u8(m)).save(P/(n+'.png'),compress_level=5)
 Image.fromarray(np.rint(np.clip((height-16)/12,0,1)*65535).astype('uint16')).save(P/'Oriel_TrueFaceZ16.png',compress_level=5)
 # Reuse exact already tested adaptive mesher as a source dependency in a fresh working directory, not a duplicated production system. Return authored OBJ and independent stations.
 with tempfile.TemporaryDirectory()as tmp:
  w=Path(tmp);[(w/k).mkdir()for k in ('source','production','evidence')];shutil.copyfile(P/'Oriel_TrueFaceZ16.png',w/'production/Oriel_TrueFaceZ16.png')
  for script in ['physical.py','emit_reference_stations.py']:
   shutil.copyfile(orig/'source'/script,w/'source'/script);subprocess.run([sys.executable,str(w/'source'/script)],env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'},check=True)
  for f in (w/'production').glob('*.obj'):shutil.copyfile(f,P/f.name)
  for f in (w/'evidence').glob('*.json'):shutil.copyfile(f,E/f.name)
 mt='MAT_URB_Oriel_DraftedSplitStone.tres';pf='PF_URB_Oriel_DraftedPierBand.tscn';(P/mt).write_text((orig/'production'/mt).read_text().replace('two locally drafted yellow-brown split stone faces',letter+' | two genuinely distinct drafted buff sandstone units'));(P/pf).write_text((orig/'production'/pf).read_text().replace('OrielDraftedSplitStone','OrielBuffStone'+letter))
 heights=hashlib.sha256((P/'Oriel_TrueFaceZ16.png').read_bytes()).hexdigest()
 data=dict(asset='K-STONE-003 same-slot Oriel R1.1 '+letter,basis='Stock-derived registered true relief, residual fine GL normals; four unique photographed stones across pair. Original sulfur-colored R1 frozen. Same socket. Slate-colored mortar or painted shadows NOT baked.',stones=facts,triangle_counts={k:v['triangles']for k,v in json.loads((E/'actual-geometric-construction.json').read_text()).items()},actual_maps={f.name:{'bytes':f.stat().st_size,'sha256':digest(f),'pixel_sha256':hashlib.sha256(np.asarray(Image.open(f)).tobytes()).hexdigest()}for f in P.glob('*.png')},height16=heights)
 (E/'physical-source.json').write_text(json.dumps(data,indent=2)+'\n');print(letter,[f['subtractive_facet_peak_mm']for f in facts],data['triangle_counts'],flush=True)
if __name__=='__main__':
 for key in sys.argv[1:]or ['A','B']:make(key)
