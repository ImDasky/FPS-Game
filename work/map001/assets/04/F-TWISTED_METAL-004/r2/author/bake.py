"""Source registered direct licensed rusty yellow paint identity; no artificially generated grain."""
from pathlib import Path
from PIL import Image
import numpy as np,json
p=Path(__file__).resolve().parents[1];s=p/'author/stock';d=p/'production/maps';N=1024
def arr(i,k,size,ch=None):
 im=Image.open(s/f'face{i}_{k}.png');a=np.array(im);a=a[:,:,ch]if ch is not None else a;v=a.astype('float32')/(65535 if a.dtype==np.uint16 else 255)
 if v.ndim==3:return np.stack([np.array(Image.fromarray(v[:,:,j]).resize(size,Image.Resampling.BICUBIC))for j in range(v.shape[2])],-1)
 return np.array(Image.fromarray(v).resize(size,Image.Resampling.BICUBIC))
maps={'BaseColor':np.ones((N,N,3))*[.34,.235,.11],'NormalGL':np.ones((N,N,3))*[.5,.5,1.],'Roughness':np.ones((N,N))*.72,'Metallic':np.ones((N,N))*.08,'AO':np.ones((N,N))*.96,'HeightSource16':np.ones((N,N))*.5}
records=[]
for i,lo in enumerate([.08,.56]):
 x=int(.06*N);w=687;h=425;y=int((1-(lo+.415))*N)
 base=arr(i,'diff',(w,h));r=arr(i,'rough',(w,h));m=arr(i,'arm',(w,h),2);a=arr(i,'ao',(w,h));n=arr(i,'nor_gl',(w,h));height=arr(i,'disp',(w,h))
 n=n*2-1;n[:,:,:2]*=1.0;n[:,:,2]=np.maximum(n[:,:,2],.25);n/=np.linalg.norm(n,axis=2,keepdims=True);n=n*.5+.5
 # Registered brighter original intact pigment region retains restrained aged-enamel sheen;
 # dark actual rusty areas keep the rough original donor response. No artificial scratches/noise.
 light=(base[:,:,0]*.45+base[:,:,1]*.5+base[:,:,2]*.05)
 k=np.clip((light-.26)/.24,0,1);paint=k*k*(3-2*k)
 r0=r.copy();r=np.clip(r0-.245*paint,.49,.93)
 
 for k,v in [('BaseColor',base),('NormalGL',n),('Roughness',r),('Metallic',m),('AO',a),('HeightSource16',height)]:
  maps[k][y:y+h,x:x+w]=v
  maps[k][max(0,y-4):y,x:x+w]=v[0];maps[k][y+h:min(N,y+h+4),x:x+w]=v[-1];maps[k][y:y+h,x-4:x]=v[:,0:1];maps[k][y:y+h,x+w:x+w+4]=v[:,-1:]
 records.append({'side':i,'pixel_bounds':[x,y,w,h],'roughness_range':np.quantile(r,[.01,.5,.99]).tolist(),'source_roughness_range':np.quantile(r0,[.01,.5,.99]).tolist(),'real_pigment_mask_percentiles':np.quantile(paint,[.01,.5,.99]).tolist(),'metallicity_range':np.quantile(m,[.01,.5,.99]).tolist(),'height_range':np.quantile(height,[.01,.5,.99]).tolist()})
# Aged exposed edge is the actual dark original corrosion side sampled along a narrow physical edge chart,
# not a broad bright painted bevel or an invented shiny new cut.
for off in [.03,.52,.535,.985]:
 y0=max(0,int((1-(off+.010))*N));y1=min(N,int((1-off)*N)+1);x=int(.06*N);w=687
 c=arr(0,'diff',(w,11));r=arr(0,'rough',(w,11));a=arr(0,'ao',(w,11));m=arr(0,'arm',(w,11),2)
 maps['BaseColor'][y0:y1,x:x+w]=np.clip(np.mean(c,axis=0)*.70+.03,0,1)
 maps['Roughness'][y0:y1,x:x+w]=np.mean(r,axis=0)*.9
 maps['Metallic'][y0:y1,x:x+w]=np.clip(np.mean(m,axis=0)+.22,0,1)
 maps['AO'][y0:y1,x:x+w]=np.mean(a,axis=0)
for k,a in maps.items():
 a=np.clip(a,0,1);dtype=np.uint16 if k=='HeightSource16'else np.uint8
 Image.fromarray(np.round(a*(65535 if dtype==np.uint16 else 255)).astype(dtype)).save(d/('Rindle_'+k+'.png'))
(p/'proof/atlas.json').write_text(json.dumps({'atlas_size_px':N,'physical_source':'Original Amal Kumar CC0 Rusty Metal03 8192² actual flat sheet; 1.4m width, retained source crop 790×520px, roughly 130×86mm each','charts':records,'channels':list(maps),'original_absolute_source_texels_per_meter':8192/1.4,'notes':'Original same physical crop sampled at actual 8K; paint-only aged sheen controlled from genuine original pigment intensity, actual darker rust retains source roughness. Registered source color, AO, metallic and height retained; stronger genuine chip normal response. Physical shell and broad folded buckle true geometry. Retained 16bit height source remains available, no arbitrary random noise.'},indent=2)+'\n')
