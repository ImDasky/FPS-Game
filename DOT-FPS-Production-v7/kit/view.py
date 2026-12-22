"""Embed the reviewed plates and stage register into the portable lab."""
import sys,json,base64,subprocess,html
from itertools import permutations
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent;sys.path.insert(0,str(R))
from kit.bridge import hierarchy
import dot
notes={'yard':['Compare','Move the slider to reveal A from the left. The platform and lighting stay fixed. Switch to clay to judge relief and contact.'],
'other':['B · West','A second camera on the reordered assembly. The service aperture is now on the left.'],
'eye':['A · Entry','Inspect the main opening at a camera height of 1.63 m. The interior dressing is scenic.'],
'turn':['A · Return','Follow one bed around the corner and compare the clay view. Odd courses share a stock address across both faces.'],
'glass':['A · Office','Glazing is an opaque, reflective study material. Visibility through it needs a separate game decision.'],
'joint':['A · Pier','Inspect the boundary between the main and service bays. The seam is checked on the raw mesh under the cover.']}
def dump(v):return json.dumps(v,ensure_ascii=False)
def build():
    h=(P/'template.html').read_text()
    stages,cards=hierarchy();g=dot.make_graph('pilot');parts=[];data={}
    for p in sorted((P/'lab/plates').glob('*.png')):
        v,k,m=p.stem.split('-');k='second' if k=='yard' and v=='B' else k
        blob=subprocess.check_output(['magick',str(p),'-quality','93','webp:-'])
        data[k+'.'+m]='data:image/webp;base64,'+base64.b64encode(blob).decode()
    assert len(data)==11
    for i,(k,t) in enumerate(stages.items(),1):
        row=g['yard.k_'+k]
        parts.append(f'<details><summary><b>{i:02}</b>{html.escape(t["name"])}</summary><p><code>{row["id"]}</code> · Lane {t["lane"]} · '+('Human decision and independent review' if t['human'] else 'Independent review')+'<br>Requires '+', '.join(row['requires'])+'.</p><ol>')
        for cid in t['cards']:
            c=cards[cid];parts.append('<li><b>'+html.escape(c['title'])+'</b> — '+html.escape(c['procedure'])+'<em>'+html.escape(c['evidence'])+'</em></li>')
        parts.append('</ol><small>CHALLENGE</small><p>'+html.escape(t['reject'])+'</p></details>')
    orders=[];labels={'D':'Office','F':'03','S':'04'}
    for v in permutations('DFS'):orders.append(f'<option value="{"".join(v)}">'+' · '.join(labels[q] for q in v)+'</option>')
    tabs=''.join(f'''<button id="tab-{k}" onclick="show('{k}')">{t[0]}</button>''' for k,t in notes.items())
    for k,v in dict(ORDERS=''.join(orders),NOTES=dump(notes),TABS=tabs,CARDS=''.join(parts),DATA=dump(data)).items():h=h.replace('@@'+k+'@@',v)
    assert '@@' not in h
    (R/'Kit-Lab-035.html').write_text(h,'utf8')
if __name__=='__main__':build()
