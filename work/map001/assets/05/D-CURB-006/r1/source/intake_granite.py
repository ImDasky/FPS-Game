"""Original provider intake. Surface identity is named on actual provider record. No tile grid/grout is copied onto granite bodies; candidate stone envelopes determined from this full source before construction."""
import json,hashlib,subprocess,concurrent.futures,sys
from pathlib import Path
from PIL import Image
r=Path(__file__).resolve().parents[1];d=r/'source/inputs';c=json.load((d/'files.json').open());info=json.load((d/'info.json').open());assert info['authors']=={'Amal Kumar':'All'} and info['dimensions']==[2000,2000]
keys=[('Diffuse','1k','jpg')] if len(sys.argv)>1 and sys.argv[1]=='quick' else [('Diffuse','2k','png'),('nor_gl','2k','png'),('arm','2k','png'),('Displacement','2k','png')]
def get(q):
 k,res,ext=q;rec=c[k][res][ext];url=rec['url'];assert url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/') and '/granite_tile_04/'in url
 p=d/url.rsplit('/',1)[-1];tmp=p.with_suffix(p.suffix+'.part')
 if not p.exists():
  subprocess.run(['curl','-fLsS','--connect-timeout','12','--max-time','100','--retry','1',url,'-o',str(tmp)],check=True);tmp.replace(p)
 b=p.read_bytes();assert hashlib.md5(b).hexdigest()==rec['md5'] and len(b)==rec['size'];im=Image.open(p);entry={'role':k,'source_url':url,'size_px':im.size,'format':im.mode,'bytes':len(b),'provider_md5':rec['md5'],'sha256':hashlib.sha256(b).hexdigest(),'file':p.name}
 if k=='Diffuse':
  im=im.convert('RGB');im.thumbnail((540,540));im.save(r/'evidence/full-granite-reference.jpg',quality=89)
 print(k,p.name,len(b),flush=True);return k,entry
with concurrent.futures.ThreadPoolExecutor(3)as ex:files=dict(ex.map(get,keys))
doc={'source':'Granite Tile 04, Amal Kumar, Poly Haven CC0. https://polyhaven.com/a/granite_tile_04; verified original 2x2m. Urban material source, not 1:1 claimed granite curb.','roles':files,'global_limit':'Source contains real square tile seams and any internal scan repetitions. Only contiguous interior zones that pass a bounded material check are usable; provider license alone is not a quality check.'};(r/'evidence'/('source-preview-intake.json' if len(keys)==1 else 'source-map-intake.json')).write_text(json.dumps(doc,indent=2)+'\n')
