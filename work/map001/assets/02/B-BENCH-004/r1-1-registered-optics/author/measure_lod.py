"""Run: python measure_lod.py PATH_TO_R1_MESHES PATH_TO_EVIDENCE [OPTIONAL_R1_1_MESHES]. Requires C++ compiler, NumPy, SciPy, Pillow. Produces measured silhouette and visible-role bounds at the physical 5m transition. Projection not native GPU or frame-time proof."""
from pathlib import Path
import sys,ctypes,subprocess,tempfile,numpy as np,scipy.ndimage as nd,math,json,hashlib
from PIL import Image,ImageDraw,ImageFont
A=Path(sys.argv[1]);P=Path(sys.argv[2]);P.mkdir(parents=True,exist_ok=True);B=Path(sys.argv[3])if len(sys.argv)>3 else A
R=['timber','endcut','stone','rail','rubber'];cols=np.array([[27,31,37],[183,141,94],[132,87,56],[143,151,144],[79,105,126],[77,63,78]],dtype='uint8'); receipts={};G={}
for k in ['Near','Far']:
 V=[];T=[];I=[];receipts[k]={}
 for i,r in enumerate(R,1):
  fn=f'SM_Nerlow_{r}_{k}.obj';p=(B/fn) if (B/fn).is_file() else A/fn;raw=p.read_bytes();v=[];f=[]
  for l in raw.splitlines():
   if l.startswith(b'v '):v.append(tuple(map(float,l.split()[1:4])))
   if l.startswith(b'f '):f.append(tuple(int(t.split(b'/')[0])-1 for t in l.split()[1:]))
  count=sum(len(x)for x in V);V.append(np.array(v));T.append(np.array(f,dtype='int32')+count);I.append(np.full(len(f),i,dtype='uint8'));receipts[k][r]={'triangles':len(f),'sha256':hashlib.sha256(raw).hexdigest()}
 G[k]=[np.ascontiguousarray(np.concatenate(i))for i in (V,T,I)]
TMP=tempfile.TemporaryDirectory();so=Path(TMP.name)/'raster.so';subprocess.run(['c++','-O3','-std=c++11','-shared','-fPIC',str(Path(__file__).with_name('registered_depth.cpp')),'-o',str(so)],check=True);D=ctypes.CDLL(str(so)).raster;D.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*6;D.restype=None
S=3;W=414;H=214;h,w=H*S,W*S;foc=540/math.tan(math.radians(61.)/2);goal=np.array([0.,.23,-.06]);palette=ImageFont.load_default()
def project(k,yaw,h_eye,radius):
 v,t,i=G[k];view=np.array([math.cos(yaw),0,math.sin(yaw)]);dh=h_eye-goal[1];eye=goal+np.array([0,dh,0])+view*math.sqrt(radius**2-dh**2);f=goal-eye;f/=np.linalg.norm(f);right=np.cross(f,[0,1,0]);right/=np.linalg.norm(right);up=np.cross(right,f);p=v-eye;z=p@f;xy=np.ascontiguousarray(np.column_stack(((p@right)/z*foc*S+w/2,-(p@up)/z*foc*S+h/2,1/z)));a=np.zeros((h,w),dtype='float32');b=np.zeros((h,w),dtype='uint8');c=b.copy();D(w,h,len(t),*[x.ctypes.data for x in [xy,t,i,a,b,c]]);assert all(not q.any()for q in [b[0],b[-1],b[:,0],b[:,-1]]),'crop';return b,c
rows=[];plates=[]
for j in range(12):
 yaw=math.radians(j*30+7)
 for y in [.24,.85,1.63]:
  a,wa=project('Near',yaw,y,5.);b,wb=project('Far',yaw,y,5.);u=a!=0;v=b!=0;union=(u|v);both=(u&v);box=nd.find_objects(union,max_label=1)[0];A0=u[box];B0=v[box];AA=np.pad(A0,3);BB=np.pad(B0,3);sa=AA^nd.binary_erosion(AA);sb=BB^nd.binary_erosion(BB);d=float(max(nd.distance_transform_edt(~sa)[sb].max(),nd.distance_transform_edt(~sb)[sa].max())/S)
  rr={'azimuth_deg':round(math.degrees(yaw)),'eye_height_m':y,'center_distance_m':5.,'silhouette_iou':float(both.sum()/union.sum()),'max_projected_edge_px':d,'switched_visible_surface_area_px':float(((a!=b)&both).sum()/S**2),'exposed_rubber_px_near':float((a==5).sum()/S**2),'exposed_rubber_px_far':float((b==5).sum()/S**2)};rows.append(rr)
  if j==9 and y==.85:
   for k,m,vw in [('Near',a,wa),('Far',b,wb)]:
    im=cols[m].copy();im[vw>0]=[40,43,48];im=Image.fromarray(im).resize((W*2,H*2),Image.Resampling.LANCZOS);plates.append(im)
result={'asset_id':'B-BENCH-004','native_threshold_m':5.0,'physical_scene':'Actual asset from reference point; native per-mesh distance centres need not switch all 5 roles simultaneously. This does not estimate GPU time. Wireframe images show actual triangles in software projection, not a Godot screen capture.','material_ids':R,'camera':'61deg vertical at 1080h; 3x subpixel samples; 36 positions; CPU inverse-depth triangle zbuffer at 5m from fixed centre (0,.23,-.06); ground absent also reveals lower hardware; no crop in any view.','meshes':receipts,'poses':len(rows),'lowest_silhouette_iou':min(i['silhouette_iou']for i in rows),'max_projected_edge_px':max(i['max_projected_edge_px']for i in rows),'most_exposed_rubber_px_far':max(i['exposed_rubber_px_far']for i in rows),'max_role_change_area_px':max(i['switched_visible_surface_area_px']for i in rows),'rows':rows};(P/'lod-handoff.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k]for k in ['poses','lowest_silhouette_iou','max_projected_edge_px','most_exposed_rubber_px_far','max_role_change_area_px']}))
canvas=Image.new('RGB',(W*2,H*4+90),(27,31,37));font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19);draw=ImageDraw.Draw(canvas)
for j,(im,c)in enumerate(zip(plates,['Near: 41,160 actual triangles','Far: 7,112 actual triangles'])):
 y=j*(H*2+42);canvas.paste(im,(0,y));draw.text((18,y+H*2+1),c,font=font,fill='white')
canvas.save(P/'source-wireframe-lod.png')
