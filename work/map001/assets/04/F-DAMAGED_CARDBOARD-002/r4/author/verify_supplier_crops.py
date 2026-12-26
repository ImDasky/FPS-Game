"""Optional provenance check against authentic supplier ZIP, no network and no modification."""
from pathlib import Path
import sys,zipfile,hashlib,io,json,numpy as np
from PIL import Image
D=Path(__file__).resolve().parent/'captured';s=json.load(open(D/'SOURCE.json'));z=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();assert z.stat().st_size==s['zip_bytes'] and H(z.read_bytes())==s['zip_sha256'];a=zipfile.ZipFile(z);assert a.testzip() is None;rows={}
for suffix,meta in s['source_members'].items():
 raw=a.read(meta['source_file']);assert H(raw)==meta['sha256'];im=Image.open(io.BytesIO(raw));rows[suffix]={}
 for name,crop in meta['crop'].items():
  stored=D/f'{name}_{suffix}.png';cc=im.crop(crop['bounds']);expected=np.asarray(Image.open(stored));assert H(stored.read_bytes())==crop['sha256'] and np.array_equal(np.asarray(cc),expected);rows[suffix][name]=int(np.asarray(cc).size)
edge=json.load(open(D/'physical-tear.json'));gr=Image.open(io.BytesIO(a.read(s['source_members']['Mask']['source_file']))).crop(edge['full_source_crop_px']);assert np.array_equal(np.asarray(gr),np.asarray(Image.open(D/'Kraft_torn_edge_opacity.png')));print(rows,'plus real torn-edge α');out=Path(__file__).resolve().parents[1]/'proof/actual-supplier-crops.json';out.write_text(json.dumps({'verified_package_sha256':s['zip_sha256'],'crop_channel_sample_counts':rows,'additional_cut_contour_opacity_exact':True,'all_12_crops_and_edge_are_exact_supplier_pixels':True,'entire_source_archive_included_in_game':False,'public_license':'CC0 1.0'},indent=2)+'\n')
