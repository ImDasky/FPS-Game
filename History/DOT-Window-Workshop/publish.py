from pathlib import Path
import base64,csv,html,json,subprocess
P=Path(__file__).resolve().parent
keys=[n+'-'+mode for n in ('corner','office','cross','ribbon') for mode in ('before','after')]+['corner-oldclay','corner-clay','forecourt-reference','entry-reference']
def build():
    rows=list(csv.DictReader((P/'Parts.csv').open(encoding='utf-8')))
    data=[[r[k] for k in ['part','family','materials','method','vs_original','vs_detail']] for r in rows]
    assert len(data)==3728 and sum(r[4]=='same' for r in data)==1495
    names=sorted(set(r[1] for r in data));opts=''.join('<option value="'+html.escape(x)+'">'+html.escape(x.capitalize())+'</option>' for x in names)
    plates={}
    for k in keys:
        webp=subprocess.check_output(['magick',str(P/'plates'/(k+'.png')),'-quality','94','webp:-'])
        plates[k]='data:image/webp;base64,'+base64.b64encode(webp).decode()
    text=(P/'viewer.html').read_text(encoding='utf8').replace('__OPTIONS__',opts).replace('__PARTS__',json.dumps(data).replace('<',r'\u003c')).replace('__PLATES__',json.dumps(plates))
    (P/'Depot-Part-Review.html').write_text(text,'utf8')
if __name__=='__main__':build()
