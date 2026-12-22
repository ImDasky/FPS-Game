"""Plot numerical scalar fields and section data. Requires NumPy and Matplotlib."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
from make import chip
import json,sys
base=Path(sys.argv[1])
data=json.loads((base/'manifest.json').read_text());cfg=data['recipe']
fig=plt.figure(figsize=(15,11.35),dpi=135,facecolor='#f5f4f0')
ink='#17272f';accent='#a53d18';muted='#455a62';sea='#12675f'
def txt(x,y,s,size,color=ink,weight='regular',align='left',font='DejaVu Sans'):
    fig.text(x,y,s,ha=align,va='center',fontsize=size,color=color,fontweight=weight,fontfamily=font)
def rule(y):
    fig.add_artist(plt.Line2D([.04,.96],[y,y],transform=fig.transFigure,lw=.8,color='#b9c3c3'))
txt(.04,.958,'02    /    PRIMITIVE ASSET MANUFACTURING',11,sea,'bold')
txt(.96,.958,'DEPOT STUDY     •     SYNTHETIC TEST DATA',10,accent,'bold','right')
txt(.04,.903,'Surface signals and edge profiles',27,ink,'bold')
txt(.04,.855,'Each field isolates one property. Light marks show higher values. Curves show the surface after subtracting the test depth.',12,muted)
rule(.827)
color=LinearSegmentedColormap.from_list('slate',['#142931','#25535b','#599e98','#add4c2','#fcf7db'])
hot=LinearSegmentedColormap.from_list('clay',['#20292f','#754033','#c76534','#ffa968','#ffebc5'])
panels=[
('Cell layout','01_face','1.6 m repeat   /   face vs joint'),
('Variation','02_variation','300 mm field   /   four bands'),
('Roundover','03_roundover','Section   /   6 mm test radius'),
('Recess','04_joint','Section   /   2 mm test depth'),
('Edge eligibility','05_edge','12 mm band   /   joint excluded'),
('Pore field','06_pores','12 mm patch   /   recess weights'),
('Edge chip','07_chip','48 × 24 mm   /   removed depth'),
('Runoff','08_runoff','280 × 480 mm   /   local mask'),
('Inclusions','09_inclusions','80 mm patch   /   embedded grit'),
('Feed marks','10_feed','0.5 mm pitch   /   24 cycles'),
('Leaf relief','11_veins','50 × 80 mm   /   midrib and veins'),
('Transfer test','compare','120 and 180 mm spans   /   overlay')]
for j,(name,key,note) in enumerate(panels):
    row,col=divmod(j,4);x=.04+col*.233;y=.79-row*.243
    txt(x,y,f'{j+1:02}',11,accent,'bold')
    txt(x+.026,y,name,13,ink,'bold')
    ax=fig.add_axes([x,y-.176,.213,.151])
    ax.set_facecolor('#172a32')
    ax.set_xticks([]);ax.set_yticks([])
    for sp in ax.spines.values():sp.set_visible(False)
    if key!='compare':a=np.load(base/(key+'.npy'))
    if j in (2,3,11):
        if j==11:
            for l,c,style in zip(['step','jamb'],['#f5f1df','#ff8d4a'],['-','--']):
                verts=np.array([list(map(float,line.split()[1:])) for line in (base/(l+'.obj')).read_text().splitlines() if line.startswith('v ')])
                pts=verts[(verts[:,1]==0)&(verts[:,2]>0)]
                ax.plot(pts[:,0]-pts[:,0].max()/2,pts[:,2]-cfg['block_height_mm'],lw=3 if l=='step' else 1.8,color=c,ls=style)
            ax.set_xlim(-21,21);ax.set_ylim(-5,1.1)
        else:
            w,amp=(12,6) if j==2 else (32,2)
            t=(np.arange(len(a))+.5)*w/len(a)
            ax.fill_between(t,-a[0]*amp,-amp*1.1,color='#315c60')
            ax.plot(t,-a[0]*amp,c='#a3dfcb',lw=2)
            ax.set_xlim(-.04*w,1.04*w);ax.set_ylim(-1.1*amp,.25*amp)
        ax.axhline(0,linewidth=.6,color='white',alpha=.38,linestyle=':')
    else:
        # Plot complete domain on uniform axes with a separate width/height note.
        ax.imshow(a,cmap=hot if j in (6,7) else color,aspect='auto',interpolation='nearest',vmin=0,vmax=1)
    txt(x,y-.196,note,10,muted)
rule(.067)
txt(.04,.036,'Fields use normalized U and V axes. Physical proportions vary. The transfer curves share one millimeter scale.',10,muted)
txt(.96,.036,'TECHNICAL STUDY    /    01',9,sea,'bold','right')
fig.savefig(base/'Field-study.png')
