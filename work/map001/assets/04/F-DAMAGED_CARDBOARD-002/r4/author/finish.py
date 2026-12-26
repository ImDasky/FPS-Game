"""Original matched physical carton with two registered real CC0 paper samples. No universal added dirt/noise."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates
import numpy as np
import original_print, tempfile, os
P=Path(__file__).resolve().parents[1];D=P/'production/maps';C=P/'author/captured';D.mkdir(exist_ok=True)
def save(p,arr):
 dest=D/(p+'.png');temp=D/(p+'.pending');Image.fromarray(np.uint8(np.clip(np.rint(arr),0,255))).save(temp,format='PNG',optimize=True);os.replace(temp,dest)
def capture(name,res,tag,dims):
 # Recover the original fiction-specific printed mark and pen arrows by producing the two old
 # stocks with/without ink, then solving the actual ink coverage rather than inventing new labels.
 if name=='Outer':
  # Never expose an intermediate blank/synthetic stock to engine importers watching the production folder.
  with tempfile.TemporaryDirectory(prefix='harrow-original-ink-') as td:
   tmp=Path(td);pre=original_print.D;original_print.D=tmp
   try:
    original_print.create('Outer',1024,[164,137,100],410,True);printed=np.asarray(Image.open(tmp/'Outer_Color.png')).astype(float)
    original_print.create('Outer',1024,[164,137,100],410,False);clean=np.asarray(Image.open(tmp/'Outer_Color.png')).astype(float)
   finally:original_print.D=pre
  denom=clean-np.array([55.,64.,61.]);ink=np.clip(((clean-printed)/(denom+1e-8)).mean(-1),0,1);ink[abs(clean-printed).max(-1)<.01]=0
 else:ink=np.zeros((res,res))
 Q=np.array(Image.open(C/f'{tag}_Color.png'));hh,ww=Q.shape[:2];wM,hM=dims
 yy,xx=np.mgrid[:res,:res];U=(xx+.5)/res*2;V=(1-(yy+.5)/res)*2;si=np.minimum(U.astype(int),1)+2*np.minimum(V.astype(int),1);u=np.clip((U%1-.02)/.96,0,1);v=np.clip((V%1-.02)/.96,0,1)
 # Actual world dimensions: original 380/256mm blank and 176mm wall + 105–123mm flaps. Each carton
 # side has its own crop phase/direction from one single registered sample, not scaled random noise.
 lengths=np.array([.38,.256,.38,.256])[si];flap=np.array([.116,.105,.123,.107])[si];h=np.where(v<=.6,v/.60*.177,.177+(v-.6)/.4*flap)
 # Mirrored only at a cut boundary of the limited donor. Attenuate no shade/ink marks in the sample.
 px=np.array([.024,.086,.173,.129])[si]+np.where(si%2==0,1.,-1.)*u*lengths;py=np.array([.028,.129,.054,.092])[si]+np.array([1.,1.,-1.,-1.])[si]*h
 if name=='Inner':px+=.041;py+=.077
 ix=px/wM;iy=py/hM
 rx=1-np.abs(np.mod(ix,2)-1);ry=1-np.abs(np.mod(iy,2)-1)
 xs=rx*(ww-1);ys=(1-ry)*(hh-1);flipx=np.sign(np.where((ix%2)<1,1.,-1.)*np.where(si%2==0,1.,-1.));flipy=np.sign(np.where((iy%2)<1,1.,-1.)*np.array([1.,1.,-1.,-1.])[si]);
 def sample(ch):
  v=np.array(Image.open(C/(tag+'_'+ch+'.png')),dtype=np.float32)
  f=lambda a:map_coordinates(a,[ys,xs],order=1,mode='nearest',prefilter=False)
  return f(v) if v.ndim==2 else np.stack([f(v[:,:,j]) for j in range(v.shape[2])],axis=-1)
 color=sample('Color');r=sample('Rough');n=sample('NormalGL')/127.5-1
 # Paler reverse fibers are captured separately, not simply an RGB multiplication of the face.
 # Preserve original two-ink graphics; mild overprint absorption, smaller than the captured formation.
 color=color*(1-ink[:,:,None])+np.array([55,64,61])*ink[:,:,None];r=np.clip(r-ink*5,0,255);n[:,:,0]*=flipx;n[:,:,1]*=flipy;n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6);save(name+'_Color',color)
 # 512² rough/normal budget retained. Resample normals in tangent-vector space, not by stretching pixels across returns.
 small=lambda a:np.asarray(Image.fromarray(np.asarray(a,np.float32)).resize((512,512),Image.Resampling.LANCZOS))
 rough=small(r);vec=np.stack([small(n[:,:,i]) for i in range(3)],axis=-1);vec/=np.maximum(np.linalg.norm(vec,axis=-1,keepdims=True),1e-6);save(name+'_Rough',rough);save(name+'_Normal',(vec*.5+.5)*255)
if __name__=='__main__':
 capture('Outer',1024,'KraftOuter',(.3076171875,.205078125));capture('Inner',512,'KraftInside',(.194091796875,.14794921875))
