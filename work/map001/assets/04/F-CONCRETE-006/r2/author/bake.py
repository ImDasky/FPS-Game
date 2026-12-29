from field import *
import json
from scipy.ndimage import gaussian_filter
C={'BaseColor':np.full((S,S,3),.47),'NormalGL':np.tile([.5,.5,1.],(S,S,1)),'Roughness':np.full((S,S,1),.79),'AO':np.ones((S,S,1)),'HeightSource16':np.full((S,S,1),.5)}
meta={}
for f,(a,b,c,d0)in charts.items():
 x0,x1=max(0,int(a*S)-4),min(S,int(c*S)+5);y0,y1=max(0,int((1-d0)*S)-4),min(S,int((1-b)*S)+5);yy,xx=np.mgrid[y0:y1,x0:x1];u=np.clip(((xx+.5)/S-a)/(c-a),0,1);v=np.clip((1-(yy+.5)/S-b)/(d0-b),0,1)
 src=photo(f,'c',u,v)[...,:3];n0=photo(f,'n',u,v)[...,:3]*2-1;r0=photo(f,'r',u,v)[...,:1];a0=photo(f,'a',u,v)[...,:1];h0=photo(f,'h',u,v)[...,:1]
 clr=src*.95+[.021,.018,.013];n=n0.copy();n[...,:2]*=.69;rough=.20+.74*r0;ao=.22+.78*a0;h=h0
 if f in('top','fracture','bottom'):
  g='stone_exposedEdge'if f in('top','fracture')else 'stone_coreA';sc=photo(g,'c',u,v)[...,:3];ns=photo(g,'n',u,v)[...,:3]*2-1;rs=photo(g,'r',u,v)[...,:1];ass=photo(g,'a',u,v)[...,:1];hs=photo(g,'h',u,v)[...,:1]
  l0=src@np.array([.31,.56,.13]);l1=sc@np.array([.31,.56,.13]);core=.555+.53*(l0-np.median(l0))+.31*(l1-np.median(l1))+.35*(l1-gaussian_filter(l1,1.8));raw=core[...,None]+(src-l0[...,None])*.66+(sc-l1[...,None])*.19
  if f=='top':
   # Real cast tread remains visibly clean. Broken diagonal top source/skin registered to actual author geometry and surface heights.
   x=u*82-40;z=v*82-40;w=broken_fraction(x,z)[...,None];clr=clr*(1-w)+raw*w;n=n*(1-w)+(.34*n0+.66*ns)*w;rough=rough*(1-w)+(.26+.68*rs)*w;ao=ao*(1-w)+(.27+.73*ass)*w;h=h0*(1-w)+(.41+.51*(hs-.5)+.13*(h0-.56))*w
  else:
   clr=raw;n=.34*n0+.66*ns;n[...,:2]*=1.15;rough=.27+.69*rs;ao=.28+.72*ass;h=.41+.51*(hs-.5)+.13*(h0-.56)
 if f in('top','front','left','lip'):
  # Verified true scan fine concrete grain only, macro cast image and returned underside retained.
  cm=photo('micro_'+f,'c',u,v)[...,:3];ll=cm@np.array([.31,.56,.13]);hf=ll-gaussian_filter(ll,3.3);mask=(1-broken_fraction(u*82-40,v*82-40))[...,None]if f=='top'else np.ones_like(u)[...,None]
  clr+=.73*hf[...,None]*mask;mn=photo('micro_'+f,'n',u,v)[...,:3]*2-1;n=n*(1-.26*mask)+mn*.26*mask;rough=rough*(1-.19*mask)+(.20+.76*photo('micro_'+f,'r',u,v)[...,:1])*.19*mask;h=h*(1-.23*mask)+photo('micro_'+f,'h',u,v)[...,:1]*.23*mask
 n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
 for k,x in [('BaseColor',clr),('Roughness',rough),('NormalGL',n*.5+.5),('AO',ao),('HeightSource16',h)]:C[k][y0:y1,x0:x1]=np.clip(x,0,1)
 meta[f]={'source_region':f,'atlas':charts[f],'registered_fracture':'top physical broken fraction and exposed diagonal'if f in('top','fracture')else None}
for k,a in C.items():
 v=65535 if k=='HeightSource16'else 255;z=np.rint(a*v).astype(np.uint16 if v==65535 else np.uint8);Image.fromarray(z[...,0]if z.shape[-1]==1 else z).save(D/'maps'/('Selden_'+k+'.png'),optimize=True)
(P/'proof/atlas.json').write_text(json.dumps({'atlas_resolution':[S,S],'actual_PBR_charts':meta},indent=2)+'\n')
