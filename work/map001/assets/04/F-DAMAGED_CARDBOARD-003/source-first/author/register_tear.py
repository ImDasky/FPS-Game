"""Independent genuine lower edge from the same licensed Cardboard Set 001 scan, *not* Harrow's donor footprint."""
from pathlib import Path
import zipfile,io,sys,json,hashlib
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter1d
P=Path(__file__).resolve().parent/'captured';z=zipfile.ZipFile(sys.argv[1]);n=next(s for s in z.namelist()if 'Opacity' in s);raw=z.read(n);pitch=.0015*1000/4096;# 1.5 metre published sample span
assert hashlib.sha256(raw).hexdigest()=='e916e1c5c9b2ba713ca0bfbbb3b3c1872f6aa0f039dab712f08c19736c5f45ec'
im=Image.open(io.BytesIO(raw)).convert('L');roi=[168,2380,354,2990];part=im.crop(roi);pf=P/'Mallow_own_torn_stock_edge.png';part.save(pf,optimize=True);ar=np.asarray(part);edge=np.array([np.where(ar[:,x]>127)[0].max() for x in range(ar.shape[1])],float);res=edge-gaussian_filter1d(edge,5.5,mode='nearest');trim=np.sin(np.linspace(0,np.pi,len(res)))**.5;delta=res*trim*pitch;print(edge.min(),edge.max(),delta.min(),delta.max())
D={'asset':'ambientCG CardboardSet001, CC0; cropped silhouette belongs to distinct stock object, not original Harrow object or any company carton','scope':'Single distinct photographed torn bottom contour, registered in physical space only to irregular edges of this original collapsed produce panel; no photo alpha on a plane. It does not define its new corrugation or fiber topology.','supplier_url':'https://ambientcg.com/view?id=CardboardSet001','license':'https://docs.ambientcg.com/license/','crop_xyxy':roi,'source_opacity_sha256':hashlib.sha256(raw).hexdigest(),'crop_sha256':hashlib.sha256(pf.read_bytes()).hexdigest(),'pitch_m':pitch,'range_residual_mm':(delta[[int(np.argmin(delta)),int(np.argmax(delta))]]*1000).tolist(),'samples_x_m':(np.arange(len(delta))*pitch).tolist(),'delta_m':delta.tolist()};(P/'Mallow_torn_edge.json').write_text(json.dumps(D,indent=2)+'\n')
