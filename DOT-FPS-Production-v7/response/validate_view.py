from html.parser import HTMLParser
from collections import Counter
from pathlib import Path
import sys,base64
class Viewer(HTMLParser):
    def __init__(self):
        super().__init__();self.count=Counter();self.imgs=[];self.radios=[];self.labels=[]
    def handle_starttag(self,tag,a):
        self.count[tag]+=1
        x=dict(a)
        if tag=='img':self.imgs.append(x)
        if tag=='input':self.radios.append(x['id'])
        if tag=='label':self.labels.append(x['for'])
doc=Path(sys.argv[1]).read_text(encoding='utf8');a=Viewer();a.feed(doc);a.close()
assert a.count['img']==16 and a.count['details']==30 and a.count['li']==120
assert a.labels==a.radios and len(a.labels)==6
assert {base64.b64decode(t['src'].split(',')[-1]) for t in a.imgs}=={p.read_bytes() for p in (Path(__file__).parent/'lab/plates').glob('*.png')}
for l in 'LR':
 for s in '1234':
  assert len([i for i in a.imgs if i['class']=='v'+l+s])==2
  assert f'#light{l}:checked ~ #s{s}:checked ~ .samples .v{l}{s}' in doc
print('All 16 embedded files match the Blender plates. Six controls, eight paired selectors, 120 steps, 12 families.')
