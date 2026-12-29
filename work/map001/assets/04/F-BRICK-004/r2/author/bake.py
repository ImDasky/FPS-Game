"""Original R2 physically registered material: retain Bricks093 case/binder; use additional actual sandstone photo-layer only on authored broken faces, recessed arrises and mortar. No synthetic noise. Normal strength is intentionally strongest on chipped core and weakest on untouched weather face. The new stock is genuine Poly Haven Sandstone Cracks, not a claim of measured loose-brick chemistry."""
from field import *
from scipy.ndimage import gaussian_filter
import json
canvas={'BaseColor':np.full((S,S,3),.53),'NormalGL':np.tile([.5,.5,1.],(S,S,1)),'AO':np.ones((S,S,1)),'Roughness':np.full((S,S,1),.78),'HeightSource16':np.full((S,S,1),.5)};meta={}
for face,(a,b,c,d)in charts.items():
 x0,x1=max(0,int(S*a)-6),min(S,int(S*c)+7);y0,y1=max(0,int(S*(1-d))-6),min(S,int(S*(1-b))+7);yy,xx=np.mgrid[y0:y1,x0:x1]
 u=np.clip(((xx+.5)/S-a)/(c-a),0,1);v=np.clip((1-(yy+.5)/S-b)/(d-b),0,1);base0=photo(face,'c',u,v)[...,:3];br=photo(face,'r',u,v)[...,:1];bn=photo(face,'n',u,v)[...,:3]*2-1;ba=photo(face,'a',u,v)[...,:1];bh=photo(face,'h',u,v)[...,:1]
 rock_name={'top':'coreA','bottom':'coreB','front':'exposedEdge','back':'coreB','left':'coreA','right':'exposedEdge','mortar':'mortargrain','lip':'mortargrain'}[face]
 ac=mphoto(rock_name,'c',u,v)[...,:3];ar=mphoto(rock_name,'r',u,v)[...,:1];an=mphoto(rock_name,'n',u,v)[...,:3]*2-1;aa=mphoto(rock_name,'a',u,v)[...,:1];ah=mphoto(rock_name,'h',u,v)[...,:1]
 l=np.einsum('...i,i->...',ac,[.31,.56,.13])[...,None];l0=gaussian_filter(l[...,0],2.0)[...,None];lb=np.einsum('...i,i->...',base0,[.31,.56,.13])[...,None];hs=ac-l;hb=base0-lb
 case=(lb*.955+.032)+hb*.74
 if face in('mortar','lip'):
  # Sand-rich binder: imprint on upper face, rough dry cross-section at ragged lip; not a uniform wet strip or bright cut line.
  clay=.567+.48*(lb-np.median(lb))+.60*(l-np.median(l))+.36*(l-l0)+.145*(ah-np.median(ah));clr=clay+hb*.20+hs*.075+([.024,.018,.010]if face=='lip'else [.013,.015,.009]);r=.23+.21*br+.53*ar;n=.28*bn+.72*an;n[...,:2]*=1.24;ao=ba*.22+aa*.66+.12;hh=.39+.18*(bh-.52)+.51*(ah-.57)
 else:
  core=.697+.46*(lb-np.median(lb))+.73*(l-np.median(l))+.49*(l-l0)+.12*(ah-np.median(ah))
  cx=core+hb*.27+hs*.13+np.array([.026,.018,-.010]);amount=(top_chip(u,v)if face=='top'else damage_front(u,v)if face=='front'else np.ones(u.shape))[...,None]
  # Missing skin is keyed to the actual registered geometric scars. Keep broad factory surface quieter but not painted flat.
  case+=.20*(l-l0)+.085*(l-np.median(l));clr=case*(1-amount)+cx*amount;r=(.17+br*.75)*(1-amount)+(.28+.62*ar+.07*br)*amount
  nz0=bn*.76+an*.24;nz0[...,:2]*=.65;nz1=.17*bn+.83*an;nz1[...,:2]*=1.39;n=nz0*(1-amount)+nz1*amount;ao=(ba*.79+.21)*(1-amount)+(aa*.64+ba*.22+.14)*amount;hh=bh*(1-amount)+(.33+.54*ah+.10*bh)*amount
 n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-8)
 for k,m in [('BaseColor',clr),('NormalGL',n*.5+.5),('AO',ao),('Roughness',r),('HeightSource16',hh)]:canvas[k][y0:y1,x0:x1]=np.clip(m,0,1)
 meta[face]={'primary_photo':'ambientCG Bricks093 '+regions[face][0],'secondary_cropped_original':rock_name,'physically_registered_mask':'top_chip'if face=='top'else'damage_front'if face=='front'else 'fully exposed or binder','mean_sRGB':np.mean(clr.reshape(-1,3),axis=0).tolist(),'roughness_q10_q90':np.quantile(r,[.1,.9]).tolist()}
for k,z in canvas.items():
 depth=65535 if k=='HeightSource16'else 255;out=np.rint(z*depth).astype(np.uint16 if depth==65535 else np.uint8);Image.fromarray(out[...,0]if out.shape[-1]==1 else out).save(D/'maps'/('Wyndley_'+k+'.png'),optimize=True)
(P/'proof/registered-atlas.json').write_text(json.dumps({'revision':'R2','resolution':[S,S],'chart_sources':meta,'licenses':'CC0 Bricks093 and Sandstone Cracks, original authored blended labels; no synthetic white-noise layer.'},indent=2)+'\n')
