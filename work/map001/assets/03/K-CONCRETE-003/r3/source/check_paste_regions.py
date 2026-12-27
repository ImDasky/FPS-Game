"""Candidate source only. Prefer four distinct tie-free strips to tiling a whole source chart, which visibly repeats.
Comparison is bounded at the 1k survey level; it is not a claim that the original scans have no repetition."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
root=Path(sys.argv[1]);d=root/'source-intake';e=root/'evidence';e.mkdir(exist_ok=True,parents=True)
sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
info=json.loads((d/'info.json').read_text());table=json.loads((d/'files.json').read_text());roles=['Diffuse','Rough','Displacement','AO','nor_gl'];maps={}
for k in roles:
 p=d/('survey-'+k+'.png');r=table[k]['1k']['png'];assert p.stat().st_size==r['size'] and hashlib.md5(p.read_bytes()).hexdigest()==r['md5'];a=np.asarray(Image.open(p));assert a.shape[:2]==(1024,1024)
 if a.ndim==3:
  if k=='Diffuse':a=a[:,:,:3].mean(2)
  else:a=a[:,:,0]
 maps[k]=a.astype('f')/(65535. if a.max()>255 else 255.)
# Survey coordinates, equal physical scale from supplier 1805mm chart. Extended bounds include future 4mm feather each side and x join.
origins=[[508,148],[122,233],[440,423],[116,514]]
bh=[118,138,107,149];D=info['dimensions'][0];xy=[];regions=[]
for i,((x,y),height) in enumerate(zip(origins,bh)):
 w=(768.+15.5)*1024/D;h0=(height+8.)*1024/D
 box=[x,y,int(np.ceil(x+w)),int(np.ceil(y+h0))];assert box[2]<1023 and box[3]<1023
 for oy in [0,255.5,514,769]:
  # Obvious existing tie-socket cohorts around y=115,372,630,883 and x=173,513,853. Exclude even a 7px neighborhood.
  ty=115+oy
  for tx in [173,513,853]:assert not (box[0]-7<=tx<=box[2]+7 and box[1]-7<=ty<=box[3]+7),box
 assert all(not(box[1]-4<=s<=box[3]+4) for s in [0,342,681,1023])
 for k in range(box[1]+9,box[3]-8,5):
  for j in range(box[0]+9,box[2]-8,5):xy.append((j,k,i))
 regions.append({'board':i+1,'survey_1k_bounding_xyxy':box,'chart_origin_1k_xy':[x,y],'face_height_mm':height})
xy=np.array(xy);rng=np.random.default_rng(185363);offs=np.arange(-7,8,2);dy,dx=np.meshgrid(offs,offs,indexing='ij');dx=dx.ravel();dy=dy.ravel()
mat=[]
for k in ['Diffuse','Rough','Displacement','nor_gl']:
 a=maps[k];v=a[xy[:,1,None]+dy,xy[:,0,None]+dx];v-=v.mean(1,keepdims=True);v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6);mat.append(v.astype('f'))
def search(arr,pos,step=100):
 count=0;top=-1;winner=None;distinct=len(pos);pairs=0
 for i in range(0,distinct,step):
  row=np.arange(i,min(i+step,distinct));score=np.ones((len(row),distinct),'f')
  for v in arr:score=np.minimum(score,v[row]@v.T)
  dx=pos[row,0,None]-pos[:,0];dy=pos[row,1,None]-pos[:,1];eligible=(np.arange(distinct)[None,:]>row[:,None]) & (dx*dx+dy*dy>27**2);pairs+=np.count_nonzero(eligible)
  score[~eligible]=-99;n=int(np.count_nonzero(score>.915));count+=n;mx=float(score.max())
  if mx>top:
   jj,kk=np.unravel_index(score.argmax(),score.shape);top=mx;winner=[pos[row[jj]].tolist(),pos[kk].tolist()]
 return {'candidate_joint_matches_min_of_4_fields_above_0p915':count,'max_joint_score':top,'strongest_pair_survey_xy_board':winner,'distinct_nonlocal_comparisons':int(pairs)}
real=search(mat,xy);new=np.array([[xy[q,0]+2200,xy[q,1]+2700,8] for q in [40,530,940,1234,1666]]);ctrl=search([np.concatenate([v,v[[40,530,940,1234,1666]]]) for v in mat],np.vstack([xy,new]));assert ctrl['candidate_joint_matches_min_of_4_fields_above_0p915']>=5;assert real['candidate_joint_matches_min_of_4_fields_above_0p915']==0,real
o={'candidate_only':True,'title':info['name'],'author':info['authors'],'rights':'CC0 1.0, Poly Haven; reference source only for the cement-rich casting face. No commercial-game extraction.','public_page':'https://polyhaven.com/a/concrete_wall_009','official_license':'https://polyhaven.com/license','dimensions_mm':info['dimensions'],'rejected_use_of_entire_chart':'Multiple regularly cloned/similar board tie and staining regions visible; using whole donor as a wall or duplicating that hardware would contradict original project direction.','r1_art_block':'Original Concrete040 exposed mineral across the whole tile masks the timber negative and supports an implausibly uninterrupted fin. Keep original substrate only in localized imperfect filling.','regions':regions,'sample_count':len(xy),'real':real,'injected_duplicate_rejection':ctrl,'files_1k':{k:{'bytes':(d/('survey-'+k+'.png')).stat().st_size,'sha256':sh(d/('survey-'+k+'.png')),'url':table[k]['1k']['png']['url']} for k in roles},'limitation':'Bounded four-role patch check and visual tie/seam exclusion on 1k only. Full-resolution sample rights, acquisition, physical scales, seam/negative tests and native matched visual still required.'}
(e/'source-region-preflight.json').write_text(json.dumps(o,indent=2)+'\n');print(len(xy),real,ctrl['candidate_joint_matches_min_of_4_fields_above_0p915'])

