from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(sys.argv[1]);J=json.load(open(r/'proof/mesh-lightmap-comparison.json'));by={v['mesh']:v for v in J['rows']};selrows=json.load(open(r/'selective/native.json'))['meshes'];chosen=('Near-wood','Near-ticking','Near-linen');record=[];stats=[0,0]
for n in selrows:
 k=n['stem'];expected=r/('candidate' if k in chosen else 'control')/(k+'.bin');actual=r/'selective'/(k+'.bin');h=lambda v:hashlib.sha256(v.read_bytes()).hexdigest();assert h(expected)==h(actual),k
 checks={'mesh':k,'matches':('blanket-trial known good individual unwrap' if k in chosen else 'original native attributes plus all original faces byte-for-byte'),'actual_all_native_attribute_and_index_bytes':actual.stat().st_size,'sha256':h(actual),'native_imported_triangles':n['indices']//3,'area_hint':n['layer_hint'],'secondary_uv_vertex_count':n['uv2']};record.append(checks)
 if k in chosen:
  u=by[k]['secondary'];assert u['out_of_bounds_vertices']==0 and u['zero_area_triangles']==0 and u['overlapping_interior_probe_cells']==0;stats[0]+=u['atlas_probe_cells'];stats[1]+=u['chart_covered_probe_cells']
allhint=sum(c['secondary']['native_hint'][0]*c['secondary']['native_hint'][1] for c in J['rows']);selhint=sum(i['area_hint'][0]*i['area_hint'][1] for i in record)
fn=r/'proof/selective-native-digest.json';fn.write_text(json.dumps({'scope':'All real native triangles, produced vertex/normal/UV0/[UV2]/index bytes compared. The three selected receivers match the known verified native trial one-to-one; nine unmodified mesh buffers match the original byte-for-byte. Nominal size is a geometry import hint, not runtime GPU footprint or packed live LightmapGI atlas.','all_native_12_same_selected_or_protected':True,'all_12_unsafely_eligible_nominal_texels':allhint,'selected_three_nominal_texels':selhint,'percent_reduction_from_blanket_unwrap_hint_only':round((1-selhint/allhint)*100,2),'actual_chart_tests_3x':{'test_cells':stats[0],'strict_interior_coverage':stats[1],'overlap_cells':0},'rows':record},indent=2)+'\n')
# The following is a labeled technical diagram of the actual imported secondary-UV triangles, not scene imagery.
W,H=900,352;page=Image.new('RGB',(W,H),(25,29,32));d=ImageDraw.Draw(page)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bd='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(n,b=False):
 try:return ImageFont.truetype(bd if b else font,n)
 except:return ImageFont.load_default()
d.text((12,6),'Measured secondary UVs from the actual static props',font=F(18,True),fill=(231,235,237));d.text((12,32),'Godot 4.8 native mesh inspector  /  UV coverage, not a render or baked light',font=F(12),fill=(186,201,206))
pal=[(124,176,163),(194,154,116),(160,166,204),(166,193,129),(208,148,140),(125,163,190),(198,169,158),(181,172,110)]
for hID,k in enumerate(chosen):
 n=next(e for e in selrows if e['stem']==k);p=r/'selective'/(k+'.bin');b=p.read_bytes();nv=n['vertices'];uv=np.frombuffer(b,dtype='<f4',count=nv*2,offset=nv*32).reshape(-1,2);ids=np.frombuffer(b,dtype='<i4',count=n['indices'],offset=nv*40).reshape(-1,3);uvkey=np.around(uv*1e6).astype(int)
 root=list(range(nv))
 def find(j):
  while root[j]!=j:root[j]=root[root[j]];j=root[j]
  return j
 def union(a,b):
  a=find(a);b=find(b);root[a]=b
 known={}
 for j,x in enumerate(uvkey):
  v=tuple(x)
  if v in known:union(j,known[v])
  else:known[v]=j
 for a,bb,c in ids:union(int(a),int(bb));union(int(bb),int(c))
 groups=sorted(set(map(find,range(nv))));ci={c:i for i,c in enumerate(groups)};pw=260;x0=16+hID*298;y0=58
 d.rectangle((x0,y0,x0+pw,y0+pw),fill=(41,48,50),outline=(123,134,133))
 for t in ids:
  xy=[(x0+float(v[0])*pw,y0+float(v[1])*pw) for v in uv[t]];d.polygon(xy,fill=pal[ci[find(int(t[0]))]%len(pal)])
 w,hh=n['layer_hint'];d.text((x0,y0+pw+6),f'{k[5:].title()}    {w}×{hh} map hint',font=F(13),fill='white')
(r/'previews').mkdir(exist_ok=True);page.save(r/'previews/actual-native-uv-coverage.webp',quality=93,method=6)
print(len(record),allhint,selhint,stats,hashlib.sha256(fn.read_bytes()).hexdigest())
