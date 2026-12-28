"""Registered exact original vs optimized Far visible pixels on the whole bench, at real scales. Reuses earlier source-raster utility: project_pads.py BASE_FULL_R11_MESHES OUTPUT_DIR OPTIMIZED_FULL_R12_MESHES PATH_TO_PREVIOUS_MEASURE_LOD. Reads no artistic masks or post-retouch."""
import sys
from pathlib import Path
pr=Path(sys.argv[4]);priorfile=__file__;__file__=str(pr);exec(pr.read_text().split('rows=[];plates=[]')[0]);__file__=priorfile
# G Far from candidate (B), load the old exact Far file registration from A again for control.
def rawset(dd):
 part=[];tri=[];role=[]
 for j,rr in enumerate(R,1):
  q=[];ff=[]
  for l in (dd/f'SM_Nerlow_{rr}_Far.obj').read_bytes().splitlines():
   if l.startswith(b'v '):q.append([float(i)for i in l.split()[1:4]])
   if l.startswith(b'f '):ff.append([int(v.split(b'/')[0])-1 for v in l.split()[1:]])
  k=sum(len(i)for i in part);part.append(np.array(q));tri.append(np.array(ff,dtype='int32')+k);role.append(np.full(len(ff),j,dtype='uint8'))
 return [np.ascontiguousarray(np.concatenate(v))for v in [part,tri,role]]
G['Prior']=rawset(A);assert [len(G[k][1])for k in ['Near','Far','Prior']]==[41160,5240,7112];stats=[];plate=None
for rr in [5.,10.,20.,33.]:
 for j in range(12):
  yaw=math.radians(j*30+7)
  for y in [.24,.85,1.63]:
   a,aw=project('Prior',yaw,y,rr);b,bw=project('Far',yaw,y,rr);occupied=(a!=0)|(b!=0);phys=np.count_nonzero((a!=0)^(b!=0))/S**2;diff=a!=b;rolechanges=float(diff.sum()/S**2);assert not np.any(diff&(a!=5)&(b!=5)), 'Only rubber is allowed to vary';st={'range_m':rr,'azimuth_deg':round(math.degrees(yaw)),'eye_height_m':y,'changed_material_coverage_px':rolechanges,'changed_silhouette_area_px':phys,'prior_visible_pad_px':float((a==5).sum()/S**2),'candidate_visible_pad_px':float((b==5).sum()/S**2),'unchanged_fraction':float(1-diff.sum()/occupied.sum())};stats.append(st)
   if rr==5. and (plate is None or rolechanges>plate[0]):plate=(rolechanges,st.copy(),a.copy(),b.copy())
worst,who,a,b=plate;label_font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18);shown=[]
for m,tt in [(a,'Prior 7,112'),(b,'Candidate 5,240')]:
 c=cols[m].copy();c[m==5]=[224,118,194];im=Image.fromarray(c).resize((W*2,H*2),Image.Resampling.LANCZOS);shown.append((im,tt))
c=cols[a].copy();c[a!=b]=[255,222,29];shown.append((Image.fromarray(c).resize((W*2,H*2),Image.Resampling.LANCZOS),'Changed subpixel coverage (yellow)'))
x=Image.new('RGB',(W*2,H*2*3+108),(26,29,35));draw=ImageDraw.Draw(x)
for j,(im,tt)in enumerate(shown):
 y=j*(36+H*2);x.paste(im,(0,y));draw.text((16,y+H*2),tt,font=label_font,fill='white')
x.save(P/'actual-registered-far-geometry.png');r={'scope':'Single revised Far submesh, full bench, occlusion-aware. Not native GPU frame-time evidence and not an art-score pass. Certain low-angle pixels actually see the 36 pads; they are retained.', 'reference':{'control_triangles':7112,'candidate_triangles':5240,'far_mesh_reduction_pct':100*(7112-5240)/7112,'rubber_triangles':[2304,432],'native_first_handoff_m':5.,'camera':'61deg vertical, 1080 high, 3x subpixel inverse-depth; 144 views, 4 distances, 12 bearings, 3 eye positions each, padded crop verified.'},'views':len(stats),'largest_semantic_changed_px':max(x['changed_material_coverage_px']for x in stats),'largest_occupied_changed_px':max(x['changed_silhouette_area_px']for x in stats),'minimum_pixel_identity':min(x['unchanged_fraction']for x in stats),'worst_5m':who,'rows':stats};(P/'actual-role-difference.json').write_text(json.dumps(r,indent=2)+'\n');print(r['views'],r['largest_semantic_changed_px'],r['largest_occupied_changed_px'],r['minimum_pixel_identity'],who)
