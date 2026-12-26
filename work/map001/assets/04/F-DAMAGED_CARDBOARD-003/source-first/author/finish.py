"""Mallow paneled crate. Original two-pear ink and handling glyphs, on matching true CC0 Kraft stock at physical scale."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
import numpy as np,hashlib,json
P=Path(__file__).resolve().parents[1];C=P/'author/captured';out=P/'production/maps';out.mkdir(exist_ok=True)
W,H=1024,640;Y,X=np.mgrid[:H,:W];u=(X+.5)/W;v=1-(Y+.5)/H
# Coordinates correspond to the exported UVs; applying the reverse blank does not reuse Harrow's old quadrant or graphics.
wx=(u-.025)/.943*.414-.207;ss=((1-v)-.028)/.895*.231-.001
def physical_pixel(x,t):
 x=(x+.207)*.943/.414+.025;t=.028+.895*(t+.001)/.231;return (int(x*W*3),int(t*H*3))
M=Image.new('L',(W*3,H*3),0);dr=ImageDraw.Draw(M)
def inkpoly(pts,fil=255):dr.polygon([physical_pixel(x/1000,t/1000) for x,t in pts],fill=fil)
def arc(a,b,c,d,n=20):
 t=np.linspace(0,1,n)[:,None];return((1-t)**3*np.array(a)+3*t*(1-t)**2*np.array(b)+3*t*t*(1-t)*np.array(c)+t**3*np.array(d)).tolist()
# An original produce-house two-pear stamp; one hollow fruit curls around a solid one.
pear=arc((-115,59),(-115,51),(-122,45),(-124,51))+arc((-124,51),(-127,62),(-149,72),(-144,87))+arc((-144,87),(-141,100),(-111,102),(-103,86))+arc((-103,86),(-99,75),(-114,69),(-115,59));inkpoly(pear)
inner=arc((-121,61),(-121,66),(-137,73),(-138,82))+arc((-138,82),(-137,92),(-117,93),(-111,84))+arc((-111,84),(-108,77),(-118,74),(-121,61));inkpoly(inner,0)
inkpoly(arc((-121,53),(-125,43),(-126,39),(-123,34))+[(-120,35)]+arc((-120,35),(-122,39),(-122,46),(-118,49)))
inkpoly(arc((-121,44),(-120,35),(-107,30),(-99,34))+arc((-99,34),(-105,43),(-115,47),(-121,44)))
pear2=arc((-93,79),(-99,77),(-102,72),(-106,73))+arc((-106,73),(-110,75),(-111,81),(-113,86))+arc((-113,86),(-118,95),(-112,104),(-102,105))+arc((-102,105),(-88,107),(-81,98),(-87,88))+arc((-87,88),(-89,84),(-92,83),(-93,79));inkpoly(pear2)
inkpoly([(-104,73),(-108,65),(-107,62),(-104,62),(-100,71)])
# Three original narrow handling tally bars and a broken batch bracket, offset well below the handhold.
for x,t,h in [(105,50,14),(111,50,21),(117,50,17)]:inkpoly([(x,t),(x+2,t),(x+2,t+h),(x,t+h)],210)
inkpoly([(102,46),(102,44),(122,44),(122,49),(120,49),(120,46)],205)
inkmask=np.asarray(M.resize((W,H),Image.Resampling.LANCZOS),dtype=np.float64)/255
def getch(tag,ch,px,py,which):
 arr=np.asarray(Image.open(C/f'{tag}_{ch}.png'),dtype=np.float32)
 h,w=arr.shape[:2];rx=.5-.5*np.cos(0.*px) # overwritten, keep derivative sign for tangent normal
 ii=px/which[0];jj=py/which[1];rx=1-abs((ii%2)-1);ry=1-abs((jj%2)-1)
 ix=rx*(w-1);iy=ry*(h-1);f=lambda a:map_coordinates(a,[iy,ix],order=1,mode='nearest',prefilter=False)
 return (f(arr)if arr.ndim==2 else np.stack([f(arr[:,:,i])for i in range(3)],axis=2)),np.where(ii%2<1,1,-1),np.where(jj%2<1,1,-1)
def save(fn,a):Image.fromarray(np.uint8(np.clip(a,0,255)+.5)).save(out/(fn+'.png'),compress_level=7)
for role,tag,dims in [('Face','KraftOuter',(.3076171875,.205078125)),('Reverse','KraftInside',(.194091796875,.14794921875))]:
 # Both principal captures run in the liner machine direction. A material-matching mirrored seam occurs off the printed fruit.
 px=wx+(.228 if role=='Face' else .116);py=ss+.007;col,fx,fy=getch(tag,'Color',px,py,dims);rough,_,_=getch(tag,'Rough',px,py,dims);ao,_,_=getch(tag,'AO',px,py,dims);nor,_,_=getch(tag,'NormalGL',px,py,dims);n=nor/127.5-1;n[:,:,0]*=fx;n[:,:,1]*=-fy;n/=np.maximum(np.linalg.norm(n,axis=2)[:,:,None],.0001)
 if role=='Face':
  lum=col@np.array([.21,.72,.07]);dry=np.clip((lum-gaussian_filter(lum,2))*.018,0,.27);k=inkmask*(.87-dry);ink=np.array([53.,67.,57.])[None,None,:]+.09*(lum-140)[:,:,None];col=col*(1-k[:,:,None])+ink*k[:,:,None];rough=np.clip(rough-12*k,0,255)
 # Runtime 1024 colour face and 512x320 non-color / spare reflective-metal channel exactly 0.
 save(role+'_Color',col);n=np.stack([np.asarray(Image.fromarray(n[:,:,i].astype(np.float32)).resize((512,320),Image.Resampling.LANCZOS))for i in range(3)],axis=2);n/=np.maximum(np.linalg.norm(n,axis=2)[:,:,None],.0001);save(role+'_Normal',(n+1)*127.5)
 ch=lambda a:np.asarray(Image.fromarray(np.float32(a)).resize((512,320),Image.Resampling.LANCZOS));save(role+'_ORM',np.stack((ch(ao),ch(rough),np.zeros((320,512))),axis=2))
(P/'proof/finish-source.json').write_text(json.dumps({'supplier':'ambientCG Cardboard Set 001, CC0 surface photogrammetry; raw source and crops inherited from exact F-DAMAGED_CARDBOARD-002 R4. New graphic and panel registration are original. No old carton stamp reused.','original_new_ink_pixels':int((inkmask>.1).sum()),'runtime':['1024x640 FaceColor + ReverseColor','512x320 Face and Reverse normal and packed AO/roughness/metallic'],'scan_size_mm':[1500,1500],'material':'Dry brown corrugated packaging; narrower inner fiber grain is from a different actual stock piece. Source film topology and dark core always derive from delivered mesh.'},indent=2)+'\n')
