from pathlib import Path
import re,json
root=Path(__file__).resolve().parent
out=root/'work/map001/assets/03/shared-source/polyhaven/distressed_painted_planks/runtime-2k'
j=json.loads((out/'conversion.json').read_text())
for r in j['roles']:
 file=out/(r['runtime_filename']+'.import')
 assert file.is_file(),str(file)
 s=file.read_text()
 replacements={'compress/mode':'0','compress/normal_map':'1' if r['role']=='nor_gl' else '2','detect_3d/compress_to':'0','mipmaps/generate':'false' if r['role']=='disp' else 'true','process/normal_map_invert_y':'false','process/hdr_as_srgb':'false','process/size_limit':'0','process/fix_alpha_border':'false','process/premult_alpha':'false','process/channel_remap/red':'0','process/channel_remap/green':'1','process/channel_remap/blue':'2','process/channel_remap/alpha':'3'}
 for k,v in replacements.items():
  s,n=re.subn(r'(?m)^'+re.escape(k)+r'=.*$',k+'='+v,s)
  assert n==1,(k,file)
 file.write_text(s)
