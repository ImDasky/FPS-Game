"""Build a self-contained offline review. Reuses the exact saved Cycles renders."""
from pathlib import Path
from html import escape as e
import sys,base64,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from response.bridge import hierarchy
stages,cards,stock=hierarchy()
doc=(P/'viewer.html').read_text(encoding='utf8')
styles=[];html=[]
for family,label,caption in [('brick','Fired clay and lime','The joint and clay take up different amounts of moisture. Compare the center-right brick at stages 03 and 04.'),('metal','Coated sheet steel','Watch the paint around the fasteners. The intact paint stays sealed. The oxide and dust respond to moisture.')]:
    html.append('<article><h2>'+label+'</h2><div class="photo">')
    for side in 'LR':
        for t in range(1,5):
            img=P/'lab'/'plates'/(family+'-'+side+str(t)+'.png')
            html.append(f'<img class="v{side}{t}" alt="{label}, light {side}, state {t}" src="data:image/png;base64,'+base64.b64encode(img.read_bytes()).decode()+'">')
            styles.append(f'#light{side}:checked ~ #s{t}:checked ~ .samples .v{side}{t}{{display:block}}')
    html.append('</div><p>'+caption+'</p></article>')
details=[]
for i,(k,v) in enumerate(stages.items(),1):
    details.append(f'<details><summary><b>{i:02}</b> {e(v["title"])}</summary><div><small>{k} · Lane {v["lane"]} · after '+', '.join(v['deps'])+'</small><p>'+e(v['reject'])+'</p><ol>')
    for x in v['cards']:
        c=cards[x];details.append('<li><strong>'+e(c['title'])+'</strong> &nbsp;'+e(c['procedure'])+' <em>'+e(c['evidence'])+'</em></li>')
    details.append('</ol></div></details>')
special=[]
for f,m in stock.items():
    special.append('<details><summary>'+e(m['name'])+'</summary><div>')
    for k,v in stages.items():
        if v['topic'] in m:special.append('<p><small>'+k+'</small><br>'+e(m[v['topic']])+'</p>')
    special.append('</div></details>')
doc=doc.replace('__CSS__','\n'.join(styles)).replace('__SAMPLES__',''.join(html)).replace('__CARDS__',''.join(details)).replace('__STOCK__',''.join(special))
out=Path(sys.argv[1]) if len(sys.argv)>1 else P.parent/'Response-Lab-032.html'
out.write_text(doc,encoding='utf8')
