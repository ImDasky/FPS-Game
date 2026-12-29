from field import *
from scipy.ndimage import gaussian_filter
import json
C={'BaseColor':np.full((S,S,3),.42),'NormalGL':np.tile([.5,.5,1.],(S,S,1)),'Roughness':np.full((S,S,1),.79),'AO':np.ones((S,S,1)),'HeightSource16':np.full((S,S,1),.5)}
chartmeta={}
for f,(a,b,c,d) in charts.items():
 x0,x1=max(0,int(a*S)-5),min(S,int(c*S)+6);y0,y1=max(0,int((1-d)*S)-5),min(S,int((1-b)*S)+6);yy,xx=np.mgrid[y0:y1,x0:x1];u=np.clip(((xx+.5)/S-a)/(c-a),0,1);v=np.clip((1-(yy+.5)/S-b)/(d-b),0,1)
 cp=photo(f,'c',u,v)[...,:3];rp=photo(f,'r',u,v)[...,:1];np0=photo(f,'n',u,v)[...,:3]*2-1;ao=photo(f,'a',u,v)[...,:1];hp=photo(f,'h',u,v)[...,:1]
 ss='stone_exposedEdge' if f in('top','back')else 'stone_coreA';sc=photo(ss,'c',u,v)[...,:3];rs=photo(ss,'r',u,v)[...,:1];ns=photo(ss,'n',u,v)[...,:3]*2-1;as0=photo(ss,'a',u,v)[...,:1];hs=photo(ss,'h',u,v)[...,:1]
 lp=cp@np.array([.26,.60,.14]);ls=sc@np.array([.29,.57,.14]);smoothp=gaussian_filter(lp,2);smooths=gaussian_filter(ls,2);base=lp[...,None]*.95+.035+(cp-lp[...,None])*.69;expose=fracture(f,u,v)[...,None];cl=clast(f,u,v)[...,None]
 lc=.535+.44*(lp-np.median(lp))+.52*(ls-np.median(ls))+.52*(ls-smooths);lc=lc[...,None]+[.017,.006,-.012];stone=.515+.82*(ls-np.median(ls))[...,None]+(sc-ls[...,None])*.39+[-.019,-.009,.001]
 # Separate broken binder and a modest handful of mineral cross sections. No repetitive ring border, pigment, or universal edgewear.
 linked=lc*(1-cl)+stone*cl
 base=base*(1-expose)+expose*linked
 # faint cement laitance where recording a physical parting seam, no painted AO line
 if f=='front':base+=.012*(-seam(u,v))[...,None]
 r=.15+.80*rp;rf=.24+.62*rs+.07*rp;rough=r*(1-expose)+rf*expose;n=np0*(1-expose)+(ns*.63+np0*.37)*expose;n[...,:2]*=(.60+.56*expose);n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
 ao=ao*.80+.20;ao=ao*(1-expose)+(.64*as0+.36)*expose;h=hp*(1-expose)+(.42+.48*(hs-.48)+.17*(hp-.50)+.13*cl)*expose
 for k,x in [('BaseColor',base),('Roughness',rough),('NormalGL',n*.5+.5),('AO',ao),('HeightSource16',h)]:C[k][y0:y1,x0:x1]=np.clip(x,0,1)
 chartmeta[f]={'physical_chart':charts[f],'primary':f+' registered Concrete040 photo crop','fracture_stock':ss,'mineral_regions':clasts.get(f,[]),'median_base_rgb':np.median(base.reshape(-1,3),axis=0).tolist()}
for k,m in C.items():
 n=65535 if k=='HeightSource16'else 255;m=np.rint(m*n).astype(np.uint16 if n==65535 else np.uint8);Image.fromarray(m[...,0]if m.shape[-1]==1 else m).save(D/'maps'/('Veynor_'+k+'.png'),optimize=True)
(P/'proof/atlas.json').write_text(json.dumps({'atlas_resolution':[S,S],'charts':chartmeta,'photo_provenance':'author/scan-provenance.json'},indent=2)+'\n')
