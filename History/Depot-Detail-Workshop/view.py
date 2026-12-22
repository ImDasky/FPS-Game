from pathlib import Path
import subprocess,base64,json
P=Path(__file__).resolve().parent
d={}
for k in 'switch grip meter office entry yard'.split():
 for v in ['before','after']+(['clay'] if k in ('office','switch') else []):
    name=k+'-'+v
    data=subprocess.check_output(['magick',str(P/'plates'/(name+'.png')),'-quality','94','webp:-'])
    d[name]='data:image/webp;base64,'+base64.b64encode(data).decode()
(P/'Depot-Detail-Lab.html').write_text((P/'lab.html').read_text().replace('__PHOTOS__',json.dumps(d)))
