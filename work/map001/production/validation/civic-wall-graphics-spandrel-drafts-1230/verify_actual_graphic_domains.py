"""Independent registered source UV domain/actual imported distinct alpha metrics; not optics."""
from pathlib import Path
import json,sys
native=json.loads(Path(sys.argv[1]).read_text())
period=2.1023159;rows=[188,480,771,1059,1359,1646,1944]
domains=[]
for slot,cx,cy,sx,sy,dims in [('L-ORIGINAL_GRAFFITI-002',.42,1209,.40,.20,(560,280)),('L-ORIGINAL_POSTER-002',.68,625.5,.16,.24,(512,768))]:
 clearance=min(abs(cy-y) for y in rows)*period/2048-sy/2
 bounds=[cx-sx/(2*period),cy/2048-sy/(2*period),cx+sx/(2*period),cy/2048+sy/(2*period)]
 actual=next(x['observed'] for x in native['checks'] if x['check'].startswith(slot+' actual different alpha geometry'))
 geo=x=actual['alpha_difference_pixels']
 domains.append({'slot':slot,'actual_joint_margin_m':clearance,'uv_domain_bounds':bounds,'exact_aspect':abs(sx/sy-dims[0]/dims[1])<1e-12,'actual_distinct_alpha_pixel_changes':geo,'actual_opaque_alpha_iou_vs_prior':actual['opaque_intersection_over_union']})
checks={}
for x in domains:
 checks[x['slot']+' horizontal joint margin >=25mm']=x['actual_joint_margin_m']>=.025
 checks[x['slot']+' metric source aspect/domain valid']=x['exact_aspect'] and min(x['uv_domain_bounds'])>=0 and max(x['uv_domain_bounds'])<=1
 checks[x['slot']+' actual imported alpha geometry differs substantially vs previous separate artwork']=x['actual_distinct_alpha_pixel_changes']>1000 and x['actual_opaque_alpha_iou_vs_prior']<1
checks={k:bool(v) for k,v in checks.items()}
out={'scope':'Registered horizontal joint/domain math + actual native importer alpha comparison, no GPU/optical or vertical rib claim','source_joint_rows_px':rows,'source_period_m':period,'domains':domains,'checks':checks,'pass_count':sum(checks.values()),'count':len(checks)}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n');print(out)
