"""Actual native edge UV interpolation: pin BOTH scanned face phases at BOTH seam interfaces,
including the earlier rear board whose phase is not the earlier outer face's phase. Validate against donor pixels."""
from pathlib import Path
import sys, json, math,numpy as np
from PIL import Image
d=Path(sys.argv[1]);h=Path(sys.argv[2]);levels=np.linspace(.00891,2.991,241);rows={};bad=[]
def parsed(name):
 ob=json.loads((d/(name+'.readback.json')).read_text());return np.array(ob['p']),np.array(ob['n']),np.array(ob['uv'])
def edge(name,x=None,z=None,n0=(0,0,1)):
 p,n,uv=parsed(name);ok=(n@np.array(n0)>.998)
 if x is not None:ok &= abs(p[:,0]-x)<.00002
 if z is not None:ok &= abs(p[:,2]-z)<.00002
 q=np.concatenate((p[ok,1:2],uv[ok]),1);assert len(q)>=2,(name,x,z,n0)
 oo=np.argsort(q[:,0]);q=q[oo];return np.stack([np.interp(levels,q[:,0],q[:,i]) for i in (1,2)],1)
td=h/'textures';tex={p.stem:np.asarray(Image.open(p).convert('RGB')) for p in td.glob('TEX_URB_Plaster*.png')}
def bilinear(im,uv):
 ih,iw,_=im.shape;p=np.array([iw,ih])*np.mod(uv,1.)-.5;i=np.floor(p).astype(int);f=p-i
 x=i[:,0];y=i[:,1];return sum(im[(y+dy)%ih,(x+dx)%iw].astype(float)*((f[:,0] if dx else 1-f[:,0])*(f[:,1] if dy else 1-f[:,1]))[:,None] for dx in (0,1) for dy in (0,1))
for lv in ('Near','Far'):
 for side in ('Outer','Inner'):
  outer=side=='Outer';name=lv+('-OuterBullnose' if outer else '-InnerCove');z=.15 if outer else 0.;sg=1 if outer else -1
  original='FrontBoard' if outer else 'RearBoard'
  for seam,first,other in [('incoming',edge(name,x=0,z=z,n0=(0,0,sg)),edge('Prior-'+original,x=2,z=z,n0=(0,0,sg))),('outgoing',edge(name,z=-.50,x=.50 if outer else .35,n0=(sg,0,0)),edge('Outgoing-'+original,x=0,z=z,n0=(0,0,sg)))]:
   delta=np.abs(np.mod(first-other+.5,1.)-.5);peak=delta.max();maxpix=0.;per={};wrong_max=0.
   for nam,im in tex.items():
    good=np.abs(bilinear(im,first)-bilinear(im,other));wrong=np.abs(bilinear(im,first)-bilinear(im,other+[.125,0.]))
    maxpix=max(maxpix,float(good.max()));wrong_max=max(wrong_max,float(wrong.max()))
    per[nam]={'p99_diff_channel_codes':float(np.quantile(good,.99)),'max_diff_codes':float(good.max()),'wrong_025m_rephase_median_diff_codes':float(np.median(wrong)),'wrong_peak_diff_codes':float(wrong.max())}
   nm='/'.join([lv,seam,side]);rows[nm]={'heights':len(levels),'max_wrapped_uv_error':float(peak),'peak_texels_at_2k':float(peak*2048),'same_donor_sampled_map_differences':per}
   if peak>1e-5 or maxpix>1 or wrong_max<5:bad.append(nm)
r={'scope':'Returned actual joined native arrays from cold receiver, 241 shared-edge heights on each face, both levels, original four donor PNGs bilinear repeat. Shifted U+.125 is numeric wrong-control, not a new material or game-rendered frame.','interfaces':rows,'pngs':len(tex),'failed':bad,'pass':not bad}
(d/'joined-material-loops.json').write_text(json.dumps(r,indent=2)+'\n');print('CORNER_UV',not bad, bad,[(k,round(z['peak_texels_at_2k'],6)) for k,z in rows.items()]);exit(0 if not bad else 1)
