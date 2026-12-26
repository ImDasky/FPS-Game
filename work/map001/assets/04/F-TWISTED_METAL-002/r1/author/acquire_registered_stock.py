"""Offline crop from user-approved CC0 source, never includes a supplier thumbnail or showcase render."""
import subprocess,sys,json,hashlib,os
from pathlib import Path
D=Path(sys.argv[1]).resolve();P=Path(__file__).resolve().parent/'captured';P.mkdir(exist_ok=True);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src={'diff':'cd7dfc69866c6b67af3e1fe8a17b700fdf24954cebd9fa46d52877ae8af05d64','nor_gl':'fa0e94e8632abc57c098a27f18bcf93dd2018f78b94d88465f0ae9b42761a475','arm':'845785e231b3f502ee1a1e9f0242285247b9b4fd44fa5e9c4838634a338f7e41'};r={}
for c,h in src.items():
 f=D/(c+'.png');assert H(f)==h
 for sheet,x,y in [('front',2330,3190),('reverse',225,3330)]:
  spec=f'544x216+{x}+{y}';dest=P/f'{sheet}_{c}.png'
  base=['magick',str(f),'-crop',spec,'+repage','-alpha','off','-depth','16']
  subprocess.run(base+['-strip','-define','png:exclude-chunk=date,time','PNG48:'+str(dest)],check=True)
  def digest(args):return hashlib.sha256(subprocess.check_output(args)).hexdigest()
  di=digest(base+['-endian','MSB','RGB:-']);assert di==digest(['magick',str(dest),'-alpha','off','-depth','16','-endian','MSB','RGB:-'])
  r[dest.name]={'source_png':f'blue_metal_plate_{c}_4k.png','source_file_sha256':h,'source_url':f'https://dl.polyhaven.org/file/ph-assets/Textures/png/4k/blue_metal_plate/blue_metal_plate_{c}_4k.png','region_xywh':[x,y,544,216],'crop_sha256':H(dest),'raw_RGB16_BE_sha256':di}
out={'asset':'Blue Metal Plate','supplier':'Poly Haven','artist':'Rob Tuytel','asset_page':'https://polyhaven.com/a/blue_metal_plate','license':'CC0-1.0','license_page':'https://polyhaven.com/license','published_span_mm':2500,'supplier_4096_pixel_footprint_mm':2500/4096,'crop_span_mm':[544*2500/4096,216*2500/4096],'scope':'Original supplier CC0 paint stock cropped away from plate seams at true scale; actual colored sign, shape, cuts, registration and historic lettering are original artwork. Neither cropped area is presented as a scan of this invented sign or its break. Acquisition method is not asserted. ARM channels remain published packed order.','crops':r};(P/'SOURCE.json').write_text(json.dumps(out,indent=2)+'\n')
