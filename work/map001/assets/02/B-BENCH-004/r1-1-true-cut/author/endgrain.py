"""Use a provenance-verified, real sanded oak cross section; no ring equations or synthetic pore noise. Only cap UV coordinates/material maps change. The display block remains a renderable 3D asset. In-process registration reports exact dimensions, grain scale, and untouched geometry."""
from pathlib import Path
import numpy as np,math,json,hashlib,sys
from PIL import Image
from scipy.ndimage import gaussian_filter
r=Path(__file__).resolve().parents[1];p=r/'production';a=p/'Map001/Props/B-BENCH-004';base=Path(sys.argv[1]);source=r/'stock/Taxelson-QURO-Oland-1200dpi.jpg';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)=='f736e95d8d1add6bd73001767c5aef942afb8fadaf26adfb167106cf9f283c20';im=Image.open(source);assert im.size==(1296,10784)
# The very peripheral dark field and small scale markings are outside this optical crop.
crop_xyxy=[72,460,1224,10268];xx=crop_xyxy[2]-crop_xyxy[0];yy=crop_xyxy[3]-crop_xyxy[1];crop=im.crop(crop_xyxy).transpose(Image.Transpose.ROTATE_90).resize((2048,256),Image.Resampling.LANCZOS);raw=np.asarray(crop.convert('RGB'),np.float32)/255.
ax=.227/10784;scale=1.92;domain_w=yy*ax*scale;domain_h=xx*ax*scale
al=np.asarray(Image.open((base/'production/Map001/Props/B-BENCH-004/textures/Nerlow_OiledLongFace.png')).convert('RGB'),np.float32)/255.;face_med=np.median(al.reshape(-1,3),axis=0)
med=np.median(raw.reshape(-1,3),axis=0);ratio=np.clip(raw/med,.38,1.69);lum=raw@np.array([.2126,.7152,.0722],np.float32)
# End grain absorbs oil more strongly. Cross-polarized BRDF wasn't measured: author strengths are written to receipt.
mapped=face_med[None,None,:]*np.array([.79,.84,.88],np.float32)*(.23*(lum/np.median(lum))[...,None]+.77*ratio)
# Derive a shallow pore signal from dark local depressions in the actual sample. No generated circles, gradients or freestanding noise.
background=gaussian_filter(lum,(2.5,3.0),mode='reflect');deep=np.maximum(background-lum,0);p96=max(.015,float(np.percentile(deep,96)));pit=np.clip(deep/p96,0,1.34)
du=domain_w/2048.;dv=domain_h/256.;height=-.000070*pit+.000017*(lum-np.median(lum));dx=np.gradient(height,du,axis=1);dy=-np.gradient(height,dv,axis=0);n=np.stack([-dx,-dy,np.ones_like(dx)],-1);n/=np.linalg.norm(n,axis=-1)[...,None];rough=np.clip(.655+.16*pit+.084*(np.median(lum)-lum),.61,.88)
t=a/'textures';cfg=json.loads((r/'proof/finishes.json').read_text());entry=cfg['endcut'];names={'BaseColor':'Nerlow_ExposedEnd.png','Roughness':'Nerlow_ExposedEnd_Roughness.png','NormalGL':'Nerlow_ExposedEnd_NormalGL.png'};arr={'BaseColor':np.clip(mapped,0,1),'Roughness':rough,'NormalGL':(n+1)*.5}
for key,basename in names.items():Image.fromarray(np.uint8(np.rint(np.clip(arr[key],0,1)*255.))).save(t/basename,compress_level=7)
entry['description']='Taxelson photographed transverse European oak heartwood / oiled faces and derived open grain';entry['normal_strength']=.75;entry['specular_level']=.31;(r/'proof/finishes.json').write_text(json.dumps(cfg,indent=2)+'\n')
mat=a/'materials/MAT_Nerlow_endcut.tres';ms=mat.read_text();ll=[s for s in ms.splitlines() if not s.startswith(('resource_name =','normal_scale ='))];ll.append('resource_name = "'+entry['description']+'"');ll.append('normal_scale = 0.75');mat.write_text('\n'.join(ll)+'\n')
def xyzlocal(v,alpha):
 x,y,z=v;return x*math.cos(alpha)-(z+1.86)*math.sin(alpha),y,x*math.sin(alpha)+(z+1.86)*math.cos(alpha)-1.86
