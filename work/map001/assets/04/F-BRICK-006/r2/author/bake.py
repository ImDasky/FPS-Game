from field import *
import json
from scipy.ndimage import gaussian_filter
C={'BaseColor':np.full((S,S,3),.45),'NormalGL':np.tile([.5,.5,1.],(S,S,1)),'Roughness':np.full((S,S,1),.8),'AO':np.ones((S,S,1)),'HeightSource16':np.full((S,S,1),.5)}
metadata={}
for f,(a,b,c,d0)in charts.items():
 x0,x1=max(0,int(a*S)-4),min(S,int(c*S)+5);y0,y1=max(0,int((1-d0)*S)-4),min(S,int((1-b)*S)+5);yy,xx=np.mgrid[y0:y1,x0:x1];u=np.clip(((xx+.5)/S-a)/(c-a),0,1);v=np.clip((1-(yy+.5)/S-b)/(d0-b),0,1)
 src=photo(f,'c',u,v)[...,:3];n0=photo(f,'n',u,v)[...,:3]*2-1;r0=photo(f,'r',u,v)[...,:1];a0=photo(f,'a',u,v)[...,:1];h0=photo(f,'h',u,v)[...,:1]
 if f.endswith('end'):
  gu=u;gv=.46+(v-.5)*.12;sc=photo('grain_exposedEdge','c',gu,gv)[...,:3];nr=photo('grain_exposedEdge','n',gu,gv)[...,:3]*2-1;rr=photo('grain_exposedEdge','r',gu,gv)[...,:1];ar=photo('grain_exposedEdge','a',gu,gv)[...,:1];hr=photo('grain_exposedEdge','h',gu,gv)[...,:1]
  l0=src@np.array([.31,.56,.13]);l1=sc@np.array([.31,.56,.13]);l=.53+.31*(l0-np.median(l0))+.40*(l1-np.median(l1))+.36*(l1-gaussian_filter(l1,1.5));clr=l[...,None]+(src-l0[...,None])*.84+[.054,-.01,-.023]+.30*(l1-gaussian_filter(l1,.9))[...,None];n=(.26*n0+.74*nr);rough=.25+.69*rr;ao=.3+.7*ar;h=.45+.5*(hr-.5)
 else:
  clr=src*(.94 if f=='outer'else .86)+(.012 if f=='outer'else .018);rough=.16+.80*r0;n=n0.copy();n[...,:2]*=.75 if f=='outer'else.53;ao=.2+.8*a0;h=h0
  if f=='outer':
   # Physically scaled fired-clay pores registered from same-family real Bricks085 microtexture strips. Preserve roof tile macro image/chroma; high-frequency clay variation only.
   cm=fired('c',u,v)[...,:3];l=cm@np.array([.31,.56,.13]);hp=l-gaussian_filter(l,4.0);clr+=1.12*hp[...,None];nn=fired('n',u,v)[...,:3]*2-1;n=.58*n+.42*nn;n[...,:2]*=1.12;rough=np.clip(.15+.57*r0+.24*fired('r',u,v)[...,:1],0,1);ao=.17+.57*a0+.26*fired('a',u,v)[...,:1];h=.65*h0+.35*fired('h',u,v)[...,:1]

 n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
 for k,x in [('BaseColor',clr),('Roughness',rough),('NormalGL',n*.5+.5),('AO',ao),('HeightSource16',h)]:C[k][y0:y1,x0:x1]=np.clip(x,0,1)
 metadata[f]={'registered_actual_tile_source_crop':f,'authored_atlas_rect':charts[f],'fresh_fracture_mineral_detail':f.endswith('end')}
for k,a in C.items():
 v=65535 if k=='HeightSource16'else 255;z=np.rint(a*v).astype(np.uint16 if v==65535 else np.uint8);Image.fromarray(z[...,0]if z.shape[-1]==1 else z).save(D/'maps'/('Thornebay_'+k+'.png'),optimize=True)
(P/'proof/atlas.json').write_text(json.dumps({'resolution':[S,S],'charts':metadata},indent=2)+'\n')
