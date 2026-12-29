"""Mellor R2 purely cosmetic same-ID visual refinement.
Sculptural overlay and cutout shapes are hand-authored fictional color art, not a physical process or destructive system.
Preserves R1 placement and actual original receiver."""
from pathlib import Path
import json,hashlib,re,copy
r=Path(__file__).resolve().parents[1];old=r.parent/'r1'
a=json.loads((old/'source/registration.json').read_text());F=copy.deepcopy(a['fields'])
for f,w in zip(F,[.78,.70,.67,.78,.62,.65,.58,.52,.51]):
 f['weight']=w;f['role']='broad-shape';f['sign']=1.
# The accent shapes are connected slender brush-like ribbons, not physical fragments or particle trajectories.
# The pockets remove some apparent color/alpha in the composite art, never model real material.
extra=[
 ('low-lace-left',[-.075,.104,.028],[-.23,.122,.115],[.055,.035,.045],[.147,.052,.087],.21,.87,1.),
 ('low-curl-right',[.09,.10,.025],[.24,.145,.179],[.048,.037,.046],[.12,.057,.072],.68,.90,1.),
 ('fold-crest-left',[-.064,.20,.021],[-.145,.455,.083],[.044,.053,.044],[.099,.094,.067],.37,.99,1.),
 ('fine-curl-right',[.08,.175,-.02],[.31,.305,-.03],[.05,.055,.042],[.091,.096,.074],.87,.84,1.),
 ('front-overlap',[.03,.13,.04],[.025,.235,.265],[.050,.042,.041],[.095,.078,.077],.46,.91,1.),
 ('low-inner-color-pocket',[.035,.117,.005],[.09,.169,.106],[.035,.028,.030],[.108,.052,.115],.35,1.32,-1.),
 ('mid-inner-color-channel',[-.055,.165,.014],[-.035,.32,.055],[.041,.053,.038],[.084,.147,.093],.62,1.24,-1.),
 ('rear-inner-color-fold',[.075,.18,-.03],[.175,.31,-.125],[.036,.05,.035],[.094,.102,.073],.80,1.12,-1.),
 ('upper-inner-color-pocket',[-.023,.18,.031],[-.120,.40,.10],[.032,.036,.035],[.073,.055,.066],.11,1.13,-1.)
]
for n,p0,p1,r0,r1,s,w,sign in extra:F.append({'id':n,'start':p0,'end':p1,'r0':r0,'r1':r1,'seed':s,'weight':w,'sign':sign,'role':'connected-accent'if sign>0 else 'art-negative-pocket'})
a['revision']='R2';a['fields']=F;a['visual_strength']=2.75;a['opacity_cap']=.42;a['low_art_linear_rgb']=[.315,.272,.222];a['pale_art_linear_rgb']=[.405,.363,.310]
a['scope']='Same-ID purely cosmetic hand-shaped transient decorative cloud, art refinement only. No actual destruction, cause, weapon, ignition, physical particle/aerosol/combustion simulation, light, damage, collision, audio or gameplay. Real receiver/gameplay untouched. Added deliberately sculpted connected accents, subtractive color coverage pockets and soft opacity compression; not physical density.'
a['r1_comparison']={'same_source_receiver':True,'same_actual_proxy':True,'same_artist_pose_for_comparison':.625,'broad_shapes':9,'connected_accents':5,'art_negative_pockets':4,'no_new_asset_count':True}
(r/'source/registration.json').write_text(json.dumps(a,indent=2)+'\n')
s=(old/'production/mellor_decorative_cloud.gdshader').read_text()
fmt=lambda vals:','.join(f'{v:.6f}'for v in vals)
n=len(F);arr=lambda key:','.join('vec3('+fmt(f[key])+')'for f in F);scalar=lambda key:','.join(f"{f[key]:.6f}"for f in F)
for key,v in [('P0','start'),('P1','end'),('R0','r0'),('R1','r1')]:
 s=re.sub(r'const vec3 '+key+r'\[9\]=vec3\[9\]\([^;]+;',f'const vec3 {key}[{n}]=vec3[{n}]({arr(v)});',s)
for key,v in [('S','seed'),('W','weight')]:
 s=re.sub(r'const float '+key+r'\[9\]=float\[9\]\([^;]+;',f'const float {key}[{n}]=float[{n}]({scalar(v)});',s)
s=s.replace('uniform vec3 low_tone=vec3(.36,.305,.244);','uniform vec3 low_tone=vec3(.315,.272,.222);').replace('uniform vec3 pale_tone=vec3(.435,.393,.334);','uniform vec3 pale_tone=vec3(.405,.363,.310);').replace('uniform float opacity_cap=.45;','uniform float opacity_cap=.42;')
s=s.replace('void vertex(){',f'const float SIGN[{n}]=float[{n}]({scalar("sign")});\nvoid vertex(){{',1)
cut=s.index(' float t=clamp(art_pose')
s=s[:cut]+f''' // Nonphysical color-art sculpting: broad connected art, narrower feather accents and subtractive coverage pockets.
 float t=clamp(art_pose,0.,1.);float positive=0.;float pocket=0.;float tint=0.;
 for(int i=0;i<{n};i++){{float a=lobe(o,d,end,i,t);if(SIGN[i]>0.){{positive+=a;tint+=a*clamp(P1[i].y/.50,0.,1.);}}else{{pocket+=a;}}}}
 float mass=max(0.,positive-pocket);
 // Soft compression rather than flat hard cap: retain internal variations of the artistic shape.
 float alpha=opacity_cap*(1.-exp(-visual_strength*mass/max(opacity_cap,.00001)));
 alpha*=1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world));
 if(alpha<.00001)discard;ALBEDO=mix(low_tone,pale_tone,clamp(tint/max(positive,.000001),0.,1.));ALPHA=alpha;
}}
'''
assert f'P0[{n}]'in s and f'SIGN[{n}]'in s and f'i<{n}'in s
(r/'production/mellor_decorative_cloud_r2.gdshader').write_text(s)
g=(old/'production/Mellor.gd').read_text().replace('var opacity_cap:float=.45','var opacity_cap:float=.42')
(r/'production/MellorR2.gd').write_text(g)
t=(old/'production/PF_URB_MellorDecorativeSidewalkCloud_001.tscn').read_text().replace('Mellor.gd','MellorR2.gd').replace('mellor_decorative_cloud.gdshader','mellor_decorative_cloud_r2.gdshader').replace('MellorDecorativeSidewalkCloud001','MellorDecorativeSidewalkCloud001R2').replace('Vector3(0.36,0.305,0.244)','Vector3(0.315,0.272,0.222)').replace('Vector3(0.435,0.393,0.334)','Vector3(0.405,0.363,0.310)')
(r/'production/PF_URB_MellorDecorativeSidewalkCloud_001_R2.tscn').write_text(t)