def rewrite(f,d):
 V=[];N=[];F=[];used={};board=None;surv=[];ref={};cut_ranges={};names=set();railR=1.860;half=.438;pitch=.876/18
 for line in f.read_text().splitlines():
  if line.startswith('v '):V.append(line);surv.append(line)
  elif line.startswith('vn '):N.append(line);surv.append(line)
  elif line.startswith('# component '):board=int(line.split('_')[-1]);F.append(line);names.add(board)
  elif line.startswith('f '):
   ft=[];op=[]
   for tr in line.split()[1:]:
    vs,vt,vn=map(int,tr.split('/'));pos=list(map(float,V[vs-1][2:].split()));alpha=-half+(board+.5)*pitch;x,y,z=xyzlocal(pos,alpha);end=1 if z>0 else 0;index=board*2+end
    # Deterministic separate sample origins; paired ends stay in authentic stock and never wrap seams.
    center=.17+.66*((.38196601125*board+(.1716 if end else .6244))%1.);phase=(-2.2,-.9,1.6,.55,2.05,-1.35)[(board+end*3)%6]*math.pi/180.;fx=1 if (board+end)%3 else -1;fy=1 if ((board//2)+end)%3 else -1;dy=y-(.412+.0085*z+.0197)
    U=center+fx*(x*math.cos(phase)-dy*math.sin(phase))/domain_w;T=.50+fy*(x*math.sin(phase)+dy*math.cos(phase))/domain_h
    assert .005<U<.995 and .005<T<.995,(board,end,U,T,x,y,z)
    key=(round(U,8),round(T,8));ui=used.setdefault(key,len(used)+1);ft.append(f'{vs}/{ui}/{vn}');op.append([vs,vn]);cut_ranges.setdefault((board,end),[]).append(key)
   F.append('f '+' '.join(ft));ref[len(ref)]=op
 assert len(names)==18 and len(cut_ranges)==36
 text='# Nerlow original end surfaces. Same indexed vertex and normals; registered actual Taxelson crosscut, no image wraps.\n'+'\n'.join(V+['vt %.8f %.8f'%q for q in used]+N+F)+'\n';d.write_text(text)
 original=[[(int(k.split('/')[0]),int(k.split('/')[2]))for k in l.split()[1:]]for l in f.read_text().splitlines()if l.startswith('f ')];compar=[[(int(k.split('/')[0]),int(k.split('/')[2]))for k in l.split()[1:]]for l in text.splitlines()if l.startswith('f ')];assert original==compar
 def ident(z):return hashlib.sha256(('\n'.join(z)+'\n').encode()).hexdigest()
 return {'vertices':len(V),'faces':len(ref),'v_vn_and_index_exact':True,'vertex_lines_sha256':ident(V),'normal_lines_sha256':ident(N),'36_physical_end_ranges':{f'{k[0]}-{"outer" if k[1] else "inner"}':[np.min(v,axis=0).tolist(),np.max(v,axis=0).tolist()]for k,v in cut_ranges.items()}}
reg={}
for tier in ['Near','Far']:
 name='SM_Nerlow_endcut_'+tier+'.obj';reg[tier]=rewrite(base/'production/Map001/Props/B-BENCH-004/meshes'/name,a/'meshes'/name)
proof={'input_sha256':sha(source),'published_sample_dpi':1200,'published_original_length_m':.227,'source_crop_pixels_xyxy':crop_xyxy,'crop_scale':scale,'source_mapped_dimensions_m':[domain_w,domain_h],'actual_raster':[2048,256],'unmodified_long_face_median_rgb_0to255':(face_med*255).tolist(),'contact_or_position_changes':0,'new_measured_PBR_maps':False,'maximum_authored_pore_depth_um':float(abs(height.min())*1e6),'r1_1_unwrapped':reg,'no_applied_random_noise':True};(r/'proof/cut-registration.json').write_text(json.dumps(proof,indent=2)+'\n')
