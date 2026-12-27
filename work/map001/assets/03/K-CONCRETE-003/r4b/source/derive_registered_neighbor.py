"""Build an independent second cement face; extend a preserved R3 panel rather than replacing it.
Uses the exact R3 algorithms as named code dependencies and supplies only audited regional/physical differences.
A remains untouched. Reserve its exact boundary pixels and heights so actual mixed adjacent LODs can be tested."""
from pathlib import Path
import json,sys,hashlib
root=Path(__file__).resolve().parents[1];r3=Path(sys.argv[1]).resolve();basis=Path(sys.argv[2]).resolve();wood=Path(sys.argv[3]).resolve()
base=r3/'source/derive_cast_skin.py';assert hashlib.sha256(base.read_bytes()).hexdigest()=='721f3f68621ec5ed398c80030bb2ac7d23751f70b37759d59de936601fddba86';s=base.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
replace("pin=json.loads((ev/'registered-paste-4k-inputs.json').read_text())","pin=json.loads((preserved/'evidence/registered-paste-4k-inputs.json').read_text())")
replace("f=root/'provider'/v['name']","f=preserved/'provider'/v['name']")
replace("cuts=[(24.,182.,62.,849.,False),(237.,405.,104.,938.,True),(461.,648.,39.,831.,False),(720.,928.,122.,956.,True)]",
"""# Four different physically registered negative-fibre regions/directions; some source chart overlap is possible, not four distinct timber scans.
cuts=[(111.,277.,123.,943.,True),(536.,689.,201.,883.,False),(808.,985.,114.,897.,True),(332.,504.,88.,881.,False)]""")
replace("fnew=-np.clip(short/.052,-1.35,1.35)*(.205 if i in [0,2] else .060)","""# Keep a weaker high-frequency signature; the strong evenly combed upper rows in A were a specific independent-review concern.
 fnew=-np.clip(short/.052,-1.35,1.35)*[.093,.053,.113,.074][i]
 wide=gaussian_filter(ww0,sigma=(.65/mm,.80/mm),mode=('reflect','wrap'))-gaussian_filter(ww0,sigma=(7.7/mm,13.2/mm),mode=('reflect','wrap'))
 long_negative=-np.clip(wide/.072,-1.15,1.15)*[.234,.158,.207,.153][i]""")
replace("fibre[ix]=fnew*mask[:,None]","fibre[ix]=(long_negative+fnew)*mask[:,None]")
replace("ellipse(184,121,42,7.5,-.025)","ellipse(615,120.3,37,6.7,.041)")
replace("ellipse(493,361.7,31,5.2,.08)","ellipse(279,362.2,25,6.5,-.065)")
replace("tapers=[[(137,18,44,.88),(603,41,19,.70)],[(184,46,28,.985),(394,16,28,.64),(699,27,11,.76)],[(89,17,12,.69),(572,30,42,.92)],[(493,30,36,.99),(312,18,24,.72),(729,11,21,.69)]]","""tapers=[[(297,31,24,.91),(682,24,47,.77)],[(615,59,40,.99),(111,19,22,.80),(401,44,13,.70)],[(193,39,17,.84),(493,24,47,.97)],[(279,31,44,.99),(84,13,30,.77),(633,21,17,.89)]]""")
replace("fbase=resold('fins');ratio=np.ones_like(fbase)*.76","""f0=resold('fins'); fbase=np.zeros_like(f0)
for jj,yy in enumerate(yb[:-1]):
 dd=(Y-yy+H/2)%H-H/2;front_band=1.-smooth((abs(dd)-5.)/5.)
 fbase+=front_band*np.roll(f0,[360,-502,180,701][jj],axis=1)
ratio=np.ones_like(fbase)*.73""")
replace("board=resold('board')+fibre","board=fibre")
start=s.index("res=[save('BaseColor'");end=s.index("o={'id':",start)
s=s[:start]+'''
# Protected receiver ring: the *actual original baked* R3 through depth, pigment and tangent fields,
# not just a flat seam or unconditional weld. Do not rescale UVs or displace an existing shared donor.
pp=preserved/'production'
def aa(name):return np.asarray(Image.open(pp/('Serrin_'+name+'.png'))).copy()
edge_dist=np.minimum(np.minimum(X,W-X),np.minimum(Y,H-Y))
m=smooth((edge_dist-9.)/27.);m3=m[:,:,None];guard=m==0;inner=m>=.9999
Ab=aa('BaseColor');Ao=aa('ORM');Af=aa('NormalFlatGL');Am=aa('NormalMicroGL');Ar=aa('Relief16')
Az=Ar.astype('f')/65535*(hi-lo)+lo;Z=z*m+Az*(1-m)
Aml=Am.astype('f')/127.5-1;Zhx=hx*m+(-Aml[:,:,0]/np.maximum(.01,Aml[:,:,2]))*(1-m);Zhy=hy*m+(Aml[:,:,1]/np.maximum(.01,Aml[:,:,2]))*(1-m)
dx=(np.roll(Z,-1,1)-np.roll(Z,1,1))/(2*mm);dy=(np.roll(Z,-1,0)-np.roll(Z,1,0))/(2*mm)
Bbase=to8(lin2srgb(m3*srgb2lin(base)+(1-m3)*srgb2lin(Ab.astype('f')/255.)))
Borm=to8(np.stack([ao*m+Ao[:,:,0]/255.*(1-m),rough*m+Ao[:,:,1]/255.*(1-m),np.zeros_like(rough)],2))
Bn=normal(Zhx,Zhy);Bf=normal(dx+Zhx,dy+Zhy);Bh=np.uint16(np.rint(np.clip((Z-lo)/(hi-lo),0,1)*65535))
for arr,a in [(Bbase,Ab),(Borm,Ao),(Bn,Am),(Bf,Af),(Bh,Ar)]:arr[guard]=a[guard];assert np.array_equal(arr[guard],a[guard])
z=Z;aff=(Bh.astype('f')-Ar.astype('f'))/65535*(hi-lo)
delta={'unchanged_band_mm':9.,'transition_end_mm':36.,'protected_actual_texels':int(guard.sum()),'inner_comparisons':int(inner.sum()),'interior_height_RMS_mm':float(np.sqrt(np.mean(aff[inner]**2))),'interior_height_abs_p95_mm':float(np.percentile(abs(aff[inner]),95)),'interior_changed_RGB_pixel_fraction':float(np.any(Bbase[inner]!=Ab[inner],axis=1).mean()),'interior_raw_PBR_or_height_equality_not_quality':'Four authentic new cement chart strips, different Wood092 negative regions and deliberately tapered other fin locations. One pair only, never claim indefinite broad-wall uniqueness.'}
assert delta['interior_height_RMS_mm']>.05 and delta['interior_changed_RGB_pixel_fraction']>.83,delta
(ev/'protected-ring-and-independent-interior.json').write_text(json.dumps(delta,indent=2)+'\\n')
res=[save('BaseColor',Bbase),save('ORM',Borm),save('NormalMicroGL',Bn),save('NormalFlatGL',Bf),save('Relief16',Bh)]
'''+s[end:]
replace("'K-CONCRETE-003 Serrin R3 / not a new slot'","'K-CONCRETE-003 Serrin R4b independent adjacent panel / not a new slot'")
sys.path.insert(0,str(r3/'source'));sys.argv=['registered-second',[str(root),str(basis),str(wood)][0],str(basis),str(wood)];exec(compile(s,str(base), 'exec'),{'__name__':'__main__','preserved':r3})
