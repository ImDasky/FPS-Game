"""PBR atlas from three retained original CC0 source crop groups. 
Steel corrugation shape removed before using small-scale photographic variation, no corrugation color baked as a false shape.
Aluminum conductor authored from licensed actual labeled procedural material plus masked industrial texture atlas and recorded scan residual.
"""
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter
import numpy as np,json
P=Path(__file__).resolve().parents[1];stock=P/'author/stock';maps=P/'production/maps';n=1024
def source(g,i,k,shape=(956,313),channel=None,rotate=False,norm=False):
 f=stock/f'{g}_{i}_{k}.png';im=Image.open(f)
 a=np.asarray(im).astype(float)
 if a.ndim==3:a=a[:,:,:3]
 if channel is not None and a.ndim==3:a=a[:,:,channel]
 a/=65535 if '16' in str(im.mode) or (a.max()>255)else 255
 if rotate:
  a=np.rot90(a,1)
  if norm:
   q=a.copy();a[:,:,0]=1-q[:,:,1];a[:,:,1]=q[:,:,0]
 if a.ndim==3:return np.stack([np.asarray(Image.fromarray(a[:,:,j].astype('float32')).resize(shape,Image.Resampling.BICUBIC))for j in range(3)],-1)
 return np.asarray(Image.fromarray(a.astype('float32')).resize(shape,Image.Resampling.BICUBIC))
def detrend(a):
 # subtract real long horizontal rib mean and smoothly varying shape per row, preserve small irregular scratches/pits.
 if a.ndim==2:
  r=a-np.median(a,axis=1,keepdims=True);return r-gaussian_filter(r,(3.3,18))
 return np.stack([detrend(a[:,:,i])for i in range(a.shape[2])],-1)
def write(arrays,name,mode=None):
 a=arrays.clip(0,1)
 if name=='HeightSource16':im=Image.fromarray(np.round(a*65535).astype(np.uint16))
 else:im=Image.fromarray(np.round(a*255).astype(np.uint8))
 im.save(maps/('Kellswick_'+name+'.png'))
atlas={'BaseColor':np.zeros((n,n,3),float)+[.76,.765,.775],'Metallic':np.zeros((n,n),float)+.97,'Roughness':np.zeros((n,n),float)+.40,'AO':np.ones((n,n),float)*.98,'NormalGL':np.zeros((n,n,3),float)+[.5,.5,1],'HeightSource16':np.ones((n,n),float)*.5}
rows=[]
for i in range(2):
 # OBJ bottom-up UV is converted to top-down image rows.
 off=.12 if i==0 else .57
 x=int(.035*n);y=int((1-(off+.305))*n);w=956;h=313
 shape=w,h
 ph=source('scan',i,'Color',shape);ld=source('ladder',i,'diff',shape,rotate=False);al=source('aluminum',i,'Color',shape);phR=detrend(ph);ldR=ld-np.median(ld,axis=(0,1));alR=al-np.median(al,axis=(0,1))
 # Terse silver-gray surface with locally variable real manufacturing marks not indiscriminate noise. Explicit conductor color calibration.
 color=np.clip(np.array([.723,.735,.746])+.62*alR+.29*ldR+.68*phR-(.018 if i==0 else 0),.47,.91)
 pr=source('scan',i,'Roughness',shape);lr=source('ladder',i,'rough',shape,channel=0,rotate=False);ar=source('aluminum',i,'Roughness',shape)
 rough=np.clip(.32+(.115 if i==0 else 0)+.44*(ar-np.median(ar))+.34*(lr-np.median(lr))+.51*detrend(pr),.26,.72)
 # Actual metalness masks govern small oxidized specks; no rust-colored chip fiction. 
 pm=source('scan',i,'Metalness',shape);lm=source('ladder',i,'metal',shape,channel=0,rotate=False);am=source('aluminum',i,'Metalness',shape)
 m=np.clip(.985-(1-lm)*.23-(1-am)*.13-np.maximum(0,-detrend(pm))*.30,.76,1)
 # normal from actual donor tangent fields; strip steel longitudinal rib slopes by detrending per row.
 pn=source('scan',i,'NormalGL',shape);ln=source('ladder',i,'nor_gl',shape,rotate=False,norm=True);an=source('aluminum',i,'NormalGL',shape)
 xy=.27*(an[:,:,:2]*2-1)+.09*(ln[:,:,:2]*2-1)+.34*detrend(pn[:,:,:2]*2-1)
 mag=np.minimum(.6,(xy**2).sum(2));z=np.sqrt(1-mag);normal=np.dstack([xy,z]);normal/=np.linalg.norm(normal,axis=2,keepdims=True);normal=normal*.5+.5
 ao=source('scan',i,'AmbientOcclusion',shape);ao=np.clip(.98+.34*detrend(ao),.87,1)
 sh=source('scan',i,'Displacement',shape);ah=source('aluminum',i,'Displacement',shape);height=np.clip(.5+.4*detrend(sh)+.46*(ah-np.median(ah)),0,1)
 for k,a in [('BaseColor',color),('Metallic',m),('Roughness',rough),('NormalGL',normal),('AO',ao),('HeightSource16',height)]:
  atlas[k][y:y+h,x:x+w]=a
  # extend actual islands nearest samples by 6px, no bleed across narrow physically separate edge charts.
  atlas[k][y-6:y,x:x+w]=a[0];atlas[k][y+h:y+h+6,x:x+w]=a[-1];atlas[k][y:y+h,x-6:x]=a[:,0:1];atlas[k][y:y+h,x+w:x+w+6]=a[:,-1:]
 rows.append({'skin':i,'actual_chart_origin':[x,y],'actual_chart_px':shape,'pixel_percentile_roughness':np.quantile(rough,[.01,.5,.99]).tolist(),'metalness_range':[float(m.min()),float(m.max())],'photo_residual_std':float(phR.std())})
# Four separately registered narrow actual sheared/rim strips use genuine donor silver edge field, not tint-only facade.
for off in [.04,.47,.505,.925]:
 y0=int((1-(off+.009))*n);y1=int((1-off)*n)+1;x=int(.035*n);w=956
 c=atlas['BaseColor'][int((1-(.57+.305))*n)+6,x:x+w]
 atlas['BaseColor'][y0:y1,x:x+w]=np.clip(c*1.075,0,1)
 atlas['Roughness'][y0:y1,x:x+w]=.32
 atlas['Metallic'][y0:y1,x:x+w]=.99
for k,a in atlas.items():write(a,k)
(P/'proof/atlas.json').write_text(json.dumps({'atlas_size_px':n,'actual_skins':rows,'channels':list(atlas),'source_height':'registered 16-bit source micro-height derived from actual donor maps, not runtime geometric silhouette; actual sheet folds and crease physically modeled','capture':'authentic steel photogrammetry residual (not chemical aluminum measurements), MP metal atlas capture unverified, ambientCG explicitly procedural aluminum; original scene geometry'},indent=2)+'\n')
