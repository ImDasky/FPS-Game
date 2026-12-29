"""Bounded rendered optical ROI (same fixed pixels, exact matched source camera) distinct from physical albedo/source and not native GPU parity."""
from pathlib import Path
import sys,json,numpy as np
from PIL import Image,ImageDraw
r,a=map(Path,sys.argv[1:3]);lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);xyz_matrix=np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.0721750],[.0193339,.1191920,.9503041]]);white=np.array([.95047,1.,1.08883])
def measure(path,poly):
 im=Image.open(path).convert('RGB');msk=Image.new('L',im.size);ImageDraw.Draw(msk).polygon(poly,fill=255);rgb=np.array(im,dtype=np.float64)[np.array(msk)>0]/255.;xyz=lin(rgb)@xyz_matrix.T;f=np.where(xyz/white>(6/29)**3,(xyz/white)**(1/3),(xyz/white)/(3*(6/29)**2)+4/29);L=116*f[:,1]-16;A=500*(f[:,0]-f[:,1]);B=200*(f[:,1]-f[:,2])
 return {'pixel_count':len(rgb),'mean_display_linear_luminance':float(xyz[:,1].mean()),'median_CIELab_chroma':float(np.median(np.sqrt(A*A+B*B))),'mean_Lstar':float(L.mean()),'mean_srgb':rgb.mean(0).tolist()}
rois={
 'actual_curb_top':('03-curb-grazing',[(182,554),(311,554),(291,609),(137,609)]),
 'unchanged_road_control':('03-curb-grazing',[(700,450),(899,450),(899,649),(700,649)]),
 'actual_slab_close':('04-slab-close-grazing',[(100,500),(450,500),(450,649),(100,649)])
}
result={}
for label,(nm,poly) in rois.items():
 result[label]={'same_source_camera':nm,'actual_fixed_pixel_polygon':poly,'R1_original':measure(a/'previews'/(nm+'-R1.jpg'),poly),'R2_dark_rejected':measure(a/'previews'/(nm+'-R2.jpg'),poly),'R21_corrected':measure(r/'previews'/(nm+'-R2.jpg'),poly)}
p=r/'evidence/actual-matched-render-color-roi.json';p.write_text(json.dumps({'method':'Fixed same-camera manually selected actual physically located raster ROIs, encoded Cycles AgX output decoded as display sRGB for optical comparisons. Not material-source radiometry or GPU evidence. Profile source-photo measurement is separate.','results':result},indent=2)+'\n')
for n,v in result.items():print(n,[(k,round(q['median_CIELab_chroma'],3),round(q['mean_display_linear_luminance'],4))for k,q in v.items()if isinstance(q,dict)])
