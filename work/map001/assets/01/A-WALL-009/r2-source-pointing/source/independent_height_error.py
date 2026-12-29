from pathlib import Path
import sys,json,numpy as np,hashlib
from scipy.ndimage import label,gaussian_filter,distance_transform_edt,map_coordinates
from matplotlib.tri import Triangulation
from PIL import Image
r2=Path(__file__).resolve().parents[1];r1=r2.parent/'r1-cresset';donor=Path(sys.argv[1]);h=np.asarray(Image.open(donor/'TEX_URB_Brick_Aged_001_HeightSource16.png'))/65535
rgb=np.asarray(Image.open(donor/'TEX_URB_Brick_Aged_001_BaseColor.png'),float);m=gaussian_filter(rgb[:,:,0]-rgb[:,:,1],1.,mode='wrap')<23.5;ids,n=label(m);keep=np.unique(ids[m.mean(axis=1)>.82]);m=np.isin(ids,keep[keep>0]);mp=np.pad(m,32,mode='wrap');sd=gaussian_filter((distance_transform_edt(mp)-distance_transform_edt(~mp))[32:-32,32:-32],.55,mode='wrap')
# Probe a second displaced test grid, not the 87,607 stations used by the source generator.
x=np.linspace(.621+.0017,3.433-.0029,260);y=np.linspace(.252+.0023,3.084-.0012,274);xx,yy=np.meshgrid(x,y);x=xx.ravel();y=yy.ravel();u=x/2.4+.127;v=y/1.2+.413;p=np.vstack((((1-v)*1024-.5)%1024,(u*2048-.5)%2048));hh=map_coordinates(h,p,order=1,mode='grid-wrap');ds=map_coordinates(sd,p,order=1,mode='grid-wrap')
raw=-.83+.060*(hh-.75);s=np.clip((ds+3.6)/8.4,0,1);tgt=raw-.0028*(s*s*(3-2*s));joint=abs(ds)<7.0;report={}
def facts(path,nf):
 p=path.read_text().splitlines();vv=np.array([list(map(float,i.split()[1:4]))for i in p if i.startswith('v ')]);ff=np.array([[int(k.split('/')[0])-1 for k in i.split()[1:]] for i in p if i.startswith('f ')][:nf]);mx=ff.max()+1;vv=vv[:mx];t=Triangulation(vv[:,0],vv[:,1],ff);hit=t.get_trifinder()(x,y);assert hit.min()>=0,hit.min()
 vs=vv[ff[hit]];d1=vs[:,1,:]-vs[:,0,:];d2=vs[:,2,:]-vs[:,0,:];dx=x-vs[:,0,0];dy=y-vs[:,0,1];den=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];b=(dx*d2[:,1]-dy*d2[:,0])/den;c=(d1[:,0]*dy-d1[:,1]*dx)/den;pred=vs[:,0,2]+b*d1[:,2]+c*d2[:,2]
 ef=abs(pred-tgt)*1000;eo=abs(pred-raw)*1000
 return {'mesh_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'evaluated_actual_triangles':nf,'mean_vs_R2_authored_joint_surface_mm':round(float(ef[joint].mean()),5),'p95_vs_R2_authored_joint_surface_mm':round(float(np.quantile(ef[joint],.95)),5),'mean_vs_unmodified_donor_height_mm':round(float(eo.mean()),5),'p95_vs_unmodified_donor_height_mm':round(float(np.quantile(eo,.95)),5),'mean_vs_R2_surface_entire_face_mm':round(float(ef.mean()),5)}
orig=json.loads((r1/'native/source-dimensions.json').read_text())['roles'];new=json.loads((r2/'native/source-pointing.json').read_text())['roles']
for key,host,r in [('R1Near',r1,orig['InfillNear']),('R2Hero',r2,new['Near']),('R2Mid',r2,new['Far']),('both_distant_original_Lod1',r1,orig['InfillFar'])]:report[key]=facts(host/'native'/r['file'],r['front_faces'])
out={'asset':'A-WALL-009','test':'Independent offset position samples directly interpolated on written OBJ source indices. Two reference columns deliberately distinguish actual supplier scan heights from additional 2.8mm authored mortar seat.','stations':len(x),'joint_stations':int(joint.sum()),'comparisons':report}
(r2/'checks/independent-registration-error.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:[v['mean_vs_R2_authored_joint_surface_mm'],v['p95_vs_R2_authored_joint_surface_mm']]for k,v in report.items()}))
