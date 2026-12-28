"""Same-camera A+A vs A+B; detect homologous repeated relief/optical motifs in actual native-geometry renders.
No global recognition score. Fixed op-camera/ROI registration, includes unchanged-left control for variability."""
from pathlib import Path
import json,sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
D=Path(sys.argv[1]);dst=Path(sys.argv[2]);a=np.asarray(Image.open(D/'02-duplicated-original-control.png').convert('RGB'),dtype='f');b=np.asarray(Image.open(D/'01-joined-original-and-secondary.png').convert('RGB'),dtype='f');assert a.shape==b.shape==(520,1152,3)
def lum(v):return v@np.array([.2126,.7152,.0722],dtype='f')
A=lum(a);B=lum(b);pixel_per_m=1152/1.63
# Sample identical physical points on each face, away from intentional guard and true board joints.
Y,X=np.meshgrid(np.linspace(.038,.474,281),np.linspace(.043,.725,425),indexing='ij');target=(Y>.036)&(Y<.512-.036)
for joint in [0.512-.118,0.512-.256,0.512-.363]:target&=np.abs(Y-joint)>.025
def take(im,right):return map_coordinates(im,[260-(Y-.256)*pixel_per_m-.5,576+((X if right else X-.768))*pixel_per_m-.5],order=1,prefilter=False)
def sim(x,y):
 x=x[target].astype('d');y=y[target].astype('d');return {'pearson_r':float(np.corrcoef(x,y)[0,1]),'rms_8bit':float(np.sqrt(np.mean((x-y)**2))),'mean_abs_8bit':float(np.mean(abs(x-y)))}
z={}
for scope,va,vb in [('unaltered_luma',A,B),('detail_bandpass',gaussian_filter(A,.7)-gaussian_filter(A,5.6),gaussian_filter(B,.7)-gaussian_filter(B,5.6))]:
 la,ra,lb,rb=take(va,False),take(va,True),take(vb,False),take(vb,True)
 z[scope]={'A+A_duplicate_original':sim(la,ra),'A+B_two_actual_faces':sim(lb,rb),'same_left_A_fixed_scene_control':sim(la,lb),'right_B_vs_old_A_at_registered_sites':sim(rb,ra)}
assert z['detail_bandpass']['A+A_duplicate_original']['pearson_r']>.80 and z['detail_bandpass']['A+B_two_actual_faces']['pearson_r']<.60 and z['detail_bandpass']['same_left_A_fixed_scene_control']['pearson_r']>.9,z
rec={'method':'Two real CPU frames from native data, 1152x520, exact same camera/light/orthographic 1.63m horizontal field. Registered local face coordinates width 43–725mm and height 38–474mm minus 25mm of intentionally continuous concrete board joints. Pixel-independent geometry verification in separate native record. Code-space luminance and image band-pass, not physical exposure or a broad quality certification.','measured_sites_per_frame':int(target.sum()),'comparison':z,'limits':'Only compares the preserved original and a single genuinely new neighbor in these two views. A longer A+B+A+B façade or stacked rows still repeat. GPU, actual level geometry, play distances, performance and general art remain untested.'};dst.write_text(json.dumps(rec,indent=2)+'\n');print(z['detail_bandpass'],flush=True)
