"""Native render pixel measures for G75; not an aesthetic acceptance classifier."""
from pathlib import Path
from PIL import Image
import json, numpy as np
g75=Path(__file__).resolve().parents[1]/"evidence";g70=g75.parents[1]/"g70"/"evidence"
read=lambda root,n:np.asarray(Image.open(root/n).convert("RGB"),dtype=np.float32)
def region(a,reg):
    l,t,r,b=reg
    return a[t:b,l:r]
def dif(a,b,reg):
    d=np.abs(a-b);m=d.max(axis=2)
    crop=region(m,reg)
    return {"matching_pixel_count_global":int((m==0).sum()),"absolute_mean_rgb_codes_global":round(float(d.mean()),5),
      "global_pixels_over_3_rgb":int((m>3).sum()),"target_pixels_over_3_rgb":int((crop>3).sum()),
      "target_percent_over_3_rgb":round(float((crop>3).mean()*100),4),
      "unmasked_changed_bounds_pixel_ltrb":pixelbox(np.argwhere(m>3))}
def pixelbox(yx):
    if not len(yx):return None
    ymin,xmin=yx.min(axis=0);ymax,xmax=yx.max(axis=0)
    return [int(xmin),int(ymin),int(xmax)+1,int(ymax)+1]
def lum(a):
    return a@np.array([.2126,.7152,.0722],dtype=np.float32)
rois={
 "eye":(308,5,364,330),"reach":(215,10,390,445),"graze":(185,10,405,445),
 "left":(223,20,343,400),"right":(223,20,343,400),"raking":(188,20,359,400)
}
info={"controls":{"eye_stock_g70_to_g75_exact_decoded":False},"finished":{},"clay":{}}
stock_from_g70=read(g70,"eye-finish-stock.png")
for name in ("eye","reach","graze"):
    a=read(g75,f"{name}-finish-stock.png");b=read(g75,f"{name}-finish-nested.png")
    info["finished"][name]={"target_roi_ltrb":rois[name],"current_vs_exact_stock":dif(a,b,rois[name])}
    if name=="eye":
        info["controls"]["eye_stock_g70_to_g75_exact_decoded"]=bool(np.array_equal(stock_from_g70,a))
        info["controls"]["eye_stock_g70_to_g75_decode_comparison"]=dif(stock_from_g70,a,rois[name])
        prev=read(g70,"eye-finish-recessed.png")
        info["finished"][name]["current_vs_G70_pocket_reject"]=dif(prev,b,rois[name])
for name in ("left","right","raking"):
    a=read(g70,f"{name}-clay-stock.png");r=read(g70,f"{name}-clay-recessed.png");b=read(g75,f"{name}-clay-nested.png")
    info["clay"][name]={"target_roi_ltrb":rois[name],"current_vs_exact_stock":dif(a,b,rois[name]),"current_vs_G70_reject":dif(r,b,rois[name])}
    if name=="left":
        # The fixed 20 px former groove band in the unchanged central height.
        reg=(311,276,331,381)
        info["clay"][name]["former_groove_control"]={"xyrb":reg}
        for label,i in (("stock",a),("old_blind_recess",r),("nested_fold",b)):
            p=region(lum(i),reg)
            info["clay"][name]["former_groove_control"][label]={"median_luma":float(np.median(p)),"fraction_under_30":float((p<30).mean())}
(g75/"native-visual-measure.json").write_text(json.dumps(info,indent=2)+"\n")
print(json.dumps(info,indent=2))
