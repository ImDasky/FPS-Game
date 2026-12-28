"""Crop and label actual controlled mesh/shader-equation outputs. Direct escaped-path throughput witness below uses exact held-out geometric rays and displays modeled linear transmission only, not a native GPU scene screenshot."""
from pathlib import Path
import os,sys,json,hashlib
import numpy as np
from PIL import Image, ImageDraw,ImageFont
from scipy.ndimage import map_coordinates
P=Path(__file__).resolve().parents[1];out=P/'proof/equation-frames';raw=P/'proof/work';font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';head='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(s,b=False):return ImageFont.truetype(head if b else font,s)
def lab(im,at,txt,s,b=False,fill='white'):ImageDraw.Draw(im).text(at,txt,font=f(s,b),fill=fill)
def cfill(im,size):
 im=im.copy();im.thumbnail(size,Image.Resampling.LANCZOS);ret=Image.new('RGB',size,(33,37,38));ret.paste(im,((size[0]-im.width)//2,(size[1]-im.height)//2));return ret
class_data={}
for k,coeff in [('AmberHeel',[43,170,430]),('OliveShoulder',[124,65,265])]:
 rr=np.load(raw/(k+'-paths.npz'))['rows'];r=rr[rr[:,1]==26];x=r[:,8].astype(int);y=r[:,9].astype(int);u=r[:,2];v=r[:,3];ndv=r[:,4];old=r[:,5];physical=r[:,6];lut=np.asarray(Image.open(P/f'production/maps/{k}_OpticalPath.png').convert('RGB'),dtype=float)/255;ls=np.stack([map_coordinates(lut[:,:,i],[(1-v)*24-.5,u*24-.5],order=1,mode='nearest',prefilter=False) for i in range(3)],axis=1);data=np.where(ndv<=.51,ls[:,0]+(ls[:,1]-ls[:,0])*np.clip((ndv-.14)/.37,0,1),ls[:,1]+(ls[:,2]-ls[:,1])*np.clip((ndv-.51)/.38,0,1));fix=old*np.exp2(-1.25+data*3.25);bb=[int(x.min()-5),int(y.min()-5),int(x.max()+6),int(y.max()+6)];pix={}
 for name,vals in [('r4',old),('r5',fix),('physical',physical)]:
  rgb=np.exp(-vals[:,None]*np.asarray(coeff)[None,:]*.001);t=np.rint(np.where(rgb<.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)*255).astype('uint8');ims=np.empty((244,360,3),np.uint8);ims[:]=[49,51,53];ims[y,x]=t;pix[name]=Image.fromarray(ims).crop(bb)
 class_data[k]=dict(bbox=bb,pix=pix)
sht=Image.new('RGB',(1128,762),(24,29,32));lab(sht,(20,12),'COMBER  /  BOTTLE GLASS',26,True);lab(sht,(20,51),'Same source mesh and camera  •  CPU shader-equation comparison, not Godot GPU output',17)
for i,(key,label) in enumerate([('r4','R4  /  SINGLE SLAB'),('r5','R5  /  GEOMETRY-DERIVED')]):
 im=Image.open(out/key/'hero-screen-diagnostic.png').convert('RGB');sht.paste(cfill(im,(540,348)),(18+554*i,92));lab(sht,(20+554*i,72),label,15,True)
for i,(name,nice) in enumerate([('AmberHeel','AMBER HEEL'),('OliveShoulder','OLIVE SHOULDER')]):
 bb=class_data[name]['bbox'];scaled=[round(bb[0]*840/360),round(bb[1]*570/244),round(bb[2]*840/360),round(bb[3]*570/244)];lab(sht,(20+i*554,464),nice+'  /  same detail crop',16,True)
 for j,(v,labname) in enumerate([('r4','R4'),('r5','R5')]):
  orig=Image.open(out/v/'hero-screen-diagnostic.png').convert('RGB');crop=orig.crop(scaled);sht.paste(cfill(crop,(260,200)),(20+i*554+j*265,492));lab(sht,(23+i*554+j*265,699),labname,14)
lab(sht,(20,733),'Only absorption changes. Offscreen environment, internal reflections and native appearance are not verified.',15)
sht.save(out/'Comber-actual-mesh-CPU-side-by-side.jpg',quality=88,optimize=True)
proof=Image.new('RGB',(1018,596),(24,29,32));lab(proof,(19,14),'TRANSMISSION ONLY  /  HELD-OUT CAMERA',24,True);lab(proof,(19,51),'Neutral light through the real closed OBJ. No reflections, lighting response, backdrop or native GPU.',15)
for j,tag in enumerate(['R4 single-slab','R5 angular map','Geometric ray reference']):lab(proof,(137+j*287,88),tag,15,True)
for i,(key,tag) in enumerate([('AmberHeel','AMBER'),('OliveShoulder','OLIVE')]):
 lab(proof,(17,180+220*i),tag,14,True)
 for j,v in enumerate(['r4','r5','physical']):
  crop=class_data[key]['pix'][v];width,height=crop.size;ratio=min(274/width,199/height);crop=crop.resize((max(1,int(width*ratio)),max(1,int(height*ratio))),Image.Resampling.NEAREST);reg=Image.new('RGB',(280,202),(49,51,53));reg.paste(crop,((280-crop.width)//2,(202-crop.height)//2));proof.paste(reg,(137+j*287,113+220*i))
lab(proof,(18,565),'Fully trapped and unobserved rays are left gray. The geometry reference follows up to 14 interfaces at IOR 1.51.',14)
proof.save(out/'Comber-transmission-ground-truth.png',optimize=True)
