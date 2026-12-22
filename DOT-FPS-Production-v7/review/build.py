"""Build a single-file offline viewer. No network needed."""
from pathlib import Path
import sys,base64,json
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root))
import dot
def brief(v):return {k:v[k] for k in ('id','title','family','requires','procedure','files','challenge')}
pics=['studies/'+k for k in ['Surfaces','Neutral','Reverse']]+['examples/'+k for k in ['old-clay','relief-clay','relief-clay-right','old-main','relief-main','transfer-main','relief-clay-raking']]
p=dot.read(root/'pilot.json')
g=dot.make_graph('pilot')
full=dot.make_graph(','.join(dot.read(root/'materials.json')))
d=dict(materials=dot.read(root/'materials.json'),graph=[brief(full[k]) for k in dot.order(full)],tasks=[dict(brief(g[t['id']]),stream=t['stream']) for t in p['tasks']],pics=['data:image/png;base64,'+base64.b64encode((root/(k+'.png')).read_bytes()).decode() for k in pics])
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'DOT-Surface-Review.html'
out.write_text((here/'template.html').read_text(encoding='utf8').replace('__PAYLOAD__',json.dumps(d,ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
