"""Original Rowan floor design. Sixteen 0.5m areas, each using a registered, distinct quadrant-band of the real
Poly Haven Rectangular Parquet photograph. Rotate the entire field of each alternately to create English basket tiles,
with two lengths of real finger parquet per panel. No repeated sample rectangle inside one finished bay.
Fingers are newly cut, metrically bounded original geometry; their boundaries are scored against the actual registered
diffuse/roughness/height, not asserted to be an exact survey of each plank at the real-world source location."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json,sys,hashlib,math
stock,out,overlay,receipt=map(Path,sys.argv[1:5]);S=json.loads((stock/'scan-provenance.json').read_text());src={}
for ch in S['files']:
 f=stock/ch['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==ch['sha256'];src[ch['channel']]=np.asarray(Image.open(f))
D=src['Diffuse'].astype('f');L=D@[.2126,.7152,.0722];H=src['Displacement'].astype('f');rough=src['arm'][:,:,1].astype('f');n=2048
assert D.shape==(n,n,3) and H.shape==(n,n);Y=np.arange(n)
# The real horizontal dividing ends are supported by repeated dark-to-light + high-to-low across the row,
# not arbitrary cuts at multiples of 256. Use the scan's observed bands, with a small signed-window registration.
yc=np.median(np.abs(np.roll(L,3,axis=0)-np.roll(L,-3,axis=0)),axis=1)
hs=np.median(abs(np.roll(H,3,axis=0)-np.roll(H,-3,axis=0)),axis=1)
ys=[]
for center in (116,370,624,878,1132,1386,1640,1916):
 window=np.arange(center-8,center+9);support=yc[window]/np.median(yc)+.55*hs[window]/np.median(hs);ys.append(int(window[np.argmax(support)]))
ys.append(ys[0]+n)
# Shutters, metal or other unrelated donors not allowed: true varnished wood R/M/AO/colour/GL normal share these UVs.
def bilinear(arr,x,y):
 r=float(y)%n;c=float(x)%n;i=int(r);j=int(c);P=arr[np.ix_([i,(i+1)%n],[j,(j+1)%n])].astype('f8')
 return (1-r+i)*((1-c+j)*P[0,0]+(c-j)*P[0,1])+(r-i)*((1-c+j)*P[1,0]+(c-j)*P[1,1])
score=[]
for row in range(8):
 sy=np.arange(ys[row]+14,ys[row+1]-14,3)%n
 # Average separated bands before comparing so ordinary single-pixel grain flecks cannot form an entire split.
 scores=np.zeros(n);cols=np.arange(n)
 def delta(im):
  lane=im[sy];left=sum(np.roll(lane,k,axis=1) for k in (3,4,5,6))*.25;right=sum(np.roll(lane,-k,axis=1) for k in (3,4,5,6))*.25
  dx=left-right;dir_cons=np.abs(np.mean(np.sign(dx),axis=0));return abs(np.median(dx,axis=0))*(.28+.72*dir_cons)
 for a,w in ((L,1.5),(H,.65),(rough,.38)):
  s=delta(a);scores+=w*np.clip(s/max(.01,np.percentile(s,83)),0,3)
 score.append(scores)
overlayim=Image.fromarray(D.astype('uint8'));draw=ImageDraw.Draw(overlayim);recs=[];coverage=0;assert len(set(ys))==9
for rz in range(4):
 for cx in range(4):
  panel=rz*4+cx
  # Authentic original quadrants mapped once, alternating 90 degrees (an authored floor, no repeated scan square).
  source_c=cx;source_r=rz;rot=(cx+rz)%2
  for rr in range(2):
   row=source_r*2+rr;lft=512*source_c;right=lft+512;sb=score[row]
   # Builders cut a range of narrow timber widths. Fit actual high-consistency scan changes while preventing
   # arbitrary wafer cuts. Face joints not detectable from photos alone are new bounded manufacturing cuts.
   valley=np.full(513,-1e30);prev=np.full(513,-1);valley[0]=0
   for x in range(20,513):
    lo=max(0,x-75);hi=x-20;js=np.arange(lo,hi+1);w=x-js
    gain=np.clip((sb[(lft+x)%n]-.85),-1.5,3.9) if x<512 else 0.0
    # Approx. 45mm real timber fingers; actual tone/relief differences determine individual locations.
    opts=valley[js]+gain-1.10-((w-46.)/26.)**2;best=int(np.argmax(opts));valley[x]=opts[best];prev[x]=js[best]
   q=[512]
   while q[-1]>0:q.append(int(prev[q[-1]]))
   bounds=sorted(q);assert bounds[0]==0 and all(20<=b-a<=75 for a,b in zip(bounds,bounds[1:]))
   y0,y1=ys[row],ys[row+1];p0=.5*(ys[row]-ys[2*rz])/(ys[2*rz+2]-ys[2*rz]);p1=.5*(ys[row+1]-ys[2*rz])/(ys[2*rz+2]-ys[2*rz])
   for xi,(a,b) in enumerate(zip(bounds,bounds[1:])):
    sx=lft+a;ex=lft+b;sz=y0;ez=y1
    local_box=[a/1024.,b/1024.,p0,p1];u=[sx/n,ex/n,sz/n,ez/n]
    # True per-finger face relief (9 by 5) sampling the signed project-approved original, relative to the cured
    # timber face. At most ±.48 mm; not a noisy floating slab. Each cut has one real topography and 1:1 channels.
    yy=np.linspace(sz+.65,ez-.65,9);xx=np.linspace(sx+.5,ex-.5,5);values=np.array([[bilinear(H,x,y) for x in xx] for y in yy]);base=np.median(values)
    crown=np.clip((values-base)*.00000022,-.00048,.00048);local_level=float(np.clip((base-52840)*.000000145,-.00031,.00031))
    h=(crown+local_level)*1000
    recs.append({'id':f'R{panel:02d}-{rr}-{xi:02d}','panel':panel,'square_xz_mm':[cx*500,rz*500],'clockwise_quarter_turn':rot,'sawn_bounds_mm':[round(v*1000,5) for v in local_box],'scanned_box_px':[sx,ex,sz,ez],'surface_heights_mm':[[round(float(v),4) for v in line] for line in h]})
    coverage+=(ex-sx)*(ez-sz)
    for o in (0,-n):
     yr,yb=sz+o,ez+o
     if yb>=0 and yr<n:draw.rectangle((sx,yr,ex-1,yb-1),outline=(220,162,85),width=1)
for y in ys[:-1]:draw.line((0,y,n,y),fill=(25,195,194),width=3)
for x in (0,512,1024,1536):draw.line((x,0,x,n),fill=(25,195,194),width=3)
assert coverage==n*n
obj={'asset_id':'A-FLOOR-001','revision':'Rowan R1 original','license':'Original mesh and field composition; CC0 Poly Haven Rectangular Parquet PBR maps, licensed authored source in stock/scan-provenance.json','native_extent_m':[2.0,2.0],'datum_y_m':0.0,'source_extent_mm':[2250,2250],'design':'16 distinct 0.5m parquet panels; alternating grain field; two rows of distinctly cut timber fingers per panel, no repeated pixel area inside the bay','height_grid_columns_rows':[5,9],'photo_rows_px':ys,'signed_finish_sample_scale_mm_per_height_level':.00022,'staves':recs}
out.write_text(json.dumps(obj,separators=(',',':'))+'\n');overlayim.thumbnail((1200,1200));overlayim.save(overlay,quality=91,method=6)
allh=np.array([r['surface_heights_mm'] for r in recs]);ws=[r['sawn_bounds_mm'][1]-r['sawn_bounds_mm'][0] for r in recs]
rr={'asset':'A-FLOOR-001 Rowan, first forming stage','separate_source_only':True,'measured_original_scan_rows_px':ys,'total_photo_pixel_area':coverage,'actual_source_pixel_count':n*n,'double_counted_area':0,'unique_2D_receivers':16,'unique_sawn_staves':len(recs),'selected_field_width_mm':list(map(float,np.percentile(ws,[0,10,50,90,100]))),'generated_scanned_face_height_mm_P0_1_50_99_100':np.percentile(allh,[0,1,50,99,100]).tolist(),'native_shader_or_collision_or_visual_proof':False,'wood_092_not_used_reason':'Existing furniture stock repeats a narrow honey-brown wood field and is not a floor-level full set of independent board figures; original registered floor stock reused instead of faking board variation with random offsets/noise.'}
receipt.write_text(json.dumps(rr,indent=2)+'\n');print(len(recs),'physical sawn staves planned; all',coverage,'source px accounted exactly once; bounds',rr['selected_field_width_mm'],rr['generated_scanned_face_height_mm_P0_1_50_99_100'])
