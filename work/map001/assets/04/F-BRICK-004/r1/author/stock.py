"""Recover the real registered source windows from ambientCG Bricks093/4K PNG (CC0), https://ambientcg.com/view?id=Bricks093. The file is a photogrammetric masonry facade, not a scan of this original fractured brick. Crops deliberately exclude joints for masonry; mortar is sampled only from multiple genuine horizontal joint bands. Raw cropped source channel pixels and provenance are retained alongside this file. Input can be downloaded from https://ambientcg.com/get?file=Bricks093_4K-PNG.zip; no external services are required for later baking from the checked-in windows."""
import sys,json,hashlib,io
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from PIL import Image
p=Path(__file__).resolve().parents[1];dest=p/'author/stock';dest.mkdir(exist_ok=True);zp=Path(sys.argv[1]);z=ZipFile(zp);assert z.testzip()is None
channels={'c':'Color','n':'NormalGL','r':'Roughness','a':'AmbientOcclusion','h':'Displacement'}
blocks={'stocklight':(830,788,530,52),'stockwarm':(900,703,450,48),'stockbed':(420,961,370,43),'stockend':(1000,874,316,44),'stocksand':(565,1039,380,50)}
# Coordinates are supplier 4096x2048. The seams were inspected at full size. Each strip comes from a different x start; no donor joint is passed off as an interior cleavage plane.
joints=[(854,680,350,10),(685,769,350,10),(886,852,350,10),(640,939,350,9),(802,1020,350,9),(1080,1104,350,9)]
report={'source':'ambientCG Bricks093, Surface Photogrammetry. Original game geometry; not a scan of a loose brick; no actual chemical composition inferred from donor.','source_url':'https://ambientcg.com/view?id=Bricks093','license':'CC0 1.0; https://docs.ambientcg.com/license/','download_url':'https://ambientcg.com/get?file=Bricks093_4K-PNG.zip','archive_sha256':hashlib.sha256(zp.read_bytes()).hexdigest(),'exact_source_extent_m':[2.1,1.05],'source_pixel_mm':.5126953125,'brick_source_xywh':blocks,'mortar_bands_source_xywh':joints,'source_channels':{},'crops':{}}
for name,suffix in channels.items():
 f='Bricks093_4K-PNG_'+suffix+'.png';b=z.read(f);im=Image.open(io.BytesIO(b));report['source_channels'][name]={'name':f,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'source_dimensions':list(im.size),'note':'Tangent OpenGL input; PIL high byte of source RGB used for native RGB8 normal, original file SHA preserved.'if name=='n'else'decoded selected region retained at deliverable channel depth'}
 for k,(x,y,w,h)in (list(blocks.items())+[(f'mortar{i}',s)for i,s in enumerate(joints)]):
  crop=im.crop((x,y,x+w,y+h));out=dest/(k+'_'+name+'.png');crop.save(out,optimize=True);bb=out.read_bytes();report['crops'][out.name]={'bytes':len(bb),'sha256':hashlib.sha256(bb).hexdigest(),'mode':crop.mode,'source_xywh':[x,y,w,h]}
(p/'author/source-licence-and-crops.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured',len(report['crops']),zp.stat().st_size,report['archive_sha256'])
