"""Extract original three explicitly licensed donor crop groups, not commercial game assets.
CorrugatedSteel009 supplier technique Surface Photogrammetry; not evidence of aluminum alloy.
Ladder MP model provided PBR atlas; photo capture unknown. Metal050C supplier explicitly procedural aluminum. No donor geometry used.
"""
from pathlib import Path
from PIL import Image
import json,hashlib,numpy as np,sys
P=Path(__file__).resolve().parents[1];d=Path(sys.argv[1]).resolve();stock=P/'author/stock';stock.mkdir(exist_ok=True)
groups=[
 ('ladder','https://polyhaven.com/a/ladder_sectioned_01','MP, CC0 downloaded licensed model texture atlas, original capture technique unverified',[(1744,2200,2820,2430),(75,101,1650,420)],{k:d/('ladder_'+k+'.png')for k in ('diff','metal','rough','nor_gl','ao')}),
 ('scan','https://ambientcg.com/view?id=CorrugatedSteel009','ambientCG CC0 actual surface photogrammetry of steel, microtexture only, not proof of aluminum',[(272,178,1088,470),(1109,551,1937,838)],{k:d/'CorrugatedSteel009'/('CorrugatedSteel009_2K-PNG_'+k+'.png')for k in ('Color','Roughness','NormalGL','AmbientOcclusion','Displacement','Metalness')}),
 ('aluminum','https://ambientcg.com/view?id=Metal050C','ambientCG CC0 actual procedural aluminum rough and scratched, not photoscan',[(174,350,1144,676),(890,1370,1870,1700)],{k:d/'Metal050C'/('Metal050C_2K-PNG_'+k+'.png')for k in ('Color','Roughness','NormalGL','Displacement','Metalness')})]
rows=[]
for group,url,prov,boxes,channels in groups:
 for k,p in channels.items():
  raw=p.read_bytes();im=Image.open(p)
  for side,box in enumerate(boxes):
   f=stock/f'{group}_{side}_{k}.png';im.crop(box).save(f);r={'group':group,'source_page':url,'license':'CC0','provenance':prov,'original_file':p.name,'original_bytes':len(raw),'original_sha256':hashlib.sha256(raw).hexdigest(),'original_size':im.size,'crop_bbox_pixels':box,'side':side,'exact_pixel_crop':True,'retained_source_crop':str(f.relative_to(P)),'crop_bytes':f.stat().st_size,'crop_sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
   if group=='ladder'and k=='metal':
    a=np.array(Image.open(f).convert('RGB'))[:,:,0];r['metal_mask_median']=float(np.median(a));r['metal_fraction_above128']=float((a>128).mean());assert r['metal_fraction_above128']>.98
   rows.append(r)
(P/'author/scan-provenance.json').write_text(json.dumps({'donors':rows,'actual_provider_download_records':[json.loads((d/'fetch.json').read_text()),json.loads((d/'corrugated-fetch.json').read_text())],'note':'Original fictional metallic scenic trim. Authored PBR optical response; no known measured aluminum photogrammetry. Real steel scan contributes only row-detrended micrograin, original MP atlas secondary finish and Metal050C authored procedural aluminum conductor response; exact licensed crops retained to regenerate all production images.'},indent=2)+'\n')
print(len(rows),sum(x['crop_bytes']for x in rows))
