"""Apply actual native float-LUT readback to unchanged, hash-pinned project frames. Not a Godot screenshot or a live 3D render. Produces registered full frame and phone crops."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];out=r/"previews";out.mkdir(exist_ok=True);folder=r.parents[1]/"O-EXPOSURE-002/previews"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lut=np.array(json.loads((r/"evidence/primary-lut.json").read_text()));rep=json.loads((r/"evidence/primary-native.json").read_text())
assert lut.shape==(512,3) and rep["failures"]==[] and rep["native_RGBAF_sha256"]=="061a3a36bcc30152b175c9ee7beea1a86dd897a3ac53e68c80cb506ccd1e5f6b"
def sample(a):
 c=np.clip(a.astype(np.float64)/255*len(lut)-.5,0,len(lut)-1);lo=np.floor(c).astype(int);hi=np.minimum(lo+1,len(lut)-1);w=c-lo;ids=np.arange(3)[None,None,:]
 return np.rint(255*(lut[lo,ids]*(1-w)+lut[hi,ids]*w)).clip(0,255).astype("uint8")
# Explicitly label this deliberately uniform 25/8/-17 SDR-code wash as a negative control, not another asset.
def wrong(a):return np.clip(a.astype("int16")+np.array([25,8,-17]),0,255).astype("uint8")
def roi(a,b,box):
 x0,y0,x1,y1=box; aa=a[y0:y1,x0:x1].astype("float64");bb=b[y0:y1,x0:x1].astype("float64")
 return {"box_xyxy":list(box),"source_mean":np.round(aa.mean((0,1)),2).tolist(),"candidate_mean":np.round(bb.mean((0,1)),2).tolist(),"mean_candidate_delta":np.round((bb-aa).mean((0,1)),3).tolist()}
def font(sz):
 try:return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",sz)
 except OSError:return ImageFont.load_default()
def dtext(d,p,t,size=15,fill="#e8edee"):d.text(p,t,font=font(size),fill=fill)
native="orig CPU render + Godot 4.8 native LUT readback; not game framebuffer"
summary={"asset":"O-COLOR_GRADE-002 recovery R2","old_r1_source_recovered":False,"actual_inputs":"O-EXPOSURE-002 source plates: real R6 balcony and R3 Rook mug, Blender Cycles CPU via source-plate-inputs.json; the same decoded pixel buffer for all 3 conditions. No camera, art, roughness, modeling or light changes.","native_lut":rep["native_RGBAF_sha256"],"method":native,"sampling":"linear, clamp to texel centres, SDR channel-wise lookup","views":{}}
sheet=Image.new("RGB",(1024,748),"#182127");draw=ImageDraw.Draw(sheet)
dtext(draw,(18,11),"KESTREL HOUSE  /  MIDTONE GRADE STUDY",23);dtext(draw,(18,47),"LEFT: stored baseline   |   RIGHT: actual recovery-R2 grade applied to the identical source frame",15)
for row,((view,key),label) in enumerate(zip([("parapet","7c2710f1c7d59c79ca883a44247ae587cdf07b4afe93ad88615bcf4e0c1a17cd"),("threshold","a673854dd325d64bfe295bce5f49613af46edd33a1995cc3064c530c6c8ac978")],["Civic parapet  /  dark teal glaze and cast masonry","Exterior loggia  /  pale plaster and shaded openings"])):
 p=folder/(view+"-source.webp");assert sha(p)==key;a=np.asarray(Image.open(p).convert("RGB"));assert a.shape==(474,790,3)
 b=sample(a);w=wrong(a);delta=b.astype("int16")-a;wd=w.astype("int16")-a
 def clips(u):return [int(((a!=0)&(u==0)).sum()),int(((a!=255)&(u==255)).sum())]
 def surf(v):return Image.fromarray(v).resize((490,294),Image.Resampling.LANCZOS)
 y=92+row*334;dtext(draw,(18,y-22),label,16);sheet.paste(surf(a),(18,y));sheet.paste(surf(b),(516,y))
 im=Image.fromarray(b);im.save(out/(view+"-grade.webp"),lossless=True,method=6)
 Image.fromarray(w).save(out/(view+"-wrong-wash.webp"),quality=85,method=6)
 summary["views"][view]={"source_sha256":sha(p),"shape":list(a.shape[:2]),"candidate_pixel_sha256":hashlib.sha256(b.tobytes()).hexdigest(),"new_clipped_low_high_channels":clips(b),"wrong_clipped_low_high_channels":clips(w),"absolute_max_delta_codes":int(abs(delta).max()),"source_vs_candidate_mean_delta":np.round(delta.mean((0,1)),3).tolist(),"wrong_wash_mean_delta":np.round(wd.mean((0,1)),3).tolist(),"neutral_input_reference":"deep blacks <=.055 / near white >=.9 protected in native float strip, independent of mixed colors"}
 if view=="parapet":
  summary["views"][view]["localized"]={"teal_glaze_belly":roi(a,b,(404,164,459,240)),"backdrop_fluting":roi(a,b,(526,11,689,54)),"pale_vertical_trim":roi(a,b,(289,17,314,77)),"exposed_concrete":roi(a,b,(94,230,292,285))}
 else:
  summary["views"][view]["localized"]={"shaded_plaster":roi(a,b,(117,164,168,208)),"recessed_dark_opening":roi(a,b,(183,183,253,246)),"sunlit_pier_face":roi(a,b,(388,151,397,232)),"lower_fluted_parapet":roi(a,b,(469,284,554,318))}
dtext(draw,(18,730),"Archived source geometry, Blender CPU plates; color preview uses native LUT data, not a captured Godot game frame.",13)
sheet.save(out/"Kestrel-House-Actual-Recovery-R2.webp",quality=83,method=6)
(r/"evidence/registered-source-study.json").write_text(json.dumps(summary,indent=2)+"\n")
for k,v in summary["views"].items():print(k,v["new_clipped_low_high_channels"],v["wrong_clipped_low_high_channels"],v["absolute_max_delta_codes"],v["source_vs_candidate_mean_delta"])
