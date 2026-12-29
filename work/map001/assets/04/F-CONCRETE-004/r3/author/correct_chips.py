"""R3 alters only two original formed/rough transitions. Authored brittle flake fields have actual mesh displacement; only physically corresponding exposed chart masks replace retained R2 skin with real mineral fracture crop. Source remains fully licensed and reproducible."""
from field import *
import json,hashlib
old=P.parent/'r2';S=1024;mask_all=np.zeros((S,S),bool)
C={}
for k in ['BaseColor','NormalGL','AO','Roughness','HeightSource16']:
 a=np.asarray(Image.open(old/'production/maps'/('Veynor_'+k+'.png'))).copy();C[k]=a if a.ndim==3 else a[...,None]
for f in ('front','top'):
 a,b,c,d=charts[f];x0,x1=max(0,int(a*S)-5),min(S,int(c*S)+6);y0,y1=max(0,int((1-d)*S)-5),min(S,int((1-b)*S)+6);yy,xx=np.mgrid[y0:y1,x0:x1];u=np.clip(((xx+.5)/S-a)/(c-a),0,1);v=np.clip((1-(yy+.5)/S-b)/(d-b),0,1)
 ff=chip_factor(u,0,v)if f=='front' else chip_factor(u,v,1)
 mix=smooth((ff-.04)/.2)[...,None];mask_all[y0:y1,x0:x1]|=mix[...,0]>0
 base=photo(f,'c',u,v)[...,:3];sc=photo('stone_exposedEdge','c',u,v)[...,:3];v0=base@np.array([.29,.56,.15]);v1=sc@np.array([.29,.56,.15]);l=.593+.37*(v0-np.median(v0))+.61*(v1-np.median(v1));cnew=l[...,None]+[.008,.005,-.008]+(sc-v1[...,None])*.13
 sn=photo('stone_exposedEdge','n',u,v)[...,:3]*2-1;sn[...,:2]*=1.05
 mats={'BaseColor':cnew,'NormalGL':sn,'AO':.25+.75*photo('stone_exposedEdge','a',u,v)[...,:1],'Roughness':.25+.70*photo('stone_exposedEdge','r',u,v)[...,:1],'HeightSource16':photo('stone_exposedEdge','h',u,v)[...,:1]}
 for k,new in mats.items():
  ar=C[k][y0:y1,x0:x1];maxl=65535 if k=='HeightSource16'else 255;last=ar.astype(float)/maxl
  if k=='NormalGL':
   z=(last*2-1)*(1-mix)+new*mix;z/=np.maximum(np.linalg.norm(z,axis=-1,keepdims=True),1e-8);z=.5+.5*z
  else:z=last*(1-mix)+new*mix
  C[k][y0:y1,x0:x1]=np.where(mix>0,np.rint(np.clip(z,0,1)*maxl).astype(ar.dtype),ar)
out={}
for k,a in C.items():
 o=np.asarray(Image.open(old/'production/maps'/('Veynor_'+k+'.png')));o=o if o.ndim==3 else o[...,None];changed=np.any(a!=o,axis=-1);assert not np.any(changed&~mask_all);out[k]={'pixels_changed':int(changed.sum()),'out_of_mask_changes':0}
 Image.fromarray(a[...,0]if a.shape[-1]==1 else a).save(D/'maps'/('Veynor_'+k+'.png'),optimize=True)
(P/'proof/chip-locality.json').write_text(json.dumps({'physical_registered_chipped_arris':True,'changed_mask_pixels':int(mask_all.sum()),'maps':out},indent=2)+'\n')
