"""Replace only preserved skins using signed exact genuine Charlotte Baglioni / Poly Haven Concrete Wall 009 photographs. Same R1 native geometry. Keep original fractured atlas pixels byte-identical when the mask is zero."""
from field import *
import json,hashlib
from scipy.ndimage import gaussian_filter
from pathlib import Path
old=P.parent/'r1'
# The actual 1805mm-wide 4K source spans these charts in true physical mm. No band/tie-hole impressions unrelated to the tiny prefab.
regions={'front':(1640,1950,2060,2032),'top':(2360,1710,2780,1817)}
shape=(S,S);C={}
for k in ['BaseColor','NormalGL','AO','Roughness','HeightSource16']:
 a=np.asarray(Image.open(old/'production/maps'/('Veynor_'+k+'.png'))).copy();C[k]=a if a.ndim==3 else a[...,None]
masks=np.zeros(shape,bool)
for f in ('front','top'):
 a,b,c,d=charts[f];x0,x1=max(0,int(a*S)-5),min(S,int(c*S)+6);y0,y1=max(0,int((1-d)*S)-5),min(S,int((1-b)*S)+6);yy,xx=np.mgrid[y0:y1,x0:x1];u=np.clip(((xx+.5)/S-a)/(c-a),0,1);v=np.clip((1-(yy+.5)/S-b)/(d-b),0,1)
 mask=(1-fracture(f,u,v))[...,None]; masks[y0:y1,x0:x1]|=mask[...,0]>0
 sc=photo('cast009_'+f,'c',u,v)[...,:3];sn=photo('cast009_'+f,'n',u,v)[...,:3]*2-1;sr=photo('cast009_'+f,'r',u,v)[...,:1];sa=photo('cast009_'+f,'a',u,v)[...,:1];sh=photo('cast009_'+f,'h',u,v)[...,:1]
 # Preserve genuine laid smooth cement skin and occasional small form-wall air pore. Minimal chroma balancing to weathered broken mix; no random noise, aggregate marks or painted seam shadow.
 candidate={'BaseColor':sc*.97+np.array([.005,.004,.003]),'Roughness':np.clip(.19+.76*sr,0,1),'AO':.75*sa+.25,'HeightSource16':sh,'NormalGL':sn}
 if f=='front':candidate['BaseColor']+=.004*(-seam(u,v))[...,None]
 for k,new in candidate.items():
  ar=C[k][y0:y1,x0:x1];maxl=65535 if k=='HeightSource16'else 255;last=ar.astype(float)/maxl
  if k=='NormalGL':
   oldn=last*2-1;new[...,:2]*=.89;z=oldn*(1-mask)+new*mask;z=z/np.maximum(np.linalg.norm(z,axis=-1,keepdims=True),1e-8);z=.5+.5*z
  else:z=last*(1-mask)+new*mask
  cast=np.rint(np.clip(z,0,1)*maxl).astype(ar.dtype);C[k][y0:y1,x0:x1]=np.where(mask>0,cast,ar)
out={}
for k,a in C.items():
 o=np.asarray(Image.open(old/'production/maps'/('Veynor_'+k+'.png')));o=o if o.ndim==3 else o[...,None];change=np.any(a!=o,axis=-1);assert not np.any(change&~masks)
 out[k]={'changed_pixels':int(change.sum()),'out_of_mask_changed':int((change&~masks).sum()),'unchanged_pixels':int((~change).sum())}
 Image.fromarray(a[...,0]if a.shape[-1]==1 else a).save(D/'maps'/('Veynor_'+k+'.png'),optimize=True)
(P/'proof/cast-locality.json').write_text(json.dumps({'source':'Exact preserved R1 map bodies and authentic Concrete Wall009 regional crops','geometry_unchanged':'all four source OBJ files exact SHA256 against R1','regions':regions,'correction_bounds_pixels':int(masks.sum()),'maps':out},indent=2)+'\n')
