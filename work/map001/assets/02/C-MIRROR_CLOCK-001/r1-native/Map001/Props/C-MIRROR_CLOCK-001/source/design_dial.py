"""Original clock-face graphics, drawn as custom paths so there is no font dependency."""
from pathlib import Path
from math import sin,cos,pi
from PIL import Image
import subprocess,io
import numpy as np
from scipy.ndimage import gaussian_filter
area=Path(__file__).resolve().parent.parent
# All curves below were authored specifically for this fictional municipal clock face.
numbers={
 '0':'M2 5 Q2 0 6 0 Q10 0 10 5 L10 13 Q10 18 6 18 Q2 18 2 13 Z',
 '1':'M2.8 3.5 L6.7 0.6 L6.7 17.6 M3.4 17.6 L10 17.6',
 '2':'M2 3.5 Q3.2 -.5 7 0.1 Q11 .3 10.5 4.7 Q10.1 7.4 7.1 10.5 L1.8 17.7 L10.8 17.7',
 '3':'M2 1.4 Q6 -1.2 9 1.1 Q12 4 9.2 7.1 L6.1 8.4 Q11.4 8.2 11 13.2 Q10.9 19.5 2 17',
 '4':'M8.4 18 L8.4 1 L1.2 12.5 L11.8 12.5',
 '5':'M10.5 .5 L2.8 .5 L2.2 8.1 Q10.7 5.9 10.6 12.8 Q10.3 19.8 1.7 16.8',
 '6':'M9.9 .9 Q4 -1.3 2.4 7.4 Q.6 18 6.3 18 Q11 18 10.8 12.5 Q10.7 6.4 2.7 9.2',
 '7':'M.9 .7 L11.2 .7 L4.1 17.8',
 '8':'M6 .2 C11 .2 11.6 7.2 6.1 8.6 C-1 9.9 1 18 6.2 18 C12 18 13.1 10.4 6 8.6 C.5 7.1 .4 .2 6 .2',
 '9':'M2.6 17.2 Q7.9 19.4 10 11.2 Q12.2 1 6.2 .3 Q1.1 .1 1.2 5.6 Q1.4 11.4 9.8 8.8'}
letters={
 'R':'M0 10V0H3.4Q6.5 0 6.4 2.6Q6.3 5.2 3.1 5.2H0M3.1 5.2L6.4 10','I':'M1 0H5M3 0V10M1 10H5','L':'M0 0V10H6','S':'M6 .9Q0 -1.2 .2 2.6Q.1 4.3 3.1 5.2Q7 6.1 6 8.6Q4.7 11.3 0 9.2','T':'M0 0H7M3.5 0V10','M':'M0 10V0L3.7 6.5L7.4 0V10','E':'M6 0H0V10H6M0 5H5','P':'M0 10V0H3.4Q6.5 0 6.4 2.9Q6.3 5.8 3.1 5.8H0','Q':'M3.4 0Q0 0 0 5Q0 10 3.6 10.1Q7 10 7 5Q7 0 3.4 0ZM4.5 7.5L8 11','U':'M0 0V6.2Q0 10 3.3 10Q7 10 7 6.2V0','A':'M0 10L3.5 0L7 10M1.3 6.4H5.6','C':'M6.5 1Q.2 -2.1 .1 5Q.2 12.2 6.5 9','Z':'M0 0H7L0 10H7','W':'M0 0L1 10L4 5L7 10L8 0','O':'M3.4 0Q0 0 0 5Q0 10 3.5 10Q7 10 7 5Q7 0 3.4 0Z','K':'M0 0V10M6.5 0L.4 6.1M2.8 4L7 10'}
def draw(bg,ink,sub):
 a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024"><path d="M0 0H1024V1024H0Z" fill="{bg}"/>']
 # Restrained single outer calibration line plus sixty minute indices.
 a += [f'<circle cx="512" cy="512" r="463" fill="none" stroke="{sub}" stroke-width="1.6"/>']
 for i in range(60):
  major=i%5==0
  width=8.1 if major else 3.0; depth=36 if major else 16
  a.append(f'<rect x="{512-width/2}" y="55" width="{width}" height="{depth}" rx=".8" transform="rotate({6*i} 512 512)" fill="{ink}"/>')
 for i in range(1,13):
  t=2*pi*i/12; x=512+sin(t)*356;y=512-cos(t)*356;num=str(i);s=3.24
  start=x-((len(num)-1)*14+12)*s/2
  for j,ch in enumerate(num):
   a.append(f'<path d="{numbers[ch]}" transform="translate({start+j*14*s:.3f} {y-9*s:.3f}) scale({s})" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
 def word(word,y,scale,w,color):
  start=512-(len(word)-1)*10*scale/2-3*scale
  for i,ch in enumerate(word):
   a.append(f'<path d="{letters[ch]}" transform="translate({start+i*10*scale:.3f} {y}) scale({scale})" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
 word('RILL',324,2.05,1.22,ink)
 a+= [f'<path d="M471 358H553" stroke="{sub}" stroke-width="1.6"/>']
 word('QUARTZ',669,1.13,.94,sub)
 return ''.join(a)+'</svg>'
color=draw('#e2dfcc','#252b29','#606559')
rough=draw('#c3c3c3','#939393','#a6a6a6')
(area/'dial_color.svg').write_text(color)
(area/'dial_roughness.svg').write_text(rough)
# The minute marks are printed; a 9-micron ink film is far below chip-scale.
# Gentle low-amplitude edge normals encode only the registered ink relief, not random texture.
mask=draw('#000000','#ffffff','#ffffff')
m=np.asarray(Image.open(io.BytesIO(subprocess.run(['inkscape','--pipe','--export-type=png','--export-filename=-'],input=mask.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout)).convert('L'),dtype=np.float32)/255
hm=gaussian_filter(m,.6)*.000009
gy,gx=np.gradient(hm,.29/1024)
n=np.stack([-gx,gy,np.ones_like(gx)],axis=-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray(np.round(127.5*(n+1)).astype(np.uint8)).save(area/'dial_ink_normal.png',optimize=True)
