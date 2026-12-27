"""Find a genuinely different registered cement skin for one second 768×512mm panel.
Independent four-field search across new and preserved A regions. Bounded scan measurement, not global uniqueness."""
from pathlib import Path
import numpy as np,json,hashlib,sys
from PIL import Image
old=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();d=old/'source-intake';ev=out/'evidence'
info=json.loads((d/'info.json').read_text());table=json.loads((d/'files.json').read_text());r3=json.loads((old/'evidence/source-region-preflight.json').read_text());survey={}
for k in ['Diffuse','Rough','Displacement','nor_gl']:
 f=d/('survey-'+k+'.png');r=table[k]['1k']['png'];assert f.stat().st_size==r['size'] and hashlib.md5(f.read_bytes()).hexdigest()==r['md5'];a=np.asarray(Image.open(f));a=a[:,:,0] if a.ndim>2 and k!='Diffuse' else a[:,:,:3].mean(2) if a.ndim>2 else a;survey[k]=a.astype('f')
origins=[[83,18],[354,704],[552,798],[212,904]];height=[118,138,107,149];D=info['dimensions'][0];prev=r3['regions'];new=[]
for i,((x,y),bh) in enumerate(zip(origins,height)):
 box=[x,y,int(np.ceil(x+783.5*1024/D)),int(np.ceil(y+(bh+8)*1024/D))];assert box[2]<1023 and box[3]<1023
 for oy in [0,255.5,514,769]:
  for tx in [173,513,853]:assert not (box[0]-7<=tx<=box[2]+7 and box[1]-7<=115+oy<=box[3]+7)
 assert all(not(box[1]-4<=ss<=box[3]+4) for ss in [0,342,681,1023])
 for pr in prev:
  q=pr['survey_1k_bounding_xyxy'];assert min(q[2],box[2])<=max(q[0],box[0]) or min(q[3],box[3])<=max(q[1],box[1])
 new.append({'board':i+1,'survey_1k_bounding_xyxy':box,'chart_origin_1k_xy':[x,y],'face_height_mm':bh})
def feature(rows):
 pp=[]
 for b in rows:
  x,y,w,h=b['survey_1k_bounding_xyxy']
  for iy in range(y+9,h-8,7):
   for ix in range(x+9,w-8,7):pp.append([ix,iy,b['board']])
 loc=np.array(pp);dy,dx=np.meshgrid(np.arange(-7,8,2),np.arange(-7,8,2));pack=[] 
 for k,a in survey.items():
  mat=a[loc[:,1,None]+dy.ravel(),loc[:,0,None]+dx.ravel()];mat-=mat.mean(1,keepdims=True);mat/=np.maximum(np.linalg.norm(mat,axis=1,keepdims=True),1e-9);pack.append(mat)
 return loc,pack
al,A=feature(prev);bl,B=feature(new);positive=[];maxv=-3.
for file,lab in [(B,'B vs A'),([np.concatenate([x,A[i][:5]]) for i,x in enumerate(B)],'five deliberately inserted exact A copies')]:
 cnt=0;mx=-3.
 for j in range(0,len(file[0]),100):
  score=np.ones((len(file[0][j:j+100]),len(al)),'f')
  for k,q in enumerate(file):score=np.minimum(score,q[j:j+100]@A[k].T)
  cnt+=int(np.count_nonzero(score>.915));mx=max(mx,float(score.max()))
 positive.append({'test':lab,'cross_source_station_pairs':len(file[0])*len(al),'min_4_registered_role_r_above_.915':cnt,'strongest_multi_field_score':mx})
assert positive[0]['min_4_registered_role_r_above_.915']==0 and positive[1]['min_4_registered_role_r_above_.915']>=5,positive
z={'id':'K-CONCRETE-003 Serrin, R4b adjacent pair prototype; one additional actual manufactured surface, never a new K slot','claim':'Four previously unused, nonoverlapping, tie- and seam-free registered cement scan regions at the unchanged physical scale. Two authentic adjacent panels do not establish indefinite variation. Finite A/B 1K multirole audit and planted wrong-copy rejection. All earlier primary sources/accepted R3 left unchanged.','source_full_register':r3['files_1k'],'old_a':prev,'regions':new,'checks':positive};(ev/'source-region-preflight.json').write_text(json.dumps(z,indent=2)+'\n');print(positive)
