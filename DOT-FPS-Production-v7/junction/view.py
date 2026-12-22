"""Make the portable viewer from the five registered Cycles pairs."""
import sys,base64,subprocess,json
from pathlib import Path
from html import escape
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from junction.bridge import hierarchy
from dot import make_graph
stages,cards=hierarchy()
g=make_graph('pilot')
views=[
 ('gate','Entrance','The assembly keeps the original opening. Switch to clay to separate the actual profile from the colour of the steel.'),
 ('jamb','Jamb','Check the order from left to right. The last masonry edge meets a narrow joint, a steel face and the deep lining. The washer sits on that face.'),
 ('toe','Foot','Look under the yellow plate. A base closes the gap to the lower exterior apron. The sloped sill ends before the clear interior floor.'),
 ('head','Head','Look upwards under the projecting metal fold. The head lining and seal stop above the protected passage.'),
 ('corner','Return','Follow one horizontal joint around the right-hand edge. The two mesh boundaries share a position at every course.')]
chunks={k:[] for k in ['ACTIVE','VISIBLE','RADIOS','TABS','SHOTS','STAGES']}
for i,(k,label,note) in enumerate(views):
    chunks['ACTIVE'].append(f'#{k}:checked~.tabs [for={k}]')
    chunks['VISIBLE'].append(f'#{k}:checked~.s{k}')
    flag='checked' if not i else ''
    chunks['RADIOS'].append(f'<input type="radio" id="{k}" name="angle" {flag}>')
    chunks['TABS'].append(f'<label for="{k}">{label}</label>')
    frag=f'<div class="shot s{k}">'
    for mode,css in [('lit','lit'),('clay','neutral')]:
        data=subprocess.check_output(['magick',str(P/'lab/plates'/(k+'-'+mode+'.png')),'-quality','93','webp:-'])
        frag+=f'<img alt="{label} • {mode}" class="{css}" src="data:image/webp;base64,'+base64.b64encode(data).decode()+'">'
    chunks['SHOTS'].append(frag+f'<div class="caption"><span class="k">{i+1:02} / {label}</span><span>{note}</span></div></div>')
for i,(k,v) in enumerate(stages.items(),1):
    row=g['gate.j_'+k];frag=f'<details><summary><b>{i:02}</b> {escape(v["name"])}</summary><p><code>gate.j_{k}</code> · Lane {v["lane"]} · Requires '+', '.join(row['requires'])+'</p><ol>'
    for cid in v['cards']:
        q=cards[cid];frag+='<li><b>'+escape(q['title'])+'</b> — '+escape(q['procedure'])+'<span>'+escape(q['evidence'])+'</span></li>'
    chunks['STAGES'].append(frag+'</ol><small>Known failure</small><p>'+escape(v['reject'])+'</p></details>')
html=(P/'template.html').read_text('utf8')
for k,v in chunks.items():html=html.replace('@@'+k+'@@',(',' if k in ('ACTIVE','VISIBLE') else '\n').join(v))
Path('Junction-Lab-034.html').write_text(html,'utf8')
