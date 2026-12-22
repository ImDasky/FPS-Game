"""Offline review. All views are rendered from saved files."""
import csv,json,html,subprocess,base64,io
from paths import compare, load
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
# title, short label, comparison narrative, inventory link
catalog=[
 ('apron','Forecourt','Follow the worn stripe across the slab joint. Look through the spaces between the bars and check the edge of the recess.','ground'),
 ('service','Service door','Compare both sides of the opening, especially where each yellow boot meets the blue steel. The six service jamb, lip and boot pieces have separate sheet assignments.','lining'),
 ('yard','Street elevation','Compare the two doorways and the outer ends of the site. Look for repeated streaks, distracting silhouettes and surface detail that disappears at this distance.','structure'),
 ('post','Post and outlet','Trace the cap, bands, shoe and anchors to the ground. Check where the pipe ends and where standing water meets the edge of a slab.','barriers'),
 ('interior','Freight interior','Look past the entrance at the panel returns, kick plates, timber boards, straps and numbered loads. The back wall and target visibility still need a movement test.','interior'),
 ('steel','Door head','Inspect the sign supports, striped flashing and light cage. Compare the pipe, collar and support on the right.','lights'),
 ('turn','Vent return','Check the outside corners of the louvre, blade spacing, screen and pipe finish against the unchanged brick.','vents'),
 ('roof','Roofline','Follow each folded joint along the canopy. Check the flues, roof housings and raised seams against the silhouette.','roof'),
 ('street','Outer sheds','The ribbed blocks now read as cabinets with separate doors, handles, vents and identifiers. Check the shutters behind them.','context'),
 ('in04','Service aisle','Stand just inside 04 at a 1.58 m eye height. Follow the left edge of the stack to the rear. Both versions use the same camera.','interior'),
 ('out04','Leaving service','Look back towards the street at a 1.16 m eye height. The rear crate used to occupy this line. Check the post bases on the right.','interior'),
 ('out03','Leaving freight','Look back from the rear of 03 at a 1.16 m eye height. Trace the lane between the crate edges and the wall guards.','interior'),
 ('apron-clay','Grate in clay','With surface colours suppressed, inspect the drop into the drain, ledges between the bars and chipped joint edges.','ground'),
 ('service-clay','Door in clay','With both finishes removed, examine the added guard rails and panel depth. The existing aperture dimensions stay fixed.','lining'),
 ('corner','Window corner','This pair starts one version earlier, before the frame rebuild. Look for the stepped section, fittings, compound, drip hood and cast sill. The yard pass preserves the rebuilt assembly.','office trim'),
 ('office','Dispatch window','This comparison also starts before the frame rebuild. Compare the installed window and room. The glass still uses an approximate reflection.','window')]
# Keep the two historical window views last. Only those use the older detail baseline.
def main():
    rows=list(csv.DictReader((P/'Parts.csv').open(encoding='utf8')))
    data=[[r[t] for t in ['part','family','delta','materials','mapping','role','task']] for r in rows]
    info=json.loads((P/'records/report.json').read_text())
    assert [info['candidate'],info['totals']['same'],info['totals']['revised'],info['totals']['removed'],info['totals']['added']]==[7529,2705,528,495,4296] and len(data)==8024
    old,new=[load(P/'records'/(name+'.json'))['records'] for name in ['window','candidate']]
    assert set(old)|set(new)=={r[0] for r in data}
    for row in data:
        a=old.get(row[0]); b=new.get(row[0])
        changes=[k for k in ('shape','placement','finish') if a and b and a[k]!=b[k]]
        row.extend([', '.join(changes), ' | '.join(a['materials']) if a else '', a['sheet'] if a else ''])
    routes=compare()
    assert routes==load(P/'records/routes.json')
    for name,entry in routes.items():
        scan=load(P/'records'/(name+'-paths.json'))
        for bay,values in entry['bays'].items():
            values.update(scan['bays'][bay])
    groups=sorted(info['counts'])
    nav=''.join(f'<button id="n{i}" onclick="view({i})"><span>{i+1:02}</span>{html.escape(t)}</button>' for i,(k,t,msg,f) in enumerate(catalog))
    opts=''.join(f'<option value="{f}">{f.title()}</option>' for f in groups)
    images={}
    for k,*_ in catalog:
        for suffix in ['before','after']:
            key=k+('' if k.endswith('-clay') else '-')+suffix
            b=subprocess.check_output(['magick',str(P/'plates'/(key+'.png')),'-quality','93','webp:-'])
            im=Image.open(io.BytesIO(b));im.load();assert im.width>=960 and abs(im.width*5/8-im.height)<1
            images[key]='data:image/webp;base64,'+base64.b64encode(b).decode()
    txt=(P/'viewer.html').read_text().replace('__NAV__',nav).replace('__OPTIONS__',opts)
    for k,v in [('DATA',data),('CAT',catalog),('ROUTES',routes),('IMAGES',images),('CRITERIA',json.loads((P/'criteria.json').read_text()))]:
        txt=txt.replace('__'+k+'__',json.dumps(v,separators=(',',':')).replace('<',r'\u003c'))
    (P/'Depot-Remediation.html').write_text(txt)
    print(len(images),'verified views',len(data),'parts')
if __name__=='__main__':main()
