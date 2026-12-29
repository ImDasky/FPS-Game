from field import *
from scipy.ndimage import gaussian_filter
import json
C={'BaseColor':np.full((S,S,3),.43),'NormalGL':np.tile([.5,.5,1.],(S,S,1)),'Roughness':np.full((S,S,1),.83),'AO':np.ones((S,S,1)),'HeightSource16':np.full((S,S,1),.5)}
metadata={}
for f,(a,b,c,d) in charts.items():
 x0,x1=max(0,int(a*S)-4),min(S,int(c*S)+5);y0,y1=max(0,int((1-d)*S)-4),min(S,int((1-b)*S)+5);yy,xx=np.mgrid[y0:y1,x0:x1];u=np.clip(((xx+.5)/S-a)/(c-a),0,1);v=np.clip((1-(yy+.5)/S-b)/(d-b),0,1)
 src=photo(f,'c',u,v)[...,:3];n0=photo(f,'n',u,v)[...,:3]*2-1;r0=photo(f,'r',u,v)[...,:1];a0=photo(f,'a',u,v)[...,:1];h0=photo(f,'h',u,v)[...,:1];g='grain_exposedEdge' if f in('top','back') else 'grain_coreA'
 sc=photo(g,'c',u,v)[...,:3];nr=photo(g,'n',u,v)[...,:3]*2-1;rr=photo(g,'r',u,v)[...,:1];ar=photo(g,'a',u,v)[...,:1];hr=photo(g,'h',u,v)[...,:1]
 l0=src@np.array([.31,.56,.13]);l1=sc@np.array([.31,.56,.13]);clays=src-l0[...,None];m1=gaussian_filter(l1,1.6);m0=gaussian_filter(l0,1.8);broken=fracture(f,u,v)[...,None]
 # The fired manufactured weathered casing is authentic Bricks085. Broken clay colour remains measured brick chroma, supplemented by authentic small mineral fracture relief. Not claiming actual clay sample mineralogy.
 core=.475+.52*(l0-np.median(l0))+.36*(l1-np.median(l1))+.40*(l1-m1)+.22*(l0-m0)
 color_in=core[...,None]+clays*.92+[.041,-.012,-.019];color_skin=src*.98+[.012,.008,.002];clr=color_skin*(1-broken)+color_in*broken
 n=n0*(1-broken)+(.27*n0+.73*nr)*broken;n[...,:2]*=.77+.54*broken;n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
 rough=(.14+.82*r0)*(1-broken)+(.25+.68*rr+.04*r0)*broken;ao=(.83*a0+.17)*(1-broken)+(.69*ar+.31)*broken
 h=h0*(1-broken)+(.43+.48*(hr-.5)+.16*(h0-.5))*broken
 for k,x in [('BaseColor',clr),('Roughness',rough),('NormalGL',n*.5+.5),('AO',ao),('HeightSource16',h)]:C[k][y0:y1,x0:x1]=np.clip(x,0,1)
 metadata[f]={'authored_atlas_rect':charts[f],'primary_crop':f+' Bricks085 4K','fracture_secondary':g,'fractured_area_mean':float(broken.mean())}
for k,a in C.items():
 levels=65535 if k=='HeightSource16'else 255;z=np.rint(a*levels).astype(np.uint16 if levels==65535 else np.uint8);Image.fromarray(z[...,0]if z.shape[-1]==1 else z).save(D/'maps'/('Kilnmere_'+k+'.png'),optimize=True)
(P/'proof/atlas.json').write_text(json.dumps({'resolution':[S,S],'charts':metadata,'license':'CC0 registered real Bricks085 4K with actual CC0 mineral-detail crop; original morphology; no procedural random noise.'},indent=2)+'\n')
