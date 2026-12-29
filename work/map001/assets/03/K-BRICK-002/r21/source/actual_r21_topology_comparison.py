"""Actual metric projected triangle edge drawings from exported OBJ geometry, not imagined topology. Same source region crop for R2 and optimized R2.1."""
from pathlib import Path
import sys,hashlib,json,numpy as np
import matplotlib;matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
r=Path(__file__).resolve().parents[1];R2=Path(sys.argv[1]).resolve();P=r/'production';E=r/'evidence';out=r/'previews';out.mkdir(exist_ok=True)
def read(f):
 v=[];faces=[]
 for l in f.read_text().splitlines():
  if l.startswith('v '):v.append([float(x)for x in l.split()[1:]])
  elif l.startswith('f '):faces.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
 return np.array(v)*1000,np.array(faces)
files=[R2/'production/SM_Tallowick_BuffBrick_1_1_Near_LipR2.obj',P/'SM_Tallowick_BuffBrick_1_1_Near_LipR21.obj'];fig,axes=plt.subplots(1,2,figsize=(9.8,4.8),facecolor='#1b2023');bounds=[650,850,650,850]
for a,f,name in zip(axes,files,['R2 actual 43,518 tris','R2.1 actual 33,118 tris']):
 v,F=read(f);xy=v[:,[0,2]];segs=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1);segs=np.unique(segs,axis=0);p=xy[segs];mask=(p[:,:,0].max(1)>=bounds[0])&(p[:,:,0].min(1)<=bounds[1])&(p[:,:,1].max(1)>=bounds[2])&(p[:,:,1].min(1)<=bounds[3]);p=p[mask];lc=LineCollection(p,colors='#91a8b4',linewidths=.45);a.add_collection(lc);a.set_xlim(*bounds[:2]);a.set_ylim(*bounds[2:]);a.set_aspect('equal');a.set_facecolor('#262c30');a.set_title(name,color='white',fontsize=12);a.tick_params(labelcolor='white',colors='#bac9cf');a.set_xlabel('source x / mm',color='white');a.set_ylabel('source z / mm',color='white')
fig.suptitle('TALLOWICK · Actual exported triangles in the same 200mm source crop',color='white',fontsize=14);fig.tight_layout();f=out/'Tallowick-R2-R21-actual-local-source-topology.jpg';fig.savefig(f,dpi=102,facecolor=fig.get_facecolor());plt.close(fig);(E/'actual-r21-topology-comparison-register.json').write_text(json.dumps({'scope':'Actual projected OBJ triangle edge lines, same metric crop, not a conceptual diagram or texture screenshot.','crop_mm':bounds,'source_files':[{'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}for f in files],'preview':f.name,'preview_sha256':hashlib.sha256(f.read_bytes()).hexdigest()},indent=2)+'\n')
